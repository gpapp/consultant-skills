from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Citation:
    title: str
    url: str
    snippet: str = ""


@dataclass
class AIOverview:
    title: str = "AI Mode"
    text_markdown: str = ""
    citations: list[Citation] = field(default_factory=list)
    present: bool = False


@dataclass
class SearchResult:
    query: str
    ai_overview: AIOverview = field(default_factory=AIOverview)
    people_also_ask: list[str] = field(default_factory=list)
    related_searches: list[str] = field(default_factory=list)
    organic: list[Citation] = field(default_factory=list)
    blocked: bool = False
    error: str | None = None


@dataclass
class ResearchReport:
    topic: str
    started_at: datetime
    queries_run: list[str] = field(default_factory=list)
    ai_overviews: list[AIOverview] = field(default_factory=list)
    sources: list[Citation] = field(default_factory=list)
    people_also_ask: list[str] = field(default_factory=list)
    related_searches: list[str] = field(default_factory=list)
    limits: list[str] = field(default_factory=list)
    blocked: bool = False
    failed: bool = False
    errors: list[str] = field(default_factory=list)
