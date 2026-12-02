import os
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Config:
    proxy: str | None = None
    locale: str = "en"
    hl: str = "en"
    gl: str = "us"
    headless: bool = True
    min_delay_s: float = 5.0
    max_queries: int = 20
    depth: int = 2
    output_dir: Path = field(default_factory=lambda: Path("reports"))
    fetch_sources: bool = False


def _env_bool(name, default):
    v = os.getenv(name)
    if v is None:
        return default
    return v.strip().lower() in ("1", "true", "yes", "on")


def load_config(**overrides) -> Config:
    cfg = Config(
        proxy=overrides.pop("proxy", os.getenv("DEEPRESEARCH_PROXY")),
        locale=overrides.pop("locale", os.getenv("DEEPRESEARCH_LOCALE", "en")),
        hl=overrides.pop("hl", os.getenv("DEEPRESEARCH_HL", "en")),
        gl=overrides.pop("gl", os.getenv("DEEPRESEARCH_GL", "us")),
        headless=overrides.pop("headless", _env_bool("DEEPRESEARCH_HEADLESS", True)),
        min_delay_s=float(overrides.pop("min_delay_s", os.getenv("DEEPRESEARCH_MIN_DELAY", "5"))),
        max_queries=int(overrides.pop("max_queries", os.getenv("DEEPRESEARCH_MAX_QUERIES", "20"))),
        depth=int(overrides.pop("depth", os.getenv("DEEPRESEARCH_DEPTH", "2"))),
        output_dir=Path(overrides.pop("output_dir", os.getenv("DEEPRESEARCH_OUTPUT_DIR", "reports"))),
        fetch_sources=overrides.pop("fetch_sources", False),
    )
    for k, v in overrides.items():
        setattr(cfg, k, v)
    return cfg
