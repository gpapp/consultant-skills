"""HTML extraction for Google search results (AI Mode + AI Overview)."""

import re

from bs4 import BeautifulSoup
from markdownify import markdownify as md

from deepresearch import selectors as S
from deepresearch.models import AIOverview, Citation, SearchResult


def is_blocked(html: str) -> bool:
    if not html:
        return False
    if S.BLOCKED_MARKER in html or S.CAPTCHA_MARKER in html or S.SORRY_MARKER in html:
        return True
    return False


def is_consent_wall(html: str) -> bool:
    if not html:
        return False
    return any(p in html for p in S.AI_MODE_CONSENT_PHRASES)


def html_to_markdown(html: str) -> str:
    if not html:
        return ""
    try:
        out = md(html)
    except Exception:
        out = BeautifulSoup(html, "lxml").get_text(" ", strip=True)
    return (out or "").strip()


def _text(el) -> str:
    if el is None:
        return ""
    try:
        return " ".join(el.get_text(" ", strip=True).split())
    except Exception:
        return ""


def _root(soup):
    for sel in S.AI_MODE_ROOT_SELECTORS:
        node = soup.select_one(sel)
        if node is not None:
            return node
    return None


def extract_ai_overview(html: str) -> AIOverview:
    if not html:
        return AIOverview(present=False)
    soup = BeautifulSoup(html, "lxml")

    # AI Mode path (primary).
    root = _root(soup)
    main = root.select_one(S.AI_MODE_MAIN) if root is not None else None
    main = main or root
    content = (main.select_one(S.AI_MODE_CONTENT) if main is not None else None) or main

    blocks = []
    headings = []
    if content is not None:
        for node in content.select(S.AI_MODE_BLOCK_SELECTORS):
            text = _text(node)
            if not text:
                continue
            if S.AI_MODE_STABILITY_MARKER in text:
                continue
            if text.lower().endswith("learn more"):
                continue
            classes = node.get("class") or []
            if (node.name in ("h1", "h2", S.H3, "h4", "h5", "h6")
                    or node.get("role") == "heading"
                    or S.OTQKPB in classes):
                level = int(node.get("aria-level") or 3)
                blocks.append(("heading", text, min(6, max(3, level))))
                continue
            if S.AI_MODE_TABLE.strip(".") in classes:
                tbl = node.select_one(S.TABLE)
                if tbl is None:
                    tbl = node if node.name == S.TABLE else None
                if tbl is not None:
                    rows = []
                    for tr in tbl.select(S.TR):
                        cells = [_text(c) for c in tr.select(S.TABLE_CELL)]
                        if any(cells):
                            rows.append(cells)
                    if len(rows) > 1:
                        blocks.append((S.TABLE, rows))
                continue
            if node.name in (S.UL, "ol"):
                if node.find_parent("li"):
                    continue
                items = [_text(li) for li in node.select(S.SCOPE_LI)]
                items = [i for i in items if i]
                if items:
                    blocks.append(("list", node.name == "ol", items))
                continue
            if S.Y3BBE in classes or node.name == "p":
                if node.find_parent("li"):
                    continue
                blocks.append(("para", text))

    # summary = first paragraph-ish text
    summary = ""
    for b in blocks:
        if b and b[0] == "para":
            summary = b[1]
            break

    md_lines = []
    for b in blocks:
        if b[0] == "heading":
            _, text, level = b
            md_lines.append("#" * level + " " + text)
        elif b[0] == "para":
            md_lines.append(b[1])
        elif b[0] == "list":
            _, ordered, items = b
            for it in items:
                md_lines.append(("- " if not ordered else "1. ") + it)
        elif b[0] == S.TABLE:
            _, rows = b
            if rows and len(rows) > 1:
                md_lines.append("| " + " | ".join(rows[0]) + " |")
                md_lines.append("|" + "|".join(["---"] * len(rows[0])) + "|")
                for r in rows[1:]:
                    md_lines.append("| " + " | ".join(r) + " |")
    answer = "\n\n".join(md_lines).strip()
    if not answer and summary:
        answer = summary

    # consent detection (check the whole document, not only the AI Mode root)
    full_text = _text(soup)
    is_consent = any(p in full_text for p in S.AI_MODE_CONSENT_PHRASES)
    if is_consent and not answer:
        answer = root_text[:2000]

    # sources
    src_container = root.select_one(S.AI_MODE_SOURCE_CONTAINER) if root is not None else None
    sources = []
    source_count = 0
    if src_container is not None:
        m = re.search(r"(\d+)\s+sites?", src_container.get_text())
        if m:
            source_count = int(m.group(1))
        lst = src_container.select_one(S.UL)
        if lst is None:
            lst = src_container
        seen = set()
        for li in lst.select(S.SCOPE_LI) if hasattr(lst, "select") else []:
            t = _text(li)
            if not t or t.lower().endswith("sites"):
                continue
            a = li.select_one(S.ANCHOR)
            href = a.get("href") if a else None
            if href and href in seen:
                continue
            if href:
                seen.add(href)
            lines = [x.strip() for x in t.split("\n") if x.strip()]
            title_line = lines[0] if lines else t
            publisher = lines[-1] if len(lines) > 1 and lines[-1] != title_line else None
            sources.append(Citation(title=title_line, url=href or "", snippet=publisher or ""))
        if not sources:
            # fallback: any anchor in source container
            for a in src_container.select(S.AI_MODE_CITATION_LINK):
                href = a.get("href")
                t = _text(a)
                if href and t:
                    if href in seen:
                        continue
                    seen.add(href)
                    sources.append(Citation(title=t, url=href, snippet=""))
    if not source_count and sources:
        source_count = len(sources)

    # Fallback to standard AI Overview container if AI Mode produced nothing.
    if not answer:
        ao_container = soup.select_one(S.AI_OVERVIEW_CONTAINER)
        if ao_container is not None:
            # remove title-ish
            answer = _text(ao_container)
            # citations from links
            if not sources:
                seen = set()
                for a in ao_container.select(S.AI_MODE_CITATION_URL_LINK):
                    href = a.get("href")
                    t = _text(a)
                    if href and href not in seen:
                        seen.add(href)
                        sources.append(Citation(title=t or href, url=href, snippet=""))
            present = bool(answer.strip())
            return AIOverview(title="AI Mode", text_markdown=answer, citations=sources, present=present)

    present = bool(answer.strip()) or bool(sources)
    return AIOverview(title="AI Mode", text_markdown=answer, citations=sources, present=present)


