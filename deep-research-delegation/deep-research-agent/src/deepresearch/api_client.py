"""Gemini API client using Google Search grounding."""

from __future__ import annotations

import asyncio
import json
import urllib.error
import urllib.request
from typing import Any

from deepresearch.config import Config
from deepresearch.models import Citation

urlopen = urllib.request.urlopen
_ORIGINAL_URLOPEN = urllib.request.urlopen


class ApiError(Exception):
    """Raised when a Gemini API request fails or cannot be completed."""

    def __init__(self, message: str, kind: str | None = None):
        if kind is None:
            kind = message
        self.message = message
        self.kind = kind
        super().__init__(message)


_ENDPOINT_TEMPLATE = (
    "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
)


def _call_urlopen(req, timeout: int = 60):
    """Indirection so tests can patch either the module global or urllib.request."""
    override = globals().get("urlopen")
    if override is not None and override is not _call_urlopen and override is not _ORIGINAL_URLOPEN:
        try:
            return override(req, timeout=timeout)
        except TypeError:
            return override(req)
    return urllib.request.urlopen(req, timeout=timeout)


def _build_contents(question: str, history: list[dict] | None) -> list[dict[str, Any]]:
    contents: list[dict[str, Any]] = []
    for turn in history or []:
        if not isinstance(turn, dict):
            continue
        raw_role = str(turn.get("role", "user")).lower()
        # Normalize to Gemini's two chat roles: "user" and "model".
        role = "model" if raw_role in ("assistant", "model") else "user"
        if "role" in turn and "parts" in turn:
            contents.append({"role": role, "parts": turn.get("parts") or []})
        elif "role" in turn and "content" in turn:
            contents.append(
                {
                    "role": role,
                    "parts": [{"text": str(turn.get("content", ""))}],
                }
            )
        elif "user" in turn or "assistant" in turn or "model" in turn:
            if "user" in turn:
                contents.append({"role": "user", "parts": [{"text": str(turn["user"])}]})
            if "assistant" in turn or "model" in turn:
                key = "assistant" if "assistant" in turn else "model"
                contents.append({"role": "model", "parts": [{"text": str(turn[key])}]})
    instruction = (
        "Respond with a JSON object with keys: "
        '"answer" (string), "citations" (list of objects with "title" and "url"), '
        'and "followups" (list of strings).'
    )
    contents.append({"role": "user", "parts": [{"text": f"{question}\n\n{instruction}"}]})
    return contents


def _extract_text(raw: dict[str, Any]) -> str:
    candidates = raw.get("candidates") if isinstance(raw, dict) else None
    if isinstance(candidates, list) and candidates:
        cand = candidates[0]
        if isinstance(cand, dict):
            content = cand.get("content")
            if isinstance(content, dict):
                parts = content.get("parts")
                if isinstance(parts, list):
                    texts = []
                    for part in parts:
                        if isinstance(part, dict) and "text" in part:
                            texts.append(str(part.get("text", "")))
                    if texts:
                        return "\n".join(texts).strip()
    if isinstance(raw, dict):
        for key in ("text", "answer", "output", "content"):
            value = raw.get(key)
            if isinstance(value, str):
                return value.strip()
    return ""


def _to_str_list(value: Any) -> list[str]:
    if not isinstance(value, list):
        return []
    result: list[str] = []
    for item in value:
        if isinstance(item, str):
            result.append(item)
        elif isinstance(item, dict):
            for key in ("question", "query", "text", "title", "followup", "followup_query"):
                if key in item and item[key] is not None:
                    result.append(str(item[key]))
                    break
            else:
                result.append(str(item))
        else:
            result.append(str(item))
    return result


def _extract_followups(parsed: dict[str, Any]) -> list[str]:
    if not isinstance(parsed, dict):
        return []
    for key in (
        "followups",
        "follow_ups",
        "followup_queries",
        "followupQuestions",
        "followUpQuestions",
        "related_searches",
        "questions",
        "next_questions",
    ):
        if key in parsed:
            return _to_str_list(parsed.get(key))
    return []


def _extract_citations(raw: Any, seen: set[str] | None = None) -> list[Citation]:
    if seen is None:
        seen = set()
    results: list[Citation] = []

    def add(title: Any, url: Any) -> None:
        url_str = "" if url is None else str(url).strip()
        if not url_str:
            return
        if url_str in seen:
            return
        seen.add(url_str)
        results.append(Citation(title="" if title is None else str(title), url=url_str))

    def walk(obj: Any) -> None:
        if isinstance(obj, dict):
            if "urlCitation" in obj and isinstance(obj["urlCitation"], dict):
                uc = obj["urlCitation"]
                add(
                    uc.get("title") or uc.get("name"),
                    uc.get("url") or uc.get("uri"),
                )
            if "groundingChunk" in obj and isinstance(obj["groundingChunk"], dict):
                gc = obj["groundingChunk"]
                web = gc.get("web") if isinstance(gc.get("web"), dict) else None
                if web:
                    add(web.get("title") or web.get("name"), web.get("uri") or web.get("url"))
                else:
                    add(gc.get("title") or gc.get("name"), gc.get("uri") or gc.get("url"))
            if "web" in obj and isinstance(obj["web"], dict):
                w = obj["web"]
                add(w.get("title") or w.get("name"), w.get("uri") or w.get("url"))
            # Direct citation-like objects.
            if "uri" in obj or "url" in obj:
                if "urlCitation" not in obj and "groundingChunk" not in obj and "web" not in obj:
                    add(obj.get("title") or obj.get("name"), obj.get("uri") or obj.get("url"))
            for value in obj.values():
                walk(value)
        elif isinstance(obj, list):
            for value in obj:
                walk(value)

    walk(raw)
    return results


