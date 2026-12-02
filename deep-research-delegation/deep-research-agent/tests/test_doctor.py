from unittest.mock import AsyncMock, patch

import pytest

from deepresearch.api_client import ApiError
from deepresearch.config import load_config
from deepresearch.doctor import run_doctor


@pytest.mark.asyncio
async def test_doctor_check_names():
    cfg = load_config(api_key="test-key")
    with patch("deepresearch.doctor.query_gemini", new=AsyncMock(return_value={"answer": "ok"})):
        checks = await run_doctor(cfg)
    assert [c["name"] for c in checks] == ["api-key", "gemini-model", "grounding-tool"]


@pytest.mark.asyncio
async def test_doctor_missing_key():
    cfg = load_config(api_key=None)
    checks = await run_doctor(cfg)
    ak = [c for c in checks if c["name"] == "api-key"][0]
    assert ak["ok"] is False
    text = str(ak.get("detail", "")) + str(ak.get("message", ""))
    assert "test-key" not in text


@pytest.mark.asyncio
async def test_doctor_mocked_success_all_ok():
    cfg = load_config(api_key="secret")
    with patch("deepresearch.doctor.query_gemini", new=AsyncMock(return_value={"answer": "ok"})):
        checks = await run_doctor(cfg)
    assert all(c["ok"] is True for c in checks)


@pytest.mark.asyncio
async def test_doctor_quota_error():
    cfg = load_config(api_key="secret")
    with patch("deepresearch.doctor.query_gemini", new=AsyncMock(side_effect=ApiError("quota", "quota"))):
        checks = await run_doctor(cfg)
    assert any(c["ok"] is False for c in checks)