def extract_people_also_ask(html: str) -> list[str]:
    if not html:
        return []
    soup = BeautifulSoup(html, "lxml")
    qs = []
    # Try configured selector first.
    try:
        for span in soup.select(S.PAA_QUESTION):
            t = _text(span)
            if t and t not in qs:
                qs.append(t)
    except Exception:
        pass
    # Filter to question-like strings.
    filtered = [q for q in qs if "?" in q]
    if filtered:
        qs = filtered
    if not qs:
        # Fallback: any element whose text ends with '?'.
        seen = set()
        for el in soup.find_all(True):
            t = _text(el)
            if t and t.endswith("?") and len(t) < 200:
                # avoid duplicates from parent containers
                if t in seen:
                    continue
                # ensure not a huge container
                if el.find(True) is None or el.name in ("span", "div", S.ANCHOR, "p"):
                    seen.add(t)
                    qs.append(t)
        # dedupe preserving order
        out = []
        for q in qs:
            if q not in out:
                out.append(q)
        qs = out
    # dedupe
    out = []
    for q in qs:
        if q not in out:
            out.append(q)
    return out[:8]


def extract_related_searches(html: str) -> list[str]:
    if not html:
        return []
    soup = BeautifulSoup(html, "lxml")
    out = []
    try:
        for a in soup.select(S.RELATED_SEARCH):
            t = _text(a)
            if t and t not in out:
                out.append(t)
    except Exception:
        pass
    if not out:
        # Fallback: anchors inside a container with 'related' in id/class.
        for container in soup.find_all(True):
            cid = (container.get("id") or "") + " " + " ".join(container.get("class") or [])
            if "related" in cid.lower():
                for a in container.find_all(S.ANCHOR):
                    t = _text(a)
                    if t and t not in out:
                        out.append(t)
    return out[:8]


def extract_organic(html: str) -> list[Citation]:
    if not html:
        return []
    soup = BeautifulSoup(html, "lxml")
    out = []
    for block in soup.select(S.AI_MODE_ORGANIC_CONTAINER):
        a = block.select_one(S.AI_MODE_ORGANIC_LINK)
        h3 = block.select_one(S.H3)
        snip_el = block.select_one(S.AI_MODE_ORGANIC_SNIPPET)
        if a and h3:
            out.append(Citation(title=_text(h3), url=a.get("href", ""), snippet=_text(snip_el)))
    if not out:
        # broader fallback: any h3 with a link
        for h3 in soup.find_all(S.H3):
            a = h3.find_parent(S.ANCHOR) or h3.find(S.ANCHOR)
            if a and a.get("href", "").startswith("http"):
                out.append(Citation(title=_text(h3), url=a.get("href", ""), snippet=""))
    return out


def extract_ai_mode(html: str, query: str) -> SearchResult:
    if is_blocked(html):
        return SearchResult(query=query, blocked=True, error="blocked: unusual traffic")
    ao = extract_ai_overview(html)
    return SearchResult(
        query=query,
        ai_overview=ao,
        people_also_ask=extract_people_also_ask(html),
        related_searches=extract_related_searches(html),
        organic=extract_organic(html),
    )


# Back-compat aliases
extract_all = extract_ai_mode
