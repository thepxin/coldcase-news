"""Hard, non-AI checks run on every article before it can be published.

An article is rejected (not fixed) if ANY of these fail:
  1. Links: every link points to one of the approved sources it was written from. No other links.
  2. Numbers: every figure (counts, money, percentages) appears in at least one source.
  3. Dates and years: every date and year matches one in a source, or a source's publication date.
  4. CVE IDs: every CVE ID appears in a source.
  5. No conclusions: no lesson, opinion or prediction phrasing.
  6. Explicit citations: every paragraph, bullet and table row carries a clickable source link,
     and every source the article was written from is cited at least once.
These rules are deliberately strict: when in doubt, the article is not published.
"""
import re
from datetime import date, timedelta

MONTHS = {m: i for i, m in enumerate(
    ["january", "february", "march", "april", "may", "june", "july", "august", "september", "october", "november", "december"], 1)}
MONTHS.update({m[:3]: i for m, i in list(MONTHS.items())})
MONTHS["sept"] = 9
WORD_NUMBERS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
                "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15, "sixteen": 16, "seventeen": 17,
                "eighteen": 18, "nineteen": 19, "twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "hundred": 100, "dozen": 12}
MULT = {"thousand": 1e3, "k": 1e3, "million": 1e6, "m": 1e6, "mn": 1e6, "billion": 1e9, "bn": 1e9, "b": 1e9, "trillion": 1e12, "tn": 1e12}
OPINION = re.compile(
    r"\b(lessons?|takeaways?|we believe|in our view|we think|should consider|it is likely|will likely|probably|"
    r"it remains to be seen|this shows that|this highlights|highlights the|underscores|serves as a reminder|wake-up call|"
    r"needless to say|clearly demonstrates|proves that)\b", re.I)

MD_LINK = re.compile(r"\]\(([^)\s]+)\)")
BARE_URL = re.compile(r"https?://[^\s)\]>\"']+")
CVE = re.compile(r"\bCVE-\d{4}-\d{4,7}\b", re.I)
ISO_DATE = re.compile(r"\b(19|20)\d{2}-(0[1-9]|1[0-2])-(0[1-9]|[12]\d|3[01])\b")
MONTH_NAMES = r"(jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|jun(?:e)?|jul(?:y)?|aug(?:ust)?|sep(?:t(?:ember)?)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)"
MDY = re.compile(MONTH_NAMES + r"\.?\s+(\d{1,2})(?:st|nd|rd|th)?(?:,?\s+((?:19|20)\d{2}))?\b", re.I)
DMY = re.compile(r"\b(\d{1,2})(?:st|nd|rd|th)?\s+" + MONTH_NAMES + r"\.?,?(?:\s+((?:19|20)\d{2}))?\b", re.I)
YEAR = re.compile(r"(?<![\d\-/.])((?:19|20)\d{2})(?![\d\-/])")
NUMBER = re.compile(
    r"(?<![\w.\-/])([$€£₹])?\s?(\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)?)\s?(%|percent\b|per cent\b|"
    r"thousand\b|million\b|billion\b|trillion\b|mn\b|bn\b|tn\b|[kKmMbB]\b)?", re.I)
DIGIT_OUTLETS = {"9to5Mac", "9to5Google", "9to5Toys", "404 Media", "1Password"}
NEGATIVE_PCT = re.compile(r"(?<![\w.])[-−–]\s?(\d+(?:\.\d+)?)\s?(?:%|percent\b|per cent\b)", re.I)
WORD_NUMBER = re.compile(r"\b(" + "|".join(WORD_NUMBERS) + r")\b(?:\s+(thousand|million|billion|trillion))?", re.I)


TRACKING = re.compile(r"([?&])(utm_[a-z_]+|fbclid|gclid|dclid|mc_cid|mc_eid|ref_src|guccounter)=[^&#]*", re.I)


def _norm_url(u):
    """Compare addresses without tracking codes, anchors or a trailing slash."""
    u = u.strip().split("#")[0]
    u = TRACKING.sub(r"\1", u)
    u = re.sub(r"[?&]+$", "", re.sub(r"\?&+", "?", re.sub(r"&{2,}", "&", u)))
    return u.rstrip("/.,;:").lower()


def _strip_for_numbers(text):
    t = re.sub(r"\[[^\]]*\]\([^)\s]+\)", " ", text)   # a whole citation link: outlet names like 9to5Mac are not figures
    t = MD_LINK.sub("]()", t)
    t = BARE_URL.sub(" ", t)
    t = CVE.sub(" ", t)
    t = ISO_DATE.sub(" ", t)
    t = MDY.sub(" ", t)
    t = DMY.sub(" ", t)
    t = YEAR.sub(" ", t)
    t = re.sub(r"\b\d{1,2}:\d{2}\b", " ", t)  # clock times
    t = re.sub(r"(?m)^\s*\d+\.\s", " ", t)  # numbered list markers
    return t


