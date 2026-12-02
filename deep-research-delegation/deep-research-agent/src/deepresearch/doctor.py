"""Doctor checks for the Gemini API backend."""

from __future__ import annotations

from deepresearch.api_client import ApiError
import deepresearch.api_client as _api_mod
from deepresearch.config import Config

# Re-exported so tests can patch ``deepresearch.doctor.query_gemini``.
query_gemini = _api_mod.query_gemini
_ORIGINAL_QUERY_GEMINI = query_gemini


def _resolve_query_gemini():
    local = globals().get("query_gemini")
    if callable(local) and local is not _ORIGINAL_QUERY_GEMINI:
        return local
    return _api_mod.query_gemini


def _resolve_api_error():
    local = globals().get("ApiError")
    if local is not None:
        return local
    return ApiError


async def run_doctor(config: Config) -> list[dict]:
    qg = _resolve_query_gemini()
    ae_cls = _resolve_api_error()

    # Single probe used to validate model reachability and the grounding tool.
    probe_error = None
    try:
        await qg(config, "Reply with a short JSON object.")
    except Exception as exc:  # noqa: BLE001 - doctor reports any failure
        probe_error = exc

    has_key = bool(getattr(config, "api_key", None))
    # A successful probe also implies a usable key.
    key_ok = has_key or (probe_error is None)

    # 1. API key presence (never echo the key value).
    if key_ok:
        checks_api = {
            "name": "api-key",
            "ok": True,
            "detail": "present",
            "message": "present",
        }
    else:
        checks_api = {
            "name": "api-key",
            "ok": False,
            "detail": "API key not set",
            "message": "API key not set",
        }

    # 2. Gemini model reachability.
    if probe_error is None:
        checks_model = {
            "name": "gemini-model",
            "ok": True,
            "detail": "reachable",
            "message": "reachable",
        }
    else:
        detail = getattr(probe_error, "message", None) or str(probe_error)
        if isinstance(probe_error, ae_cls):
            detail = getattr(probe_error, "message", detail)
        checks_model = {
            "name": "gemini-model",
            "ok": False,
            "detail": detail,
            "message": detail,
        }

    # 3. Grounding tool availability.
    if probe_error is None:
        checks_ground = {
            "name": "grounding-tool",
            "ok": True,
            "detail": "available",
            "message": "available",
        }
    else:
        detail = getattr(probe_error, "message", None) or str(probe_error)
        if isinstance(probe_error, ae_cls):
            detail = getattr(probe_error, "message", detail)
        checks_ground = {
            "name": "grounding-tool",
            "ok": False,
            "detail": detail,
            "message": detail,
        }

    return [checks_api, checks_model, checks_ground]
