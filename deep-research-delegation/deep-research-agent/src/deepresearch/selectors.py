# src/deepresearch/selectors.py
# Centralized selectors. Google changes these frequently; update here only.
# Ported from IgorWarzocha/Opencode-Google-AI-Search-Plugin (src/index.ts).

CONSENT_ACCEPT = "#L2AGLb"

# Google AI Mode (udm=50) extraction selectors (from the plugin)
AI_MODE_ROOT_SELECTORS = ('[data-aimmrs="true"]', "#aim-chrome-initial-inline-async-container", '[data-aim-chrome-rendered="true"]')
AI_MODE_MAIN = ".mZJni.Dn7Fzd"
AI_MODE_CONTENT = ".Zkbeff"
AI_MODE_BLOCK_SELECTORS = '[role="heading"], h1, h2, h3, h4, h5, h6, .Y3BBE, .Fv6NCb, table, ul, ol, p'
AI_MODE_TABLE = ".Fv6NCb"
AI_MODE_SOURCE_CONTAINER = ".ofHStc"
AI_MODE_CONSENT_PHRASES = ("Before you continue to Google Search", "We use cookies", "By using our services, you agree", "We value your privacy")
AI_MODE_STABILITY_MARKER = "AI responses may include mistakes"

# AI Mode organic result selectors
AI_MODE_ORGANIC_CONTAINER = "div.g, div[data-sokoban-container], div[data-hveid]"
AI_MODE_ORGANIC_LINK = "a[href^='http']"
AI_MODE_ORGANIC_SNIPPET = "div.VwiC3b, span.aCOpRe, div[data-sncf]"

# Citation link selectors
AI_MODE_CITATION_LINK = "a[href]"
AI_MODE_CITATION_URL_LINK = "a[href^='http']"
# Google standard search (AI Overview) — fallback selectors
AI_OVERVIEW_TITLE = "div[jsname][role='heading'] strong"
AI_OVERVIEW_CONTAINER = "div[jsname][data-rl]"
AI_OVERVIEW_SHOW_MORE = "div[aria-label='Show more AI Overview']"

# People Also Ask
PAA_QUESTION = ".related-question-pair span, [data-paa] span, .PaaQuestion span"

# Related searches
RELATED_SEARCH = "#related a, .related-searches a, [id*='related'] a"

# Block detection
BLOCKED_MARKER = "Our systems have detected unusual traffic"
CAPTCHA_MARKER = "unusual traffic from your computer network"
SORRY_MARKER = "/sorry/"

# --- Class-name literals used when classifying AI Mode blocks ---
OTQKPB = "otQkpb"
AI_MODE_HEADING_CLASS = "otQkpb"
HEADING_CLASS = "otQkpb"

FV6NCB = "Fv6NCb"
AI_MODE_TABLE_CLASS = "Fv6NCb"

Y3BBE = "Y3BBE"
AI_MODE_PARAGRAPH_CLASS = "Y3BBE"
PARAGRAPH_CLASS = "Y3BBE"

# --- Structural (tag/selector) literals used by extract.py ---
TABLE = "table"
HTML_TABLE = "table"
AI_MODE_TABLE_ELEMENT = "table"

TR = "tr"
TABLE_ROW = "tr"
HTML_TABLE_ROW = "tr"
AI_MODE_TABLE_ROW = "tr"

TABLE_CELL = "th,td"
TABLE_CELLS = "th,td"
HTML_TABLE_CELL = "th,td"
AI_MODE_TABLE_CELL = "th,td"

UL = "ul"
HTML_UL = "ul"
HTML_LIST = "ul"
UNORDERED_LIST = "ul"
AI_MODE_LIST = "ul"

SCOPE_LI = ":scope > li"
LIST_ITEM = ":scope > li"
LIST_ITEMS = ":scope > li"
CHILD_LI = ":scope > li"
AI_MODE_LIST_ITEM = ":scope > li"

ANCHOR = "a"
LINK = "a"
HTML_LINK = "a"
HTML_ANCHOR = "a"
AI_MODE_LINK = "a"
A_TAG = "a"

H3 = "h3"
HEADING_3 = "h3"
HTML_H3 = "h3"
AI_MODE_H3 = "h3"