def _values(text, include_words=False):
    vals = set()
    for cur, num, unit in NUMBER.findall(text):
        try:
            v = float(num.replace(",", ""))
        except ValueError:
            continue
        u = (unit or "").lower().strip()
        if u in ("%", "percent", "per cent"):
            vals.add(("pct", round(v, 4)))
            continue
        v = v * MULT.get(u, 1)
        vals.add(("num", round(v, 4)))
    if include_words:
        for w, unit in WORD_NUMBER.findall(text):
            v = WORD_NUMBERS[w.lower()] * MULT.get((unit or "").lower(), 1)
            vals.add(("num", round(v, 4)))
    return vals


DAY_RANGE_MD = re.compile(MONTH_NAMES + r"\.?\s+(\d{1,2})\s*(?:to|through|until|and|[-–—])\s*(\d{1,2})(?:,?\s+((?:19|20)\d{2}))?\b", re.I)
DAY_RANGE_DM = re.compile(r"\b(\d{1,2})\s*(?:to|through|until|and|[-–—])\s*(\d{1,2})\s+" + MONTH_NAMES + r"\.?,?(?:\s+((?:19|20)\d{2}))?\b", re.I)
NUMBER_RANGE = re.compile(r"(?<![\w.\-/])(\d{1,3}(?:\.\d+)?)\s?[-–—]\s?(\d{1,3}(?:\.\d+)?)(?![\w\-/])")
VERSION_V = re.compile(r"\bv(?=\d)", re.I)


def _dates(text):
    full, partial, years = set(), set(), set()
    # "Nov. 3 to 6, 2026" and "9-10 December": both ends of the range are stated
    ranges = [(mn, a, b, y) for mn, a, b, y in DAY_RANGE_MD.findall(text)]
    ranges += [(mn, a, b, y) for a, b, mn, y in DAY_RANGE_DM.findall(text)]
    for mn, a, b, y in ranges:
        for d in (int(a), int(b)):
            if 1 <= d <= 31:
                mo = MONTHS[mn.lower()[:3]]
                (full.add((int(y), mo, d)) if y else partial.add((mo, d)))
    for m in ISO_DATE.finditer(text):
        y, mo, d = map(int, m.group(0).split("-"))
        full.add((y, mo, d))
    for mname, d, y in MDY.findall(text):
        mo, d = MONTHS[mname.lower()[:3]], int(d)
        if 1 <= d <= 31:
            (full.add((int(y), mo, d)) if y else partial.add((mo, d)))
    for d, mname, y in DMY.findall(text):
        mo, d = MONTHS[mname.lower()[:3]], int(d)
        if 1 <= d <= 31:
            (full.add((int(y), mo, d)) if y else partial.add((mo, d)))
    years.update(int(y) for y in YEAR.findall(text))
    return full, partial, years