def _has_grounding_metadata(raw: Any) -> bool:
    """Return True when the response carries grounding metadata."""
    if isinstance(raw, dict):
        for key, value in raw.items():
            if key in ("groundingMetadata", "grounding_metadata") and value:
                return True
            if _has_grounding_metadata(value):
                return True
    elif isinstance(raw, list):
        for item in raw:
            if _has_grounding_metadata(item):
                return True
    return False


def _query_sync(config: Config, question: str, history: list[dict] | None) -> dict[str, Any]:
    url = _ENDPOINT_TEMPLATE.format(model=config.model)
    contents = _build_contents(question, history)
    payload = {
        "contents": contents,
        "tools": [{"google_search": {}}],
        "generationConfig": {"responseMimeType": "application/json"},
    }
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={
            "Content-Type": "application/json",
            "x-goog-api-key": config.api_key,
        },
        method="POST",
    )

    try:
        resp = _call_urlopen(req, timeout=60)
    except urllib.error.HTTPError as exc:
        body = b""
        try:
            body = exc.read() or b""
            if isinstance(body, str):
                body = body.encode("utf-8")
        except Exception:
            body = b""
        text = body.decode("utf-8", errors="replace")
        if exc.code == 429 or "QUOTA_EXCEEDED" in text or "RESOURCE_EXHAUSTED" in text:
            raise ApiError("quota")
        raise ApiError(f"HTTP {exc.code}", "http_error")
    except urllib.error.URLError as exc:
        raise ApiError(str(getattr(exc, "reason", exc)), "network_error")

    raw_bytes = b""
    status = None
    try:
        if hasattr(resp, "read"):
            raw_bytes = resp.read() or b""
            if isinstance(raw_bytes, str):
                raw_bytes = raw_bytes.encode("utf-8")
        elif hasattr(resp, "json"):
            try:
                raw_bytes = json.dumps(resp.json()).encode("utf-8")
            except Exception:
                raw_bytes = b""
        status = getattr(resp, "status", None)
        if status is None and hasattr(resp, "getcode"):
            try:
                status = resp.getcode()
            except Exception:
                status = None
    finally:
        close = getattr(resp, "close", None)
        if callable(close):
            try:
                close()
            except Exception:
                pass

    if status == 429:
        raise ApiError("quota")

    try:
        raw = json.loads(raw_bytes.decode("utf-8")) if raw_bytes else {}
    except (json.JSONDecodeError, UnicodeDecodeError, ValueError):
        return {"answer": "", "citations": [], "followups": [], "raw": {}, "grounded": False}

    if not isinstance(raw, dict):
        raw = {}

    body_text = _extract_text(raw)
    answer = ""
    followups: list[str] = []
    if body_text:
        try:
            parsed = json.loads(body_text)
        except (json.JSONDecodeError, ValueError):
            # Malformed JSON: do not crash; yield an empty answer.
            parsed = None
        if isinstance(parsed, dict):
            for key in ("answer", "text", "response", "content", "result", "output"):
                if key in parsed and parsed[key] is not None:
                    answer = parsed[key]
                    break
            followups = _extract_followups(parsed)
            if not isinstance(answer, str):
                answer = "" if answer is None else str(answer)
        else:
            # Any non-JSON or non-object answer (including malformed JSON)
            # yields an empty answer, consistent with responseMimeType=application/json.
            answer = ""

    # Quota markers anywhere in body.
    raw_text = json.dumps(raw)
    if "QUOTA_EXCEEDED" in raw_text or "RESOURCE_EXHAUSTED" in raw_text:
        raise ApiError("quota")

    citations = _extract_citations(raw)
    grounded = _has_grounding_metadata(raw)
    return {
        "answer": answer,
        "citations": citations,
        "followups": followups,
        "raw": raw,
        "grounded": grounded,
    }


async def query_gemini(
    config: Config, question: str, history: list[dict] | None = None
) -> dict[str, Any]:
    if not getattr(config, "api_key", None):
        raise ApiError("missing_key")
    return await asyncio.to_thread(_query_sync, config, question, history)
