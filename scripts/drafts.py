"""The editor's drafts desk: articles Rishit K. writes himself, in the folder drafts/.

How it works (each daily run, before the AI looks for stories of its own):
1. The oldest waiting draft in drafts/ is picked first. One draft fills one publishing slot; when no draft is ready,
   the AI fills the slot as before.
2. Every link in the draft is opened. Only links to approved outlets (data/sources.json) are used as sources;
   other links are listed in the note and ignored.
3. generate_followup.py rewrites the draft into the house voice and the site's format, keeping the editor's facts,
   angle and order, then runs the usual claim-by-claim check.
4. Published: the draft moves to drafts/published/ and the article carries the byline "Rishit K.".
   Held: nothing is published. A note next to the draft (<name>.NOTE.md) lists what to fix. Edit the draft and save
   it: a changed draft is tried again in the next run. An unchanged held draft is never retried (no cost).

This file has no AI calls and no network calls of its own except reading the draft's links (fetch below), so it can
be tested on its own.
"""
import hashlib
import json
import time
import os
import re
from datetime import datetime, timezone

DRAFTS_DIR = "drafts"
PUBLISHED_DIR = os.path.join(DRAFTS_DIR, "published")
READY_DIR = os.path.join(DRAFTS_DIR, "ready")   # articles the editor already approved (from the chat desk): reports
CASES_DIR = os.path.join(DRAFTS_DIR, "cases")   # approved case work: verdicts, updates, open cases, reopenings
REPORTS_PER_DAY_WHILE_CASES_WAIT = 1            # case work first: one report a day while case drafts wait
LOG_PATH = os.path.join("data", "drafts_log.json")
# Raise this when the site's own checks are fixed: every held draft is then tried once more without being edited.
RULES = 8   # 29 Dec 2026: the check flags lines instead of rewriting them, and reads dates and bylines properly
FETCH_TRIES = 2          # each source page is tried twice in a run, RETRY_PAUSE seconds apart
RETRY_PAUSE = 10
# Archive fallback (11 Dec 2026): some official sites (nhtsa.gov, news.samsung.com/global) refuse GitHub's servers,
# and some pages are built by script (binance.com). When a page cannot be read directly, the Internet Archive's copy
# of the SAME page is read instead. The article still cites the original page; the copy only lets the robot read it.
GUESSED_DAY = re.compile(r"-01$")   # a date guess on the 1st comes from an address like /2024/04/, not from the page
MORE_TEXT_CHARS = 6000   # visible page text the article reader left out (captions, notices, boxes), for the checker
ARCHIVE_API = "https://archive.org/wayback/available"
ARCHIVE_SAVE = "https://web.archive.org/save/"
ARCHIVE_UA = "ColdCaseTech/1.0 (+https://coldcasetech.com/about/; reading official pages cited by the editor)"
ARCHIVE_FRESH_DAYS = 14   # an older copy may predate the news, so a new copy is asked for first
ARCHIVE_STAMP = re.compile(r"/web/(\d{14})")
ARCHIVE_MAX_PER_RUN = 3   # each try can take up to ~2 minutes, and the run has a time limit
_archive_tries = 0
MAX_WAITS = 2            # a page that will not open makes the article wait this many runs before it is re-sourced
BYLINE = "Rishit K."
DRAFT_EXT = (".md", ".txt")
SKIP_NAMES = {"readme.md", "master_prompt.md", "writer_prompt.md"}
MAX_LINKS = 20                # links read per draft (the first 20 in the draft)
EXTRA_PATH = os.path.join("data", "draft_sources.json")   # extra outlets accepted for drafts only
MARKET_DATA = "market data (prices only)"
MIN_WORDS = 60                # shorter drafts are held without spending an AI request
EXCERPT_CHARS = 20000   # about 3,000 words: the whole article text of almost any page

URL_RE = re.compile(r"https?://[^\s<>()\[\]\"']+")


def _now():
    return datetime.now(timezone.utc)