def check_article(article_texts, sources, must_cite=None):
    """article_texts: list of strings (headline, then, now, body...). Returns a list of problems (empty = pass).
    must_cite: the sources that must each be cited at least once (default: all of them). A case update may also
    cite the case's original sources, but must cite every NEW source."""
    problems = []
    text = "\n".join(article_texts)
    # The whole visible page counts, not only the article reader's extract: it leaves out bylines, notices and boxes.
    src_text = "\n".join((s.get("title") or "") + "\n" + (s.get("excerpt") or "") + "\n" + (s.get("page_text") or "")
                         for s in sources)
    src_text = VERSION_V.sub("", src_text)   # "v26.11.2" states the figure 26.11.2
    src_urls = {_norm_url(s["url"]) for s in sources}

    # 1. links
    for u in set(MD_LINK.findall(text)) | set(BARE_URL.findall(MD_LINK.sub("]()", text))):
        if u.startswith("/go/") or "coldcasetech.com/go/" in u:
            problems.append(f"affiliate link inside the reporting: {u}")
        elif _norm_url(u) not in src_urls:
            problems.append(f"link not among the approved sources: {u}")

    # 2. CVE IDs
    src_cves = {c.upper() for c in CVE.findall(src_text)}
    for c in {c.upper() for c in CVE.findall(text)} - src_cves:
        problems.append(f"CVE ID not in any source: {c}")

    # 3. dates and years
    s_full, s_partial, s_years = _dates(src_text)
    for m in [ISO_DATE.search(d or "") for s in sources for d in {s.get("date") or "", *(s.get("dates") or [])}]:
        if m:
            y, mo, d = map(int, m.group(0).split("-"))
            s_full.add((y, mo, d))
            s_years.add(y)
            # A page's publish time is stored in UTC: a US evening post (shown as November 23) is stored as
            # November 24. The day before a source's own publish date therefore counts as that source's date too.
            try:
                prev = date(y, mo, d) - timedelta(days=1)
                s_full.add((prev.year, prev.month, prev.day))
            except ValueError:
                pass
    s_years |= {y for y, _, _ in s_full}
    a_full, a_partial, a_years = _dates(MD_LINK.sub("]()", text))
    for (y, mo, d) in a_full:
        if (y, mo, d) not in s_full and not ((mo, d) in s_partial and y in s_years):
            problems.append(f"date not found in sources: {y:04d}-{mo:02d}-{d:02d}")
    for (mo, d) in a_partial:
        if (mo, d) not in s_partial and not any((m2, d2) == (mo, d) for _, m2, d2 in s_full):
            problems.append(f"date not found in sources: month {mo}, day {d}")
    stripped_years_text = ISO_DATE.sub(" ", MDY.sub(" ", DMY.sub(" ", MD_LINK.sub("]()", text))))
    for y in {int(y) for y in YEAR.findall(stripped_years_text)}:
        if y not in s_years:
            problems.append(f"year not found in sources: {y}")

    # 4. numbers
    src_vals = _values(_strip_for_numbers(src_text), include_words=True)
    for a, b in NUMBER_RANGE.findall(src_text):   # "25-30 kilometres" states both 25 and 30
        src_vals |= _values(f"{a} {b} {b}%", include_words=False) if re.search(
            re.escape(b) + r"\s?(%|per ?cent)", src_text) else _values(f"{a} {b}", include_words=False)
    # A fall written with a minus sign ("-4.34%" in a price table) is reported in words ("down 4.34 per cent").
    for num in NEGATIVE_PCT.findall(src_text):
        try:
            src_vals.add(("pct", round(float(num.replace(",", "")), 4)))
        except ValueError:
            pass
    # Outlet names that contain digits ("according to 9to5Google") are names, not figures.
    named = text
    for name in sorted({(x.get("outlet") or "").strip() for x in sources} | DIGIT_OUTLETS, key=len, reverse=True):
        if name and re.search(r"\d", name):
            named = re.sub(re.escape(name), " ", named, flags=re.I)
    for kind, v in sorted(_values(_strip_for_numbers(named))):
        if (kind, v) not in src_vals:
            shown = f"{v:g}%" if kind == "pct" else (f"{v:,.0f}" if v == int(v) else f"{v:,}")
            problems.append(f"figure not found in any source: {shown}")

    # 5. explicit citations (the body is the last text passed in that contains Markdown links)
    bodies = [t for t in article_texts if "\n" in (t or "")]
    if bodies:
        problems += citation_problems(bodies[0], sources if must_cite is None else must_cite)

    # 6. conclusions / opinion
    for m in sorted({m.group(0).lower() for m in OPINION.finditer(MD_LINK.sub("]()", text))}):
        problems.append(f"conclusion or opinion wording: '{m}'")
    return problems


FIXED_LINES = {"the sources do not state a cause.", "the sources do not list open questions."}
TABLE_SEPARATOR = re.compile(r"^\|?\s*:?-{3,}")


LEADING_CITATION = re.compile(r"^\(?\s*(?:LINKREF\s*[,;]?\s*)+\)?[.!?]?\s*")


# A full stop after these is not the end of a sentence ("Harvey C. Jones", "the U.S. Commerce Department", "Nov. 17").
ABBREVIATION_END = re.compile(
    r"(?:\b[A-Z]|\b(?:[A-Z]\.)+[A-Z]|\b(?:Inc|Corp|Co|Ltd|Jr|Sr|Dr|Mr|Mrs|Ms|St|No|vs|etc|approx|Gen|Gov|Sen|Rep|"
    r"Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec|a\.m|p\.m|e\.g|i\.e))\.$")


def _open_quote(text):
    """True when a quotation is still open at the end of text (an odd number of straight quotes, or more opening
    than closing curly quotes)."""
    return text.count('"') % 2 == 1 or text.count("“") > text.count("”")


