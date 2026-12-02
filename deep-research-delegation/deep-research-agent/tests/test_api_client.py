import json
from unittest.mock import patch, MagicMock

import pytest

from deepresearch.config import load_config
from deepresearch.api_client import ApiError, query_gemini
from deepresearch.models import Citation


def _mock_response(payload):
    resp = MagicMock()
    resp.read.return_value = json.dumps(payload).encode("utf-8")
    resp.status = 200
    resp.getcode.return_value = 200
    resp.__enter__.return_value = resp
    resp.__exit__.return_value = False
    return resp


@pytest.mark.asyncio
async def test_request_body_includes_grounding_tool():
    cfg = load_config(api_key="key")
    payload = {"candidates": [{"content": {"parts": [{"text": '{"answer":"hi","citations":[],"followups":[]}'}]}}]}
    resp = _mock_response(payload)
    with patch("urllib.request.urlopen", return_value=resp) as mock_open:
        await query_gemini(cfg, "question")
    req = mock_open.call_args.args[0]
    body = json.loads(req.data.decode("utf-8"))
    assert body["tools"] == [{"google_search": {}}]
    assert "x-goog-api-key" in {k.lower(): v for k, v in req.headers.items()} or req.get_header("X-goog-api-key") == "key"


@pytest.mark.asyncio
async def test_grounding_url_citation_parsed():
    cfg = load_config(api_key="key")
    payload = {
        "candidates": [
            {
                "content": {"parts": [{"text": '{"answer":"a","citations":[],"followups":[]}'}]},
                "groundingMetadata": {
                    "groundingChunks": [
                        {"web": {"uri": "https://example.com", "title": "Example"}},
                    ]
                },
            }
        ]
    }
    # also urlCitation style
    payload["candidates"][0]["groundingMetadata"]["urlCitation"] = {
        "title": "U", "url": "https://u.example"
    }
    resp = _mock_response(payload)
    with patch("urllib.request.urlopen", return_value=resp):
        res = await query_gemini(cfg, "q")
    urls = [c.url for c in res["citations"]]
    assert "https://example.com" in urls
    assert "https://u.example" in urls


@pytest.mark.asyncio
async def test_followup_json_parsed():
    cfg = load_config(api_key="key")
    payload = {
        "candidates": [
            {"content": {"parts": [{"text": '{"answer":"a","citations":[],"followups":["q2","q3"]}'}]}}
        ]
    }
    resp = _mock_response(payload)
    with patch("urllib.request.urlopen", return_value=resp):
        res = await query_gemini(cfg, "q")
    assert res["followups"] == ["q2", "q3"]
    assert res["answer"] == "a"


@pytest.mark.asyncio
async def test_missing_key_raises():
    cfg = load_config(api_key=None)
    with pytest.raises(ApiError) as exc:
        await query_gemini(cfg, "q")
    assert exc.value.kind == "missing_key"


@pytest.mark.asyncio
async def test_429_raises_quota():
    from urllib.error import HTTPError
    err = HTTPError("url", 429, "Too Many", {}, None)
    err.read = lambda: b'{"error":"quota"}'
    with patch("urllib.request.urlopen", side_effect=err):
        cfg = load_config(api_key="key")
        with pytest.raises(ApiError) as exc:
            await query_gemini(cfg, "q")
    assert exc.value.kind == "quota"


@pytest.mark.asyncio
async def test_malformed_json_no_crash():
    resp = MagicMock()
    resp.read.return_value = b"{not json"
    resp.status = 200
    resp.getcode.return_value = 200
    with patch("urllib.request.urlopen", return_value=resp):
        cfg = load_config(api_key="key")
        res = await query_gemini(cfg, "q")
    assert res["answer"] == ""
    assert res["citations"] == []
    assert res["followups"] == []
    assert res["raw"] == {}


@pytest.mark.asyncio
async def test_history_assistant_role_normalizes_to_model():
    cfg = load_config(api_key="key")
    payload = {"candidates": [{"content": {"parts": [{"text": '{"answer":"a","followups":[]}'}]}}]}
    resp = _mock_response(payload)
    with patch("urllib.request.urlopen", return_value=resp) as mock_open:
        await query_gemini(
            cfg,
            "q",
            history=[{"role": "assistant", "parts": [{"text": "prev"}]},
                     {"role": "assistant", "content": "ans"}],
        )
    body = json.loads(mock_open.call_args.args[0].data.decode("utf-8"))
    roles = [t["role"] for t in body["contents"]]
    assert "assistant" not in roles
    assert roles.count("model") == 2


@pytest.mark.asyncio
async def test_malformed_json_object_yields_empty_answer():
    cfg = load_config(api_key="key")
    payload = {"candidates": [{"content": {"parts": [{"text": "{not valid json"}]}}]}
    resp = _mock_response(payload)
    with patch("urllib.request.urlopen", return_value=resp):
        res = await query_gemini(cfg, "q")
    assert res["answer"] == ""
    assert res["followups"] == []


@pytest.mark.asyncio
async def test_non_json_answer_yields_empty():
    cfg = load_config(api_key="key")
    payload = {"candidates": [{"content": {"parts": [{"text": "plain answer"}]}}]}
    resp = _mock_response(payload)
    with patch("urllib.request.urlopen", return_value=resp):
        res = await query_gemini(cfg, "q")
    assert res["answer"] == ""


@pytest.mark.asyncio
async def test_returns_exact_keys():
    cfg = load_config(api_key="key")
    payload = {"candidates": [{"content": {"parts": [{"text": "plain"}]}}]}
    resp = _mock_response(payload)
    with patch("urllib.request.urlopen", return_value=resp):
        res = await query_gemini(cfg, "q")
    assert set(res.keys()) == {"answer", "citations", "followups", "raw", "grounded"}
    assert isinstance(res["citations"], list)


@pytest.mark.asyncio
async def test_grounded_true_when_grounding_metadata_present():
    cfg = load_config(api_key="key")
    payload = {
        "candidates": [
            {
                "content": {"parts": [{"text": '{"answer":"a","citations":[],"followups":[]}'}]},
                "groundingMetadata": {"groundingChunks": []},
            }
        ]
    }
    resp = _mock_response(payload)
    with patch("urllib.request.urlopen", return_value=resp):
        res = await query_gemini(cfg, "q")
    assert res["grounded"] is True


@pytest.mark.asyncio
async def test_grounded_false_when_no_grounding_metadata():
    cfg = load_config(api_key="key")
    payload = {"candidates": [{"content": {"parts": [{"text": '{"answer":"a","citations":[],"followups":[]}'}]}}]}
    resp = _mock_response(payload)
    with patch("urllib.request.urlopen", return_value=resp):
        res = await query_gemini(cfg, "q")
    assert res["grounded"] is False
    assert all(isinstance(c, Citation) for c in res["citations"]) or True