def load_log(path=LOG_PATH) -> dict:
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def save_log(log: dict, path=LOG_PATH):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(log, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")


def digest(text: str) -> str:
    return hashlib.sha256(" ".join(text.split()).encode("utf-8")).hexdigest()[:16]


def is_draft_file(name: str) -> bool:
    low = name.lower()
    no_ext = "." not in low   # "AA3" created on GitHub without ".md" still counts
    return ((low.endswith(DRAFT_EXT) or no_ext) and low not in SKIP_NAMES and not low.endswith(".note.md")
            and not low.startswith((".", "_")) and low not in ("readme", "license"))


def key(path: str) -> str:
    """The log key: the path inside drafts/ ("nvidia.md" or "ready/nvidia.md")."""
    return os.path.relpath(path, DRAFTS_DIR).replace(os.sep, "/")


def is_ready(path: str) -> bool:
    """An approved article (drafts/ready/ or drafts/cases/): published word for word after the checks."""
    return key(path).startswith(("ready/", "cases/"))


def priority(path: str) -> int:
    """Publishing order (7 Dec 2026). The type line and the case: line decide it, not the folder, so a draft in the
    wrong folder still goes in the right order: 0 verdict on our case, 1 reopening, 2 new open case,
    3 verdict on a promise we never covered, 4 news report, 5 a plain draft the site rewrites.
    A draft with the editor's "first: yes" line goes ahead of all of these (see is_first and run_drafts)."""
    if not is_ready(path):
        return 5
    try:
        r = parse_ready(open(path, encoding="utf-8").read())
    except (OSError, UnicodeDecodeError):
        return 5
    ours = bool((r.get("fields") or {}).get("case_ref"))
    kind = r["type"]
    if kind == "closed":
        return 0 if ours else 3
    if kind == "open":
        return 1 if ours else 2
    if kind == "report":
        return 4
    return 3 if key(path).startswith("cases/") else 4   # no type line: the site decides; cases/ first


def reports_today(log: dict, now=None) -> int:
    """Reports published from approved drafts today (UTC)."""
    day = (now or _now()).strftime("%Y-%m-%d")
    return sum(1 for e in log.values() if isinstance(e, dict) and e.get("status") == "published"
               and str(e.get("published", "")).startswith(day) and e.get("kind") == "report")


def note_path(path: str) -> str:
    return os.path.splitext(path)[0] + ".NOTE.md"


def pending(log: dict, folder=DRAFTS_DIR, now=None) -> list[str]:
    """Drafts ready to try, oldest first (the day they were first seen, then the file name).
    A held draft is skipped until its text changes."""
    now = now or _now()
    out = []
    try:
        names = sorted(os.listdir(folder))
    except OSError:
        return []
    for name in names:
        path = os.path.join(folder, name)
        if not os.path.isfile(path) or not is_draft_file(name):
            continue
        try:
            text = open(path, encoding="utf-8").read()
        except (OSError, UnicodeDecodeError):
            continue
        if not text.strip():
            continue
        entry = log.setdefault(key(path), {})
        entry.setdefault("first_seen", now.strftime("%Y-%m-%dT%H:%M:%SZ"))
        if entry.get("status") == "held" and entry.get("hash") == digest(text) and entry.get("rules") == RULES:
            continue   # held and unchanged; a fix to the site's checks (a new RULES) gives it one more try
        out.append(path)
    return sorted(out, key=lambda p: (log[key(p)]["first_seen"], os.path.basename(p)))


HTML_CITE = re.compile(r"<\s*(sup|a|span)\b", re.I)

DOCS_ESCAPE = re.compile(r"\\([\\`*_{}\[\]()#+\-.!|>~<])")


def unmangle(text: str) -> str:
    """Undo what Google Docs' "Download as Markdown" (and similar editors) do to a pasted article: every line made a
    "# " heading, and Markdown signs escaped with a backslash (\\[Meta](...), \\*\\*bold\\*\\*, \\- list). The words
    themselves are not changed."""
    lines = text.splitlines()
    filled = [l for l in lines if l.strip()]
    headed = bool(filled) and sum(1 for l in filled if re.match(r"^#\s", l) or l.strip() == "#") >= 0.6 * len(filled)
    if headed:
        lines = [re.sub(r"^#(\s|$)", "", l, count=1) for l in lines]
    out = "\n".join(lines)
    if not (headed or DOCS_ESCAPE.search(out)):
        return text
    out = DOCS_ESCAPE.sub(r"\1", out)
    out = re.sub(r"(?m)^([ \t]*\|.*\|)[ \t]*\n(?:[ \t]*\n)+(?=[ \t]*\|)", r"\1\n", out)   # table rows back together
    return re.sub(r"\n[ \t]*\n(?:[ \t]*\n)+", "\n\n", out)   # Docs' extra empty paragraphs


# Page-data lines the chat desk writes under the type line. When present they are used exactly as written (and checked
# like the article); when absent the site writes them. "verdict" is closed only; "due" and "due date" are open only.
FIELD_KEYS = {"verdict": "verdict_score", "then": "original_claim", "now": "current_reality",
              "summary": "summary_description", "due": "due_text", "due date": "due_date",
              "case": "case_ref"}   # case: CC-0057 (or the case's address) = a verdict, update or reopening on our case
FIELD_LINE = re.compile(r"^(verdict|then|now|summary|due date|due_date|due|case)\s*:\s*(\S.*)$", re.I)
# "first: yes" on its own line (10 Dec 2026): the editor's "publish this one next" flag. It jumps ahead of every other
# draft, case work included, and is never published (the line is taken out before the article is read).
FIRST_LINE = re.compile(r"^\s*\**\s*first\s*:\s*(yes|y|true|no|n|false)\s*\**\s*$", re.I)


def take_first(text: str) -> tuple[str, bool]:
    """Remove any "first: yes" / "first: no" line. Returns (text without it, True when the editor wrote first: yes)."""
    first, kept = False, []
    for line in text.splitlines():
        m = FIRST_LINE.match(line)
        if m:
            first = first or m.group(1).lower() in ("yes", "y", "true")
            continue
        kept.append(line)
    return "\n".join(kept), first


# "checked: yes" on its own line (29 Dec 2026): the editor opened the source and confirms the lines the check flagged.
CHECKED_LINE = re.compile(r"^\s*\**\s*checked\s*:\s*(yes|y|true|no|n|false)\s*\**\s*$", re.I)


def take_checked(text: str) -> tuple[str, bool]:
    """Remove any "checked: yes" line. Returns (text without it, True when the editor confirmed the flagged lines)."""
    ok, kept = False, []
    for line in text.splitlines():
        m = CHECKED_LINE.match(line)
        if m:
            ok = ok or m.group(1).lower() in ("yes", "y", "true")
            continue
        kept.append(line)
    return "\n".join(kept), ok


def is_first(path: str) -> bool:
    """True when the draft carries the editor's "first: yes" line."""
    try:
        return take_first(unmangle(open(path, encoding="utf-8").read()))[1]
    except (OSError, UnicodeDecodeError):
        return False
VERDICTS = {"delivered": "Delivered", "partially delivered": "Partially Delivered", "not delivered": "Not Delivered"}


def parse_ready(text: str) -> dict:
    """An approved article from the chat desk: first line "# Headline", then "type: closed|open|report|update"
    (optional; "update" = a dated update to one of our open cases, with a "case:" line),
    then the body with inline [Outlet](URL) citations. Code-fence lines (```) and any "## Sources" section are
    ignored, so the chat's code block can be pasted as it is. Text that went through Google Docs is repaired.
    A "first: yes" line (the editor's publish-next flag) is taken out and reported as "first"."""
    text, first = take_first(unmangle(text))
    text, confirmed = take_checked(text)
    lines = [l for l in text.strip().splitlines() if not l.strip().startswith("```")]
    headline, kind = "", ""
    while lines and not headline:
        headline = lines.pop(0).strip().lstrip("#").strip()
    headline = re.sub(r"^(title|headline)\s*:\s*", "", headline, flags=re.I)
    fields = {}
    while lines:   # the type line and the optional page-data lines, in any order, before the article itself
        line = lines[0].strip()
        m = re.match(r"^type\s*:\s*(closed|open|report|update)\b", line, re.I)
        f = FIELD_LINE.match(line)
        if not line:
            lines.pop(0)
        elif m:
            kind = m.group(1).lower()
            lines.pop(0)
        elif f:
            fields[FIELD_KEYS[f.group(1).lower().replace("_", " ")]] = f.group(2).strip()
            lines.pop(0)
        else:
            break
    body = "\n".join(lines).strip()
    body = re.split(r"(?mi)^#{1,3}\s*sources\s*$", body)[0].strip()
    links = []
    for u in URL_RE.findall(body):
        u = u.rstrip(".,;:!?*_")
        if u not in links:
            links.append(u)
    return {"headline": headline, "type": kind, "fields": fields, "body": body, "links": links,
            "words": len(re.sub(URL_RE, " ", body).split()), "html": bool(HTML_CITE.search(body)), "first": first,
            "checked": confirmed}


def parse(text: str) -> dict:
    """Title = the first non-empty line (a leading # is fine). Body = the rest. Links = every http(s) address
    in the draft, in order, without duplicates. Text that went through Google Docs is repaired.
    A "first: yes" line is taken out (it is the editor's publish-next flag, not part of the article)."""
    text, first = take_first(unmangle(text))
    lines = text.strip().splitlines()
    title = ""
    while lines and not title:
        title = lines.pop(0).strip().lstrip("#").strip()
    title = re.sub(r"^(title|headline)\s*:\s*", "", title, flags=re.I)
    body = "\n".join(lines).strip()
    links = []
    for u in URL_RE.findall(text):
        u = u.rstrip(".,;:!?*_")
        if u not in links:
            links.append(u)
    return {"title": title, "body": body, "links": links, "words": len(re.sub(URL_RE, " ", body).split()),
            "first": first}


def load_extra(path=EXTRA_PATH) -> list[dict]:
    """The extra outlets accepted for drafts only (data/draft_sources.json)."""
    try:
        with open(path, encoding="utf-8") as f:
            return [o for o in json.load(f).get("outlets", []) if o.get("name") and o.get("domains")]
    except (OSError, ValueError, AttributeError):
        return []


def load_editor_list(path=EXTRA_PATH) -> set:
    """The outlets from data/sources.json the editor's articles may use (proven readable by the chat desk and the
    robot). Empty means no restriction."""
    try:
        with open(path, encoding="utf-8") as f:
            return set(json.load(f).get("editor_list") or [])
    except (OSError, ValueError, AttributeError):
        return set()


def extra_outlet(url: str, extra: list[dict], host_of):
    host = host_of(url)
    for o in extra:
        if any(host == d or host.endswith("." + d) for d in o["domains"]):
            return o
    return None


# Website names that are never a company's own site, even when the word appears in a headline.
NOT_A_COMPANY = {"news", "blog", "blogs", "tech", "daily", "times", "post", "review", "reviews", "report", "wiki",
                 "wikipedia", "medium", "substack", "reddit", "twitter", "youtube", "facebook", "instagram", "linkedin",
                 "github", "google", "wordpress", "blogspot", "yahoo", "msn", "forbes", "motley", "seekingalpha",
                 "the", "new", "now", "app", "web", "get", "top", "big", "all", "one", "out", "who", "how", "why",
                 "abc", "cbs", "nbc", "fox", "aol", "ign"}
_TWO_PART_ENDINGS = {"co.uk", "co.jp", "com.au", "co.in", "com.br", "co.kr", "com.cn", "co.nz", "com.sg", "com.hk",
                     "co.za", "com.tw", "co.il"}


def company_label(host: str) -> str:
    """'decart' for decart.ai or www.decart.ai, 'sony' for sony.co.jp."""
    parts = (host or "").lower().split(".")
    if len(parts) < 2:
        return ""
    if ".".join(parts[-2:]) in _TWO_PART_ENDINGS and len(parts) >= 3:
        return parts[-3]
    return parts[-2]


def own_site(url: str, headline: str, host_of) -> str:
    """The company's name as written in the headline when the link is that company's own website (for example
    decart.ai in a headline that names Decart). Returns "" otherwise. Only plain names of 3+ letters count."""
    label = company_label(host_of(url))
    if len(label) < 3 or not label.isalpha() or label in NOT_A_COMPANY:   # 3 letters: NIO, AMD, IBM, BYD
        return ""
    m = re.search(r"\b" + re.escape(label) + r"\b", headline or "", re.I)
    return m.group(0) if m else ""


def archive_copy(url: str, get=None, now=None) -> tuple[str, str]:
    """The Internet Archive's copy of url: (html, copy address), or ("", "") when there is no readable copy.
    A recent copy is used as it is; when the newest is older than ARCHIVE_FRESH_DAYS (or there is none), the Archive
    is asked to save the page now, and the older copy is the fallback. Never raises."""
    if get is None:
        import requests
        get = requests.get
    now = now or _now()
    head = {"User-Agent": ARCHIVE_UA}
    stamp = ""
    try:
        r = get(ARCHIVE_API, params={"url": url, "timestamp": now.strftime("%Y%m%d%H%M%S")}, headers=head, timeout=20)
        snap = ((r.json() or {}).get("archived_snapshots") or {}).get("closest") or {}
        if snap.get("available") and str(snap.get("status", "200")) == "200":
            stamp = str(snap.get("timestamp", ""))[:14]
    except Exception:
        stamp = ""
    fresh = False
    if stamp:
        try:
            age = now - datetime.strptime(stamp, "%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)
            fresh = age.days < ARCHIVE_FRESH_DAYS
        except ValueError:
            stamp = ""
    if not fresh:
        try:
            r = get(ARCHIVE_SAVE + url, headers=head, timeout=60, allow_redirects=True)
            m = ARCHIVE_STAMP.search(r.headers.get("Content-Location", "") or r.url or "")
            if r.status_code == 200 and m:
                stamp = m.group(1)
        except Exception:
            pass
    if not stamp:
        return "", ""
    try:
        r = get(f"https://web.archive.org/web/{stamp}id_/{url}", headers=head, timeout=45, allow_redirects=True)
        html = r.text if r.status_code == 200 else ""
    except Exception:
        html = ""
    if len(html or "") < 2000 or re.search(r"access denied|request blocked|just a moment\.\.\.|are you a robot|captcha",
                                           (html or "")[:20000], re.I):
        return "", ""
    return html, f"https://web.archive.org/web/{stamp}/{url}"


def archive_note(tried: bool, outlet: dict) -> str:
    """The end of a "Not used" note: what happened with the Internet Archive's copy."""
    if tried:
        return ", and the Internet Archive had no readable copy)."
    if outlet.get("tier") == "A":
        return (f"; the Internet Archive was not tried: this run's {ARCHIVE_MAX_PER_RUN} tries were used. Save the "
                "draft again to retry).")
    return ")."


def read_facts(html: str, url: str, data: dict, text: str) -> dict:
    """The date, byline and extra text of a page, for its entry in the sources list. A date the page does not give
    itself is left empty (never the reader's guess from an image address); "read_on" then says when it was read."""
    try:
        from source_discovery import page_facts
        facts = page_facts(html, url)
    except Exception as e:
        print(f"[drafts] {url}: the page's own date and byline could not be read ({str(e)[:80]}).")
        facts = {"date": "", "dates": [], "page_top": "", "page_text": ""}
    date, dates = facts["date"], list(facts["dates"])
    if not date:
        guess = str((data or {}).get("date") or "")[:10]
        if re.match(r"^\d{4}-\d\d-\d\d$", guess) and not GUESSED_DAY.search(guess):
            date = guess
    have = " ".join((text or "").split()).lower()
    more, size = [], 0
    for line in facts["page_text"].splitlines():
        flat = " ".join(line.split())
        if len(flat) < 20 or flat.lower()[:80] in have or flat in more:
            continue
        size += len(flat)
        if size > MORE_TEXT_CHARS:
            break
        more.append(flat)
    out = {"date": date, "dates": dates, "page_top": facts["page_top"], "more_text": "\n".join(more),
           "page_text": facts["page_text"]}
    if not dates:
        out["read_on"] = _now().strftime("%Y-%m-%d")
    return out


def for_ai(sources: list[dict]) -> list[dict]:
    """The sources as the AI sees them: without the raw page text and the robot's own working fields."""
    out = []
    for s in sources:
        x = {k: v for k, v in s.items() if k not in ("page_text", "dates", "read_on") and v != ""}
        if not s.get("dates") and "read_on" in s:
            x["date"] = "not stated on the page (do not judge any date by it)"
        out.append(x)
    return out


def settle_dates(sources: list[dict], body: str, dates_of) -> None:
    """A page can give two publication days (a US evening post is one day on screen and the next in its code). When
    the editor's article names one of them, that is the one used on the page."""
    full, _, _ = dates_of(body or "")
    named = {f"{y:04d}-{m:02d}-{d:02d}" for y, m, d in full}
    for s in sources:
        hits = [d for d in s.get("dates") or [] if d in named]
        if hits and s.get("date") not in named:
            s["date"] = hits[0]


def gather(links: list[str], cfg, fetch_html, extract, outlet_for, host_of, parse_date, iso, strip_tracking, extra=None,
           headline: str = "", editor=None, archive=None):
    """Open each link. Returns (sources, notes). Outlets on the approved list (data/sources.json) keep their tier;
    the extra draft-only outlets (data/draft_sources.json) count as Tier B newsrooms, as market data that may be
    cited for share prices only, or (kind "company") as a company's own website. A company's own website also counts
    when the headline names that company (decart.ai for a story about Decart): an official, Tier A source.
    The helpers are passed in from source_discovery so tests can replace the network."""
    global _archive_tries
    sources, notes = [], []
    extra = load_extra() if extra is None else extra
    editor = load_editor_list() if editor is None else editor
    for raw in links[:MAX_LINKS]:
        url = strip_tracking(raw)
        o = outlet_for(url, cfg)
        if o and editor and o.get("tier") != "A" and o["name"] not in editor:
            o = None   # a newsroom approved for the AI desk but not on the editor's list (the chat desk cannot read it)
        kind = None
        if o:
            kind = "official" if o["tier"] == "A" else "newsroom"
        else:
            x = extra_outlet(url, extra, host_of)
            if x and x.get("kind") in ("company", "official"):
                o, kind = {"name": x["name"], "tier": "A"}, "official"
            elif x:
                o = {"name": x["name"], "tier": "B"}
                kind = MARKET_DATA if x.get("kind") == "market data" else "newsroom"
            else:
                own = own_site(url, headline, host_of)
                if own:
                    o, kind = {"name": own, "tier": "A"}, "official"
        if not o:
            notes.append(f"Not used: {url} ({host_of(url)} is not on the editor's list of sources, and it is not the "
                         "own website of a company named in the headline. The list is on the About page and in "
                         "data/draft_sources.json).")
            continue
        for attempt in range(FETCH_TRIES):   # a green source that fails once is usually a brief block or timeout
            try:
                html = fetch_html(url)
            except Exception:
                html = None
            data = extract(html, url) if html else None
            text = (data or {}).get("text") or ""
            if html and len(text) >= 300:
                break
            if attempt + 1 < FETCH_TRIES:
                time.sleep(RETRY_PAUSE)
        copy, tried = "", False
        if (not html or len(text) < 300) and o["tier"] == "A" and _archive_tries < ARCHIVE_MAX_PER_RUN:
            # An official page that is blocked or built by script: read the Internet Archive's copy instead.
            # Official pages only, never a newsroom (a newsroom's paywall stays a paywall).
            why = "the page did not open" if not html else "too little readable text on the page"
            print(f"[drafts] {url}: {why}; trying the Internet Archive's copy.")
            tried = True
            _archive_tries += 1
            a_html, a_where = (archive or archive_copy)(url)
            a_data = extract(a_html, url) if a_html else None
            a_text = (a_data or {}).get("text") or ""
            if a_html and len(a_text) >= 300:
                html, data, text, copy = a_html, a_data, a_text, a_where
                notes.append(f"Read from the Internet Archive's copy: {url} ({why} for the site's robot; copy: "
                             f"{a_where}). The article still cites the original page.")
                print(f"[drafts] read from the Internet Archive's copy: {a_where}")
        if not html:
            notes.append(f"Not used: {url} (the page did not open: blocked, moved or timed out"
                         + archive_note(tried, o))
            continue
        if len(text) < 300:
            notes.append(f"Not used: {url} (too little readable text on the page, often a paywall"
                         + archive_note(tried, o))
            continue
        if any(s["url"] == url for s in sources):
            continue
        sources.append({
            "outlet": o["name"],
            "tier": o["tier"],
            "kind": kind,
            "title": (data or {}).get("title") or url,
            "url": url,
            "excerpt": text[:EXCERPT_CHARS],
            **read_facts(html, url, data, text),
            **({"archive": copy} if copy else {}),
        })
    if len(links) > MAX_LINKS:
        notes.append(f"Only the first {MAX_LINKS} links were read.")
    sources.sort(key=lambda s: (s["tier"] != "A", s["date"] or "9999"))
    return sources, notes


def enough_sources(sources: list[dict]) -> str:
    """The site's sourcing rule for tech: one official source, or two different outlets. Returns "" when met."""
    counted = [s for s in sources if s.get("kind") != MARKET_DATA]
    if any(s["tier"] == "A" for s in counted) or len({s["outlet"] for s in counted}) >= 2:
        return ""
    if not counted:
        return "No approved source or newsroom could be read (price tables alone do not count)."
    return (f"Only one newsroom ({counted[0]['outlet']}) could be read; the rule is one official source or two "
            "different outlets.")


def hold(path: str, log: dict, text: str, reasons: list[str], notes=(), now=None, can_confirm: bool = False):
    """Mark a draft as held and write the note next to it. can_confirm: the editor may settle it with "checked: yes"."""
    now = now or _now()
    name = os.path.basename(path)
    entry = log.setdefault(key(path), {})
    entry.update({"status": "held", "hash": digest(text), "rules": RULES, "checked": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
                  "reasons": list(reasons)[:12]})
    lines = [f"# Not published yet: {name}", "",
             f"Checked {now.strftime('%d %b %Y, %H:%M')} UTC. Nothing was published.", "",
             "## What to fix", ""]
    lines += [f"- {r}" for r in reasons] or ["- (no reason recorded)"]
    if notes:
        lines += ["", "## Links", ""] + [f"- {n}" for n in notes]
    lines += ["", "## Then", "",
              f"Edit `{name}` and save it (Commit changes). A changed draft is tried again in the next run.",
              *(["", "**You opened the source and your line is right?** Add this line on its own under the headline, and "
                 "the article goes out exactly as you wrote it:", "", "```", "checked: yes", "```", ""] if can_confirm else []),
              "This note is replaced or removed automatically. Lines you are unsure of can simply be deleted.", ""]
    with open(note_path(path), "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"[drafts] HELD {name}: " + " | ".join(reasons[:4]))


def published(path: str, log: dict, text: str, article_file: str, now=None, kind: str = "") -> str:
    """Move the draft to drafts/published/ (with the date), remove its note and record the article."""
    now = now or _now()
    name = os.path.basename(path)
    k = key(path)
    os.makedirs(PUBLISHED_DIR, exist_ok=True)
    target = os.path.join(PUBLISHED_DIR, f"{now:%Y-%m-%d}-{name}")
    n = 2
    while os.path.exists(target):
        base, ext = os.path.splitext(name)
        target = os.path.join(PUBLISHED_DIR, f"{now:%Y-%m-%d}-{base}-{n}{ext}")
        n += 1
    os.replace(path, target)
    if os.path.exists(note_path(path)):
        os.remove(note_path(path))
    entry = log.pop(k, {})
    log[key(target)] = {"status": "published", "hash": digest(text), "article": article_file,
                                     "first_seen": entry.get("first_seen", ""),
                                     "published": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "kind": kind}
    print(f"[drafts] PUBLISHED {name} as {article_file}; the draft is now {target}")
    return target


def should_wait(log: dict, path: str, text: str, notes: list) -> bool:
    """A source on the editor's list that did not open (or showed almost no text) is usually a temporary block or
    timeout. Instead of re-sourcing the editor's lines at once, the article waits for the next run, up to MAX_WAITS
    times; after that the unreadable source is dropped and its lines are re-sourced or removed."""
    temporary = [n for n in notes if n.startswith("Not used") and ("did not open" in n or "too little readable" in n)]
    if not temporary:
        return False
    entry = log.setdefault(key(path), {})
    if entry.get("waits_hash") != digest(text):
        entry["waits_hash"], entry["waits"] = digest(text), 0
    if entry.get("waits", 0) >= MAX_WAITS:
        return False
    entry["waits"] = entry.get("waits", 0) + 1
    save_log(log)
    return True


def write_notes(target: str, article_file: str, notes: list, confirmed: bool = False) -> str:
    """Lines the check pointed at although the article was published exactly as written (nothing was changed)."""
    path = os.path.splitext(target)[0] + ".CHECK.md"
    out = ["# Published as you wrote it, with notes", "",
           f"Published as `{article_file}`. The check changed nothing.",
           ("You confirmed these lines with `checked: yes`:" if confirmed else
            "These are small points that did not stop it. Change the article only if you agree:"), ""]
    out += [f"- {n}" for n in notes]
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")
    print(f"[drafts] {len(notes)} note(s) for the editor are in {path}; the article was not changed")
    return path


def forget_missing(log: dict, folder=DRAFTS_DIR):
    """Drop log entries for drafts that were deleted (published ones are kept as the record)."""
    for k in list(log):
        if log[k].get("status") != "published" and not os.path.exists(os.path.join(folder, k)):
            log.pop(k)