def _split_sentences(masked):
    """Split at sentence ends, but never inside a quotation ("... the product. They don't ...") and never after
    an initial or abbreviation."""
    out = []
    for part in re.split(r"(?<=[.!?])\s+(?=[A-Z\"“(])", masked):
        if out and (ABBREVIATION_END.search(out[-1].rstrip()) or _open_quote(out[-1])):
            out[-1] += " " + part
        else:
            out.append(part)
    return out


def _sentences(masked):
    """Split a line into sentences. A citation written just after the full stop ("... Virginia. ([NASA](url))")
    belongs to the sentence before it, not to the next one. Initials and abbreviations do not end a sentence."""
    out = []
    for part in _split_sentences(masked):
        m = LEADING_CITATION.match(part)
        if m and "LINKREF" in m.group(0) and out:
            out[-1] += " " + m.group(0)
            part = part[m.end():]
        if part.strip():
            out.append(part)
    return out


def uncited_lines(body, header_rows=1):
    """Lines of the body that state something but carry no [text](url) link. Headings, table headers/separators,
    blank lines and the two fixed 'The sources do not...' sentences are exempt."""
    out, in_table, table_row = [], False, 0
    for n, raw in enumerate((body or "").splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#") or line.lower() in FIXED_LINES or line == "{{< recommend >}}":
            in_table = False
            continue
        if line.startswith("|"):
            table_row = table_row + 1 if in_table else 1
            in_table = True
            if table_row <= header_rows or TABLE_SEPARATOR.match(line):
                continue
        else:
            in_table, table_row = False, 0
        if line.startswith("|"):
            if not MD_LINK.search(line):
                out.append((n, line[:120]))
            continue
        # every sentence (4+ words) must carry its own citation link
        masked = re.sub(r"\[[^\]]*\]\([^)\s]+\)", " LINKREF ", line)
        for sentence in _sentences(masked):
            words = re.sub(r"LINKREF|[*_`>-]", " ", sentence).split()
            if len(words) >= 4 and "LINKREF" not in sentence:
                out.append((n, sentence.strip()[:120]))
    return out


LINK_RE = re.compile(r"\[[^\]]*\]\([^)\s]+\)")
LEADING_LINKS = re.compile(r"^\(?\s*(?:\[[^\]]*\]\([^)\s]+\)\s*[,;]?\s*)+\)?[.!?]?\s*")


def strip_uncited(body, header_rows=1):
    """Remove every sentence (and table row) that carries no source link. Removing text can never add an unsupported
    claim, so this is a safe repair for drafts that only failed the citation rule. Returns (new_body, removed)."""
    out_lines, removed, in_table, table_row = [], [], False, 0
    for raw in (body or "").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or line.lower() in FIXED_LINES or line == "{{< recommend >}}":
            in_table, table_row = False, 0
            out_lines.append(raw)
            continue
        if line.startswith("|"):
            table_row = table_row + 1 if in_table else 1
            in_table = True
            if table_row <= header_rows or TABLE_SEPARATOR.match(line) or MD_LINK.search(line):
                out_lines.append(raw)
            else:
                removed.append(line[:120])
            continue
        in_table, table_row = False, 0
        prefix = re.match(r"^\s*(?:[-*]\s+|\d+\.\s+|>\s*)?", raw).group(0)
        text = raw[len(prefix):]
        parts = []
        for part in _split_sentences(text):
            m = LEADING_LINKS.match(part)
            if m and LINK_RE.search(m.group(0)) and parts:
                parts[-1] += " " + m.group(0).strip()
                part = part[m.end():]
            if part.strip():
                parts.append(part)
        keep = []
        for part in parts:
            words = re.sub(r"[*_`>-]", " ", LINK_RE.sub(" ", part)).split()
            if len(words) >= 4 and not LINK_RE.search(part):
                removed.append(part.strip()[:120])
            else:
                keep.append(part.strip())
        kept = " ".join(keep).strip()
        if kept and len(re.sub(r"[*_`>-]", " ", LINK_RE.sub(" ", kept)).split()) >= 2:
            out_lines.append(prefix + kept)
        elif not kept and not parts:
            out_lines.append(raw)
    return "\n".join(out_lines), removed


def citation_problems(body, sources):
    problems = [f"line {n} has no source link: '{t}'" for n, t in uncited_lines(body)]
    cited = {_norm_url(u) for u in MD_LINK.findall(body or "")}
    for s in sources:
        if _norm_url(s["url"]) not in cited:
            problems.append(f"source never cited in the article: {s.get('outlet', '')} {s['url']}")
    for m in re.finditer(r"\[([^\]]+)\](?!\()", body or ""):
        problems.append(f"bracketed text without a link: '[{m.group(1)[:60]}]'")
    return problems

