from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Citation:
    title: str
    url: str
    snippet: str = ""


@dataclass
class AIOverview:
    title: str = "Gemini grounded answer"
    text_markdown: str = ""
    citations: list[Citation] = field(default_factory=list)
    present: bool = False


@dataclass(init=False)
class SearchResult:
    query: str
    ai_overview: AIOverview = field(default_factory=AIOverview)
    people_also_ask: list[str] = field(default_factory=list)
    related_searches: list[str] = field(default_factory=list)
    organic: list[Citation] = field(default_factory=list)
    blocked: bool = False
    error: str | None = None

    def __init__(
        self,
        query,
        ai_overview=None,
        people_also_ask=None,
        related_searches=None,
        organic=None,
        blocked=False,
        error=None,
        followups=None,
    ):
        if ai_overview is None:
            ai_overview = AIOverview()
        if people_also_ask is None:
            people_also_ask = []
        if related_searches is None:
            related_searches = []
        if organic is None:
            organic = []
        if followups and not related_searches:
            related_searches = list(followups)
        self.query = query
        self.ai_overview = ai_overview
        self.people_also_ask = people_also_ask
        self.related_searches = related_searches
        self.organic = organic
        self.blocked = blocked
        self.error = error

    @property
    def followups(self) -> list[str]:
        # Read-only alias for ``related_searches`` (model-proposed follow-ups).
        return self.related_searches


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
