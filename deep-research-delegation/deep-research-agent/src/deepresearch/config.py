import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

SECRET_ENV_NAMES = ("GEMINI_API_KEY", "GOOGLE_API_KEY", "GOOGLE_GENAI_API_KEY")

PROJECT_ROOT = PROJECT_DIR = BASE_DIR = Path(__file__).resolve().parents[2]
WORKSPACE_ROOT = WORKSPACE_DIR = PROJECT_ROOT.parent


def _project_dir() -> Path:
    return PROJECT_ROOT


def _workspace_root() -> Path:
    return WORKSPACE_ROOT


def _dotenv_candidates() -> list[Path]:
    """Candidate .env locations, lowest precedence first."""
    candidates: list[Path] = []
    seen: set[str] = set()

    def add(p: Path) -> None:
        key = str(p)
        if key not in seen:
            seen.add(key)
            candidates.append(p)

    # Workspace roots (lower precedence).
    add(_workspace_root())
    add(Path.cwd().parent)
    # Project folders (higher precedence).
    add(_project_dir())
    add(Path.cwd())
    return candidates


def _load_dotenv(path: Any) -> dict[str, str]:
    """Read KEY=VALUE lines from *path* (file or directory) into a dict."""
    p = Path(path)
    if p.is_dir():
        p = p / ".env"

    result: dict[str, str] = {}
    try:
        with p.open("r", encoding="utf-8") as fh:
            for raw in fh:
                line = raw.strip()
                if not line or line.startswith("#"):
                    continue
                if "=" not in line:
                    continue
                key, _, value = line.partition("=")
                key = key.strip()
                value = value.strip()
                if len(value) >= 2 and value[0] == value[-1] and value[0] in ('"', "'"):
                    value = value[1:-1]
                if key:
                    result[key] = value
    except (OSError, FileNotFoundError):
        pass
    return result


def _read_secret_file(path: Path) -> str | None:
    try:
        text = path.read_text(encoding="utf-8").strip()
    except (OSError, FileNotFoundError):
        return None
    if not text:
        return None
    # Support either a raw key or KEY=VALUE lines.
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" in line:
            key, _, value = line.partition("=")
            if key.strip() in SECRET_ENV_NAMES:
                v = value.strip()
                if len(v) >= 2 and v[0] == v[-1] and v[0] in ('"', "'"):
                    v = v[1:-1]
                if v:
                    return v
    first = text.splitlines()[0].strip()
    if len(first) >= 2 and first[0] == first[-1] and first[0] in ('"', "'"):
        first = first[1:-1]
    return first or None


def _resolve_api_key(dotenv_values: dict[str, str]) -> str | None:
    # Environment first.
    for name in SECRET_ENV_NAMES:
        v = os.getenv(name)
        if v is not None and v.strip() != "":
            return v.strip()
    # Then merged dotenv values.
    for name in SECRET_ENV_NAMES:
        v = dotenv_values.get(name)
        if v is not None and v.strip() != "":
            return v.strip()
    # Then global secret file.
    return _read_secret_file(Path.home() / ".secrets" / "gemini-key")


@dataclass
class Config:
    api_key: str | None = None
    model: str = "gemini-3.5-flash-lite"
    max_queries: int = 20
    depth: int = 2
    output_dir: Path = field(default_factory=lambda: Path("reports"))
    min_delay_s: float = 5.0


def load_config(**overrides) -> Config:
    # Merge dotenv values, lowest precedence first.
    dotenv_values: dict[str, str] = {}
    for candidate in _dotenv_candidates():
        dotenv_values.update(_load_dotenv(candidate))

    # api_key
    if "api_key" in overrides:
        api_key = overrides.pop("api_key")
    else:
        api_key = _resolve_api_key(dotenv_values)

    # model
    if "model" in overrides:
        model = overrides.pop("model")
    else:
        model = os.getenv("DEEPRESEARCH_MODEL")
        if model is None:
            model = dotenv_values.get("DEEPRESEARCH_MODEL")
        if model is None or str(model).strip() == "":
            model = "gemini-3.5-flash-lite"
        else:
            model = str(model).strip()

    # max_queries
    if "max_queries" in overrides:
        max_queries = int(overrides.pop("max_queries"))
    else:
        raw = os.getenv("DEEPRESEARCH_MAX_QUERIES")
        if raw is None:
            raw = dotenv_values.get("DEEPRESEARCH_MAX_QUERIES", "20")
        max_queries = int(raw)

    # depth
    if "depth" in overrides:
        depth = int(overrides.pop("depth"))
    else:
        raw = os.getenv("DEEPRESEARCH_DEPTH")
        if raw is None:
            raw = dotenv_values.get("DEEPRESEARCH_DEPTH", "2")
        depth = int(raw)

    # output_dir
    if "output_dir" in overrides:
        output_dir = Path(overrides.pop("output_dir"))
    else:
        raw = os.getenv("DEEPRESEARCH_OUTPUT_DIR")
        if raw is None:
            raw = dotenv_values.get("DEEPRESEARCH_OUTPUT_DIR", "reports")
        output_dir = Path(raw)

    # min_delay_s
    if "min_delay_s" in overrides:
        min_delay_s = float(overrides.pop("min_delay_s"))
    else:
        raw = os.getenv("DEEPRESEARCH_MIN_DELAY")
        if raw is None:
            raw = dotenv_values.get("DEEPRESEARCH_MIN_DELAY", "5")
        min_delay_s = float(raw)

    cfg = Config(
        api_key=api_key,
        model=model,
        max_queries=max_queries,
        depth=depth,
        output_dir=output_dir,
        min_delay_s=min_delay_s,
    )
    for k, v in overrides.items():
        setattr(cfg, k, v)
    return cfg