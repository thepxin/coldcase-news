"""Find stories ONLY from approved sources (data/sources.json) and enforce the source rules.

How a story is found:
  1. Read the feeds of every approved outlet (official bodies and established newsrooms).
  2. Rank recent items by how HOT they are right now (see heat(): how many approved outlets cover the same story,
     how fresh it is, whether its names are trending on Google or Hacker News, and whether it is a famous name),
     across all tech fields, and try the hottest first (one article per field per day).
  3. For each candidate, collect sources about the SAME incident:
     - other approved feed items that share the incident's distinctive name or CVE ID, and
     - pages linked from those articles, but only on approved domains, or on the affected
       organisation's own website (its official statement, counted as Tier A).
  4. Every source must mention the incident's name or CVE ID, have readable text, and come
     from an approved place. Anything else is dropped.
  5. The story is used only if ALL rules pass (see "rules" in data/sources.json):
     - at least 2 different outlets, at least 1 Tier A source,
     - a real then-vs-now gap between the oldest and newest dated source,
     - a recent newest source, and
     - if the headline is about an attacker's CLAIM, the organisation's own statement is required.
If no story passes, nothing is published that day.
"""
import json
import os
import re
from datetime import datetime, timedelta, timezone
from urllib.parse import parse_qsl, urlencode, urljoin, urlparse, urlsplit, urlunsplit

import requests

try:
    import feedparser
except ImportError:  # the workflow installs it; keeps imports safe for tests
    feedparser = None
try:
    import trafilatura
except ImportError:
    trafilatura = None

HERE = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(HERE, "..", "data", "sources.json")
UA = "Mozilla/5.0 (compatible; ColdCaseTech-research/1.0; +https://coldcasetech.com/about/)"
MAX_ARTICLE_FETCHES = 300      # per desk per run (was 70: too low, later topics were never tried)
MAX_RELATED_FETCHES = 4        # per story: other approved outlets covering the same incident
MAX_LINK_FETCHES = 6           # per story: linked official / own-statement pages
FETCH_TIMEOUT = "15"

SECURITY_TOPICS = {
    "data breach": ["breach", "data leak", "leaked", "exposed data", "stolen data", "exfiltration", "exfiltrated"],
    "ransomware attack": ["ransomware", "extortion"],
    "cloud outage": ["outage", "disruption", "degraded", "experiencing issues", "unavailable", "post-incident", "postmortem", "post-mortem"],
    "zero day vulnerability": ["zero-day", "zero day", "0-day", "actively exploited", "exploited in the wild"],
    "linux vulnerability": ["linux", "kernel"],
    "crypto hack": ["crypto hack", "exchange hack", "wallet drain", "drained", "defi exploit", "bridge exploit"],
    "security incident": ["security incident", "cyberattack", "cyber attack", "hacked", "compromise", "intrusion"],
    "supply chain attack": ["supply chain attack", "supply-chain attack", "malicious package", "malicious packages", "poisoned"],
    "authentication bypass": ["authentication bypass", "auth bypass", "bypass authentication", "mfa bypass", "login bypass"],
    "firewall vulnerability": ["firewall", "vpn", "fortinet", "palo alto", "ivanti", "sonicwall", "citrix", "gateway"],
}
TECH_AREAS = {
    "ai": ["ai", "artificial intelligence", "openai", "chatgpt", "gemini", "claude", "llm", "copilot", "anthropic", "agent", "agents", "model", "models"],
    "devices": ["iphone", "pixel", "galaxy", "smartphone", "phone", "laptop", "macbook", "tablet", "ipad", "headset", "glasses", "smartwatch", "watch", "console", "playstation", "xbox", "nintendo", "switch", "wearable"],
    "chips and silicon": ["chip", "chips", "gpu", "gpus", "cpu", "silicon", "semiconductor", "processor", "rtx", "geforce", "radeon", "snapdragon", "tsmc", "wafer", "nm"],
    "software": ["software", "ios", "android", "windows", "macos", "app", "apps", "browser", "chrome", "firmware", "feature", "features"],
    "platforms": ["platform", "youtube", "spotify", "netflix", "instagram", "facebook", "whatsapp", "tiktok", "steam", "subscription", "app store", "play store"],
    "policy and privacy": ["regulation", "regulator", "law", "ban", "antitrust", "fcc", "commission", "court", "ruling", "privacy", "gdpr", "dma", "fine", "fined"],
    "crypto": ["bitcoin", "ethereum", "crypto", "etf", "etfs", "stablecoin", "stablecoins", "token", "blockchain", "solana"],
    "evs": ["ev", "evs", "electric vehicle", "electric vehicles", "tesla", "rivian", "battery", "batteries", "charging", "robotaxi", "self-driving", "autonomous"],
    "space": ["space", "nasa", "spacex", "starship", "rocket", "satellite", "satellites", "starlink", "moon", "lunar", "mars", "orbit", "esa", "isro"],
    "quantum": ["quantum", "qubit", "qubits", "quantum computer", "quantum computing"],
    "robotics": ["robot", "robots", "robotics", "humanoid", "drone", "drones", "automation"],
    "energy": ["solar", "fusion", "nuclear", "reactor", "grid", "wind power", "hydrogen", "energy storage", "power plant"],
    "telecom": ["5g", "6g", "broadband", "fiber", "wi-fi", "wifi", "telecom", "spectrum", "jio", "airtel", "verizon", "t-mobile"],
    "gaming": ["game", "games", "gaming", "console", "playstation", "xbox", "nintendo", "steam", "gpu"],
    "cloud and infrastructure": ["cloud", "data center", "datacenter", "aws", "azure", "google cloud", "server", "servers", "supercomputer"],
}
# A tech story must be about a promise/claim or its outcome, not just any news.
OUTCOME_WORDS = ["promised", "promise", "promises", "pledged", "pledge", "announced", "unveiled", "unveils", "launch", "launches", "launched",
                 "release", "released", "releases", "ships", "shipping", "shipped", "available", "rollout", "rolls out", "rolled out",
                 "delayed", "delay", "delays", "postponed", "pushed back", "cancel", "canceled", "cancelled", "scrapped", "roadmap",
                 "benchmark", "benchmarks", "performance", "tested", "review", "specs", "price", "pricing", "price cut", "target",
                 "deadline", "goal", "finally", "arrives", "missed", "falls short", "exceeds", "claims", "claimed", "update", "updates",
                 "approved", "approval", "rejected", "fined", "ruling", "deployed", "milestone",
                 "breakthrough", "record", "world's first", "first-ever", "achieves", "achieved", "introduces", "debuts",
                 "reveals", "demonstrates", "beats", "surpasses", "opens", "expands", "partners", "acquires", "raises"]

# Words that never identify a specific incident (so two unrelated stories are never merged).
GENERIC = set("""
about above across actively affected affecting after again against agency alert alerts allegedly also amid among announce announces
another attack attacked attacker attackers attacks authentication authorities available back become before being between billion
breach breached breaches bypass campaign cause caused claim claimed claims cloud company companies compromise compromised confirm
confirmed confirms critical customer customers cyber cyberattack cyberattacks damage data days devices disclose discloses disclosed
disruption down during email emails employees exploit exploited exploits expose exposed exposes failure files fixes flaw flaws following
from gang global government group groups hack hacked hacker hackers hacking hits impact impacted impacts incident incidents information
into investigation issue issues just last latest leak leaked leaks lessons linked links malicious malware many massive million millions
more most months multiple network networks new news newly next notifies notify notification officials outage outages over patch patched
patches people personal phishing platform police possible potential privacy probe questions ransom ransomware records related report
reported reports researchers response result reveals risk says security sensitive server servers service services sites software some
state stolen still such systems takes than that their them then there these they this those threat threats through time tool tools update
updates urges used user users using vulnerabilities vulnerability warn warning warns week what when where which while with without
worldwide year years zero-day after-hours review reviews tested hands-on finally first launch launches launched release
released announce announced announces unveils unveiled available price prices pricing cheaper faster better best biggest bigger
short falls falling rise rises rising drops drop gets getting coming comes here why how what's it's you your our now today week's
apps app phone phones feature features model models chip chips plan plans deal deals report reports sales market markets chinese russian iranian korean north american british indian european federal hacking-group
""".split())
SECOND_LEVEL_SUFFIXES = {"co.uk", "co.jp", "com.au", "co.in", "com.br", "co.kr", "com.cn", "co.nz", "com.sg", "com.hk", "co.za", "com.tw", "gov.uk", "org.uk", "ac.uk"}
CLAIM_PATTERN = re.compile(r"\b(claims?|claimed|allegedly|alleged|leak site|threatens to leak|says it (hacked|breached))\b", re.I)
CVE_PATTERN = re.compile(r"\bCVE-\d{4}-\d{4,7}\b", re.I)
# Shopping, deal and opinion pieces: no promise to track, and their pages link to many unrelated stories.
DEAL_TITLE = re.compile(r"(\bsave (up to )?\$|\bdeals?\b|\d+% off|\$[\d,.]+ off\b|lowest(-ever)? price|all-time low|discount|"
                        r"coupon|best .* to buy|gift guide|\bPSA\b|back in stock|is a steal|\bon sale\b|price drop|"
                        r"black friday|cyber monday|still a good buy|worth (it|buying)|\bmy favou?rite\b|\bdaily:)", re.I)
JUNK_PATH = re.compile(r"^/?$|/(docs?|guides?|help|support|pricing|plans|careers|jobs|legal|privacy|terms|cookies?|login|signin|signup|register|download|contact|about/?$|products?/?$|store|shop|cart|account)(/|$)", re.I)
INCIDENT_WORDS = re.compile(r"(security|incident|breach|outage|advisory|bulletin|status|statement|update|notice|post-?mortem|postmortem|disclosure|announce|press|news|blog|investor|filing|release|launch|recall|vulnerab|cve)", re.I)
EXTORTION_PAGE = re.compile(r"(\.onion\b|will be (published|leaked|released)|pay (the )?ransom|before the deadline|data leak site|tox id|our (blog|site) will publish)", re.I)
SKIP_LINK = re.compile(r"(/tag/|/tags/|/author/|/category/|/topics?/|/search|/login|/subscribe|/newsletter|/feed|\.(jpg|jpeg|png|gif|svg|pdf|zip|mp4)$|#)", re.I)


# ---------------------------------------------------------------- helpers

def load_config(path=CONFIG_PATH):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def host_of(url):
    h = (urlparse(url).hostname or "").lower()
    return h[4:] if h.startswith("www.") else h


def outlet_for(url, cfg):
    h = host_of(url)
    for o in cfg["outlets"]:
        for d in o["domains"]:
            if h == d or h.endswith("." + d):
                return o
    return None


def org_label(url):
    """'capcom' for capcom.co.jp, 'railway' for blog.railway.com."""
    parts = host_of(url).split(".")
    if len(parts) < 2:
        return ""
    if ".".join(parts[-2:]) in SECOND_LEVEL_SUFFIXES and len(parts) >= 3:
        return parts[-3]
    return parts[-2]


def tokens(text):
    return [t.lower() for t in re.findall(r"[A-Za-z][A-Za-z0-9\-]{2,}", text or "")]


def iso(dt):
    return dt.strftime("%Y-%m-%d") if dt else ""


def parse_date(value):
    if not value:
        return None
    for fmt in ("%Y-%m-%d", "%Y-%m-%dT%H:%M:%S%z", "%Y-%m-%dT%H:%M:%S"):
        try:
            d = datetime.strptime(str(value)[:25], fmt)
            return d if d.tzinfo else d.replace(tzinfo=timezone.utc)
        except ValueError:
            continue
    try:
        return datetime.strptime(str(value)[:10], "%Y-%m-%d").replace(tzinfo=timezone.utc)
    except ValueError:
        return None


# ---------------------------------------------------------------- network (replaceable in tests)

def http_get(url):
    r = requests.get(url, headers={"User-Agent": UA, "Accept": "*/*"}, timeout=20)
    r.raise_for_status()
    return r.content


_TRAF_CONFIG = None


READER_HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; ColdCaseTechFactCheck/1.0; +https://coldcasetech.com/about/)",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,text/plain;q=0.8,*/*;q=0.7",
    "Accept-Language": "en-US,en;q=0.9",
    "Accept-Encoding": "gzip, deflate",
}
BLOCK_PAGE = re.compile(r"access denied|request blocked|attention required|just a moment\.\.\.|enable javascript and cookies|"
                        r"are you a robot|captcha", re.I)
SEC_UA = "ColdCaseTech research editor@coldcasetech.com"   # the SEC blocks automated readers that don't name themselves


def fetch_html(url):
    global _TRAF_CONFIG
    if host_of(url).endswith("sec.gov"):   # SEC filings: its fair-access rules require a named User-Agent
        try:
            r = requests.get(url, headers={"User-Agent": SEC_UA, "Accept-Encoding": "gzip, deflate"},
                             timeout=int(FETCH_TIMEOUT))
            r.raise_for_status()
            return r.text
        except Exception:
            return None
    if trafilatura is None:
        return None
    if _TRAF_CONFIG is None:
        try:
            from trafilatura.settings import use_config
            _TRAF_CONFIG = use_config()
            _TRAF_CONFIG.set("DEFAULT", "DOWNLOAD_TIMEOUT", FETCH_TIMEOUT)
        except Exception:
            _TRAF_CONFIG = False
    try:
        html = trafilatura.fetch_url(url, config=_TRAF_CONFIG) if _TRAF_CONFIG else trafilatura.fetch_url(url)
    except Exception:
        html = None
    if html and len(html) > 5000 and not BLOCK_PAGE.search(html[:20000]):
        return html
    # Many sites refuse requests that lack ordinary browser headers. Ask again the way a browser does, while naming
    # ourselves honestly, and keep whichever answer has more to read.
    try:
        r = requests.get(url, headers=READER_HEADERS, timeout=int(FETCH_TIMEOUT) + 10, allow_redirects=True)
        if r.ok and r.text and len(r.text) > len(html or "") and not BLOCK_PAGE.search(r.text[:20000]):
            return r.text
    except Exception:
        pass
    return html


SEC_BLOCK_PAGE = re.compile(r"undeclared automated tool|request rate threshold|access denied", re.I)


def plain_text(html):
    """All visible text of a page, scripts and styles removed (for bare filing pages)."""
    try:
        from lxml import html as lxml_html
        doc = lxml_html.fromstring(html)
        for bad in doc.xpath("//script|//style|//noscript"):
            bad.drop_tree()
        return re.sub(r"\s+", " ", doc.text_content()).strip()
    except Exception:
        return ""


# ---------------------------------------------------------------- a page's own date, byline and full text (29 Dec 2026)
# trafilatura guesses a publication date from anything on the page, image addresses included: an ESA article of
# 9 December 2026 was read as "2024-04-01", and the checker then "corrected" the editor's right date to the wrong one.
# It also leaves out the byline. page_facts reads both the way a visitor does.
_MONTHS = {m: i for i, m in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split(), 1)}
_MON = r"(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*"
_D_MDY = re.compile(r"\b" + _MON + r"\.?\s+(\d{1,2})(?:st|nd|rd|th)?,?\s+(20\d\d)\b", re.I)
_D_DMY = re.compile(r"\b(\d{1,2})(?:st|nd|rd|th)?\s+" + _MON + r"\.?,?\s+(20\d\d)\b", re.I)
_D_ISO = re.compile(r"\b(20\d\d)-(\d\d)-(\d\d)")
_D_URL = re.compile(r"/(20\d\d)[/-](\d{1,2})[/-](\d{1,2})(?=[/-]|$)")
_META_DATE = re.compile(r"^(article:published_time|og:article:published_time|date|dc\.?date(\.issued)?|dcterms\.(date|issued)|"
                        r"publish-?_?date|pubdate|publication_?-?date|citation_publication_date|parsely-pub-date|"
                        r"sailthru\.date|datepublished|release_?date)$", re.I)
_DATE_LABEL = re.compile(r"\b(published|publication date|posted|issued|release date)\b", re.I)
_UPDATE_LABEL = re.compile(r"\b(updated|modified|revised|reviewed)\b", re.I)
_BLOCKS = {"p", "div", "li", "h1", "h2", "h3", "h4", "h5", "h6", "tr", "br", "section", "article", "header", "td", "th",
           "dt", "dd", "ul", "ol", "table", "blockquote", "figcaption", "main", "aside", "time", "address"}
PAGE_TOP_CHARS = 700        # the lines around the title: byline, job title, company, date
PAGE_TEXT_CHARS = 60000     # the visible page, for the free rule checks only (never sent to the AI)


def _dates_in(text):
    out = []
    for rx, order in ((_D_ISO, "ymd"), (_D_MDY, "mdy"), (_D_DMY, "dmy")):
        for m in rx.finditer(text or ""):
            a, b, c = m.groups()
            y, mo, d = ((a, b, c) if order == "ymd" else (c, _MONTHS[a[:3].lower()], b) if order == "mdy"
                        else (c, _MONTHS[b[:3].lower()], a))
            try:
                out.append((m.start(), datetime(int(y), int(mo), int(d), tzinfo=timezone.utc)))
            except ValueError:
                pass
    return [d for _, d in sorted(out, key=lambda x: x[0])]


def visible_lines(html):
    """The page's visible text as lines, in reading order, without scripts, menus and footers."""
    try:
        from lxml import html as lxml_html
        doc = lxml_html.fromstring(html)
    except Exception:
        return []
    for bad in doc.xpath("//script|//style|//noscript|//template|//svg|//nav|//footer|//form|//iframe|//head"):
        try:
            bad.drop_tree()
        except Exception:
            pass
    out, buf = [], []

    def flush():
        line = re.sub(r"\s+", " ", "".join(buf)).strip()
        buf.clear()
        if line:
            out.append(line)

    def walk(el):
        tag = el.tag if isinstance(el.tag, str) else ""
        block = tag in _BLOCKS
        if block:
            flush()
        if tag == "h1":
            buf.append("\x02")
        if tag:
            if el.text:
                buf.append(el.text)
            if tag == "time":   # "2 hours ago" on screen: the exact day is in the tag
                stamp = _D_ISO.search(el.get("datetime") or "")
                if stamp and not _dates_in(el.text_content()):
                    buf.append(f" {stamp.group(0)} ")
        for child in el:
            walk(child)
            if child.tail:
                buf.append(child.tail)
        if block:
            flush()

    try:
        walk(doc)
        flush()
    except RecursionError:
        return []
    return out


def page_facts(html, url, now=None):
    """{"date": "YYYY-MM-DD" or "", "dates": every date the page itself gives as its publication day, "page_top": the
    lines around the title, "page_text": all visible text}. The date a visitor sees next to the title comes first,
    then the page's own labels for machines, then a date in the address. Never a guess."""
    now = now or datetime.now(timezone.utc)
    fine = lambda d: d and datetime(1995, 1, 1, tzinfo=timezone.utc) <= d <= now + timedelta(days=1)
    lines = visible_lines(html or "")
    at = next((i for i, l in enumerate(lines) if "\x02" in l), None)
    lines = [l.replace("\x02", "").strip() for l in lines]
    seen, coded = [], []
    if at is not None:
        near = lines[max(0, at - 4):at] + lines[at + 1:at + 12]
        size = 0
        for i, l in enumerate(near):
            size += len(l)
            if size > 1500:
                break
            before = near[i - 1] if i else ""
            days = [d for d in _dates_in(l) if fine(d)]
            # a line that is only a date (with a byline or a label), not a sentence that mentions one
            if days and len(l) <= 90 and not re.search(r"[a-z]{3,}[.!?](\s|$)", l):
                updated = _UPDATE_LABEL.search(l) or (len(before) < 25 and _UPDATE_LABEL.search(before))
                if not (updated and not _DATE_LABEL.search(l)):
                    seen.append(days[0])
    if not seen:
        for l in lines:
            m = _DATE_LABEL.search(l)
            days = [d for d in _dates_in(l) if fine(d)]
            if m and days and len(l) <= 90 and not _UPDATE_LABEL.search(l):
                seen.append(days[0])
                break
    for m in re.finditer(r"<meta\b[^>]*>", html or "", re.I):
        tag = m.group(0)
        name = re.search(r"(?:name|property|itemprop)\s*=\s*[\"']?([^\"'\s>]+)", tag, re.I)
        value = re.search(r"content\s*=\s*[\"']([^\"']+)", tag, re.I)
        if name and value and _META_DATE.match(name.group(1)):
            coded += [d for d in _dates_in(value.group(1)) if fine(d)][:1]
    for m in re.finditer(r'"datePublished"\s*:\s*"([^"]+)"', html or ""):
        coded += [d for d in _dates_in(m.group(1)) if fine(d)][:1]
        break
    m = _D_URL.search(url or "")
    if m:
        try:
            coded.append(datetime(int(m[1]), int(m[2]), int(m[3]), tzinfo=timezone.utc))
        except ValueError:
            pass
    every = []
    for d in seen[:1] + coded:   # only the date by the title; later ones belong to related stories
        if fine(d) and iso(d) not in every:
            every.append(iso(d))
    top = "" if at is None else " | ".join(l for l in lines[max(0, at - 3):at + 12] if l)[:PAGE_TOP_CHARS]
    return {"date": every[0] if every else "", "dates": every, "page_top": top,
            "page_text": "\n".join(l for l in lines if l)[:PAGE_TEXT_CHARS]}


def extract(html, url):
    """Readable text + publication date + title, using trafilatura's JSON output. SEC filing pages (EDGAR) are bare
    documents that trafilatura often reads as almost empty; for those (and other government pages, and plain-text
    documents such as an FCC order in .txt), all of the page's visible text is used."""
    if not html:
        return None
    data = None
    if trafilatura is not None:
        try:
            raw = trafilatura.extract(html, url=url, output_format="json", with_metadata=True,
                                      include_comments=False, include_tables=True)
            data = json.loads(raw) if raw else None
        except Exception:
            data = None
    host = host_of(url)
    head = html[:3000].lower()
    if (url.lower().split("?")[0].endswith(".txt") or not re.search(r"<(html|body|p|div|article)\b", head)) \
            and len((data or {}).get("text") or "") < 300:
        # a plain-text document (for example an FCC order as .txt): its text is the page
        text = re.sub(r"[ \t]+", " ", html).strip()
        if len(text) >= 300:
            first = next((l.strip() for l in text.splitlines() if l.strip()), "")
            return {**(data or {}), "text": text, "title": (data or {}).get("title") or first[:200]}
    gov = host == "sec.gov" or host.endswith(".sec.gov") or host.endswith(".gov") or host.endswith(".gov.uk")
    if gov and len((data or {}).get("text") or "") < 300:
        text = plain_text(html)
        if len(text) >= 300 and not SEC_BLOCK_PAGE.search(text):
            data = dict(data or {})
            data["text"] = text
            if not data.get("title"):
                m = re.search(r"<title[^>]*>(.*?)</title>", html, re.I | re.S)
                data["title"] = re.sub(r"\s+", " ", m.group(1)).strip() if m else ""
    return data


# shop/affiliate and tracking tags that outlets add to links (e.g. amazon.com/...?tag=engadget-20)
TRACKING_PARAM = re.compile(r"^(utm_.*|tag|ref|ref_|ref_src|affiliate.*|aff_.*|ascsubtag|linkcode|linkid|camp|creative"
                            r"|creativeasin|fbclid|gclid|dclid|mc_cid|mc_eid|cmpid|campaign_id|smid|sr_share|guccounter)$", re.I)


def strip_tracking(u):
    """Remove affiliate and tracking tags so official links are clean and match each other."""
    parts = urlsplit(u)
    if not parts.query:
        return u
    keep = [(k, v) for k, v in parse_qsl(parts.query, keep_blank_values=True) if not TRACKING_PARAM.match(k)]
    return urlunsplit(parts._replace(query=urlencode(keep)))


def links_in(html, base_url):
    out = []
    for href in re.findall(r'href=["\']([^"\'#]+)["\']', html or "", re.I):
        u = strip_tracking(urljoin(base_url, href.strip().replace("&amp;", "&")))
        if u.startswith("http") and not SKIP_LINK.search(u) and u not in out:
            out.append(u)
    return out


# ---------------------------------------------------------------- discovery

def read_feeds(cfg, log=print, desk=None):
    items = []
    if feedparser is None:
        log("feedparser is not installed; cannot read feeds.")
        return items
    for o in cfg["outlets"]:
        if desk and desk not in o.get("desks", ["security"]):
            continue
        for feed_url in o.get("feeds", []):
            try:
                parsed = feedparser.parse(http_get(feed_url))
            except Exception as e:
                log(f"Feed failed ({o['name']}): {feed_url}: {str(e)[:120]}")
                continue
            n = 0
            for e in parsed.entries:
                link = e.get("link") or ""
                title = (e.get("title") or "").strip()
                t = e.get("published_parsed") or e.get("updated_parsed")
                if not link or not title or not t:
                    continue
                items.append({"outlet": o, "title": title, "url": link,
                              "summary": re.sub(r"<[^>]+>", " ", e.get("summary") or "")[:800],
                              "date": datetime(*t[:6], tzinfo=timezone.utc)})
                n += 1
            log(f"Feed OK ({o['name']}): {n} items")
    return items


def _has_any(text, words):
    return any(re.search(r"(?<![a-z0-9])" + re.escape(w) + r"(?![a-z0-9])", text) for w in words)


def matches_topic(item, topic, desk="security"):
    text = (item["title"] + " " + item["summary"]).lower()
    if desk == "tech":
        return _has_any(text, TECH_AREAS.get(topic, [topic])) and _has_any(text, OUTCOME_WORDS)
    return _has_any(text, SECURITY_TOPICS.get(topic, [topic]))


KEY_MAX_DF = 3
# Names in a big story appear in many feed items (8 outlets covering one launch). Story keys may appear in up to this
# many items, so the hottest stories keep their names; truly common words are in GENERIC or appear far more often.
HOT_KEY_MAX_DF = 12


def subject_keys(title, df, max_df=KEY_MAX_DF):
    keys = {t for t in tokens(title) if len(t) >= 4 and t not in GENERIC and not t.isdigit() and df.get(t, 0) <= max_df}
    return keys | {c.upper() for c in CVE_PATTERN.findall(title)}


def key_hits(text, keys):
    """How many of the story's keywords a page mentions. A matching CVE ID counts as 2 (it is unique)."""
    low = (text or "").lower()
    n = 0
    for k in keys:
        if k.startswith("CVE-"):
            n += 2 if k.lower() in low else 0
        elif re.search(r"\b" + re.escape(k) + r"\b", low):
            n += 1
    return n


def mentions_story(text, keys):
    """Strict check for OTHER pages (related coverage, linked pages): at least 2 of the story's keywords, so that
    e.g. 'Gemini' the AI model and 'Gemini' the crypto exchange are never treated as the same story."""
    return key_hits(text, keys) >= (1 if len(keys) <= 1 else 2)


def mentions(text, keys):
    low = (text or "").lower()
    for k in keys:
        if k.startswith("CVE-"):
            if k.lower() in low:
                return True
        elif re.search(r"\b" + re.escape(k) + r"\b", low):
            return True
    return False


def evaluate(sources, rules, needs_own_statement=False, now=None):
    """Return (ok, reasons). Pure function: the rule check, kept separate so it can be tested."""
    now = now or datetime.now(timezone.utc)
    reasons = []
    outlets = {s["outlet"] for s in sources}
    tier_a = [s for s in sources if s["tier"] == "A"]
    dated = sorted(d for d in (parse_date(s["date"]) for s in sources) if d)
    if rules.get("relaxed"):
        # tech: one official source, OR two different outlets, is enough; a time gap is only needed for a verdict
        if not (tier_a or len(outlets) >= 2):
            reasons.append("needs one official source or two different outlets")
        if not dated:
            reasons.append("no dated source")
        elif (now - dated[-1]).days > rules["max_age_days_newest"]:
            reasons.append("newest source is too old")
        return (not reasons), reasons
    if len(outlets) < rules["min_outlets"]:
        reasons.append(f"only {len(outlets)} outlet(s), need {rules['min_outlets']}")
    if len(tier_a) < rules["min_tier_a"]:
        reasons.append("no Tier A (official or the organisation's own) source")
    if needs_own_statement and not any(s["kind"] == "own statement" for s in sources):
        reasons.append("headline is about an attacker's claim and the organisation has not confirmed it")
    if len(dated) < 2:
        reasons.append("fewer than 2 dated sources, so then-vs-now cannot be shown")
    else:
        spread = (dated[-1] - dated[0]).days
        if spread < rules["min_spread_days"]:
            reasons.append(f"sources span only {spread} day(s), need {rules['min_spread_days']}")
        if (now - dated[-1]).days > rules["max_age_days_newest"]:
            reasons.append("newest source is too old")
    return (not reasons), reasons


class Finder:
    """Reads one desk's approved feeds once, then gathers verified sources for stories or case updates."""

    def __init__(self, cfg=None, desk="security", log=print, now=None):
        self.cfg = cfg or load_config()
        self.desk, self.log = desk, log
        self.rules = self.cfg["rules"][desk]
        self.now = now or datetime.now(timezone.utc)
        self.items = [i for i in read_feeds(self.cfg, log, desk) if (self.now - i["date"]).days <= self.rules["max_age_days_newest"]]
        self.df = {}
        for i in self.items:
            for t in set(tokens(i["title"] + " " + i["summary"])):
                self.df[t] = self.df.get(t, 0) + 1
        self.fetches, self.cache, self.why = 0, {}, {}

    def get_source(self, url, tier_override=None, kind=None, outlet_name=None, feed_date=None, keys=frozenset(),
                   strict=False):
        cfg, rules = self.cfg, self.rules
        if url in self.cache:  # each page is downloaded once per run; the checks below run for every story
            html, data = self.cache[url]
        elif self.fetches >= MAX_ARTICLE_FETCHES:
            self.why[url] = f"page limit for this run reached ({MAX_ARTICLE_FETCHES})"
            return None
        else:
            self.fetches += 1
            try:
                html = fetch_html(url)
            except Exception:
                html = None
            data = extract(html, url) if html else None
            self.cache[url] = (html, data)
        text = (data or {}).get("text") or ""
        result = None
        if not html:
            self.why[url] = "the site did not return the page (blocked, timed out or not found)"
        elif len(text) < 400:
            self.why[url] = "too little readable text on the page"
        elif not (mentions_story if strict else mentions)(text, keys):
            self.why[url] = "the page does not mention this story"
        if kind == "own statement" and text:
            if EXTORTION_PAGE.search(text) or ".onion" in url:
                text = ""  # never treat an attacker's page as the organisation's statement
            else:
                title = (data or {}).get("title") or ""
                plain_keys = {k for k in keys if not k.startswith("CVE-") and k != org_label(url)}
                hits = sum(1 for k in plain_keys if mentions(text, {k}))
                if not (INCIDENT_WORDS.search(title + " " + urlparse(url).path) or hits >= 2):
                    text = ""
                    self.why[url] = "organisation page is not about this story"
        if len(text) >= 400 and (mentions_story if strict else mentions)(text, keys):
            o = outlet_for(url, cfg)
            result = {
                "outlet": outlet_name or (o["name"] if o else host_of(url)),
                "tier": tier_override or (o["tier"] if o else "B"),
                "kind": kind or ("official" if o and o["tier"] == "A" else "newsroom"),
                "title": (data or {}).get("title") or url,
                "url": url,
                "date": iso(feed_date) or iso(parse_date((data or {}).get("date"))),
                "excerpt": text[: rules["excerpt_chars"]],
                "_html": html,
            }
        return result

    def related_items(self, seed, keys):
        return [i for i in self.items if i is not seed and (keys & (set(tokens(i["title"])) | {c.upper() for c in CVE_PATTERN.findall(i["title"])}))]

    def gather(self, seed, keys, related, org_names, skip_urls=frozenset()):
        """Seed article + related approved coverage + linked approved/official pages."""
        cfg, rules = self.cfg, self.rules
        first = self.get_source(seed["url"], feed_date=seed["date"], keys=keys)
        if not first:
            return None, self.why.get(seed["url"], "unknown reason")
        sources = [first]
        for r in sorted(related, key=lambda r: r["outlet"]["id"] == seed["outlet"]["id"])[:MAX_RELATED_FETCHES]:
            if r["url"] in skip_urls:
                continue
            src = self.get_source(r["url"], feed_date=r["date"], keys=keys, strict=True)
            if src and all(src["url"] != x["url"] for x in sources):
                sources.append(src)
        candidates = []
        for src in list(sources):
            for u in links_in(src.get("_html"), src["url"]):
                if (any(u == x["url"] for x in sources) or u in candidates or u in skip_urls
                        or JUNK_PATH.search(urlparse(u).path or "/")):
                    continue
                o = outlet_for(u, cfg)
                own = (not o) and not host_of(u).endswith(".onion") and org_label(u) in org_names
                if o or own:
                    candidates.append(u)
        candidates.sort(key=lambda u: (0 if not outlet_for(u, cfg) else 1 if outlet_for(u, cfg)["tier"] == "A" else 2))
        for u in candidates[:MAX_LINK_FETCHES]:
            if len(sources) >= rules["max_sources"]:
                break
            o = outlet_for(u, cfg)
            if o:
                src = self.get_source(u, keys=keys, strict=True)
            elif rules.get("own_statement_counts_as_tier_a", True):
                src = self.get_source(u, tier_override="A", kind="own statement",
                                      outlet_name=f"{org_label(u).capitalize()} (official statement)", keys=keys)
            else:
                src = None
            if src and all(src["url"] != x["url"] for x in sources):
                sources.append(src)
        return sources, ""


def clean(sources, limit):
    """Tier A first, then oldest to newest; strip internal fields."""
    sources = sorted(sources, key=lambda s: (s["tier"] != "A", s["date"] or "9999"))
    return [{k: v for k, v in s.items() if not k.startswith("_")} for s in sources[:limit]]


# ColdCaseTech is tech-only: security bulletins and incidents (CVE IDs, patches, exploits, breaches) are skipped
SECURITY_TITLE = re.compile(r"\bCVE-\d{4}-\d+|security (bulletin|advisory|update)|vulnerabilit|exploit|ransomware|"
                            r"malware|zero-day|\bpatch(es|ed)?\b|\bbreach|hacker|hacked|cyberattack", re.I)


def can_give_verdict(sources, rules):
    """A verdict (then vs now) needs at least 2 dated sources that are min_spread_days apart."""
    dated = sorted(d for d in (parse_date(s["date"]) for s in sources) if d)
    return len(dated) >= 2 and (dated[-1] - dated[0]).days >= rules["min_spread_days"]


NOT_A_FIELD = re.compile(r"quantum[- ]dots?|qd-oled", re.I)   # display technology, not quantum computing


def best_topic(item, topics, desk="tech"):
    """The field a story belongs to: the one with the most matching words, where a word in the HEADLINE counts 3 times
    (the summary often mentions side topics). Ties go to the earlier field."""
    title = NOT_A_FIELD.sub(" ", item["title"]).lower()
    summary = NOT_A_FIELD.sub(" ", item["summary"]).lower()
    best, hits = None, 0
    for t in topics:
        words = TECH_AREAS.get(t, [t]) if desk == "tech" else SECURITY_TOPICS.get(t, [t])
        n = sum(3 if _has_any(title, [w]) else (1 if _has_any(summary, [w]) else 0) for w in words)
        if n > hits:
            best, hits = t, n
    return best


def heat(seed, keys, f, hot=None):
    """How hot a story is right now. Returns (score, details).
    coverage: different approved outlets covering the SAME story in the last 4 days (3 points each, up to 6 outlets)
    fresh:    newest coverage within 24 h = 4, 48 h = 2, 72 h = 1
    trend:    its names are in Google Trends or on the Hacker News front page (up to 6)
    famous:   a company or product people search for constantly (2)"""
    need = 1 if len(keys) <= 1 else 2
    cluster = [i for i in f.items if i is not seed and abs((i["date"] - seed["date"]).days) <= 4
               and key_hits(i["title"] + " " + i["summary"], keys) >= need]
    outlets = {seed["outlet"]["id"]} | {i["outlet"]["id"] for i in cluster}
    newest = max([seed["date"]] + [i["date"] for i in cluster])
    age_h = (f.now - newest).total_seconds() / 3600
    fresh = 4 if age_h <= 24 else 2 if age_h <= 48 else 1 if age_h <= 72 else 0
    words = {t for t in tokens(seed["title"]) if t not in GENERIC}
    trend = hot.score(words) if hot else 0
    famous = 2 if (hot and hot.famous(words)) else 0
    score = 3 * min(len(outlets), 6) + fresh + trend + famous
    return score, {"outlets": len(outlets), "fresh": fresh, "trend": trend, "famous": famous, "cluster": cluster}


MAX_TRIES = 24   # stories fully checked per run, hottest first

# Night "cold case" slot: stories where a promise meets its result (reviews and tests of claimed performance, delays,
# finally shipping, cancellations, fixes, recalls, limited editions). Each phrase found adds points (see cold_points).
RESULT_WORDS = ["review", "reviewed", "tested", "benchmark", "benchmarks", "measured", "hands-on", "teardown",
                "delayed", "delay", "delays", "postponed", "pushed back", "finally", "now shipping", "ships", "shipped",
                "cancelled", "canceled", "scrapped", "missed", "falls short", "recall", "recalled", "firmware",
                "bios", "driver update", "patch notes", "fixes", "fixed", "throttling", "overheating", "battery life",
                "limited edition", "special edition", "anniversary edition", "collector's edition", "years after",
                "promised", "still waiting", "doubles down", "price cut", "price drop", "refund", "backtracks", "reverses"]


def cold_points(item):
    text = (item["title"] + " " + item["summary"]).lower()
    title = item["title"].lower()
    n = sum(1 for w in RESULT_WORDS if _has_any(text, [w]))
    in_title = any(_has_any(title, [w]) for w in RESULT_WORDS)
    return 0 if not n else min(12, 4 + 2 * n + (4 if in_title else 0))


def discover(topics, used_urls, cfg=None, log=print, now=None, desk="tech", finder=None, known=(), skip_fields=(), hot=None,
             focus="hot"):
    """Yield (topic, sources, mode) for candidate stories that pass the source rules, HOTTEST FIRST across all fields.
    known: keyword sets of existing cases (see case_keys); a story about one of them is left to the update desk.
    skip_fields: fields that already have an article today (read live, so it can grow while this runs).
    hot: trends.Hot (what people search for right now); None = rank by coverage and freshness only.
    focus: "hot" = hottest first; "cold" = the night slot: promise-vs-result stories first (cold_points), and stories
           whose sources span enough time for a verdict are used before plain reports.
    mode "case":   the sources span enough time for a then-vs-now verdict (the writer may still choose a report or
                   an open case if that fits the sources better).
    mode "report": fresh news without a time gap: only a report (no verdict) or an open case (dated promise)."""
    f = finder or Finder(cfg, desk, log, now)
    if not f.items:
        log("No feed items available; nothing to write today.")
        return
    rules, now = f.rules, f.now
    scored = []
    for s in f.items:
        if s["url"] in used_urls or DEAL_TITLE.search(s["title"]) or SECURITY_TITLE.search(s["title"]):
            continue
        topic = best_topic(s, topics, desk)
        if not topic or (desk == "tech" and not _has_any((s["title"] + " " + s["summary"]).lower(), OUTCOME_WORDS)):
            continue
        keys = subject_keys(s["title"], f.df, HOT_KEY_MAX_DF)
        if not keys:
            continue
        score, d = heat(s, keys, f, hot)
        if focus == "cold":
            d["cold"] = cold_points(s)
            score = d["cold"] * 2 + 2 * min(d["outlets"], 6) + d["famous"]
        scored.append((score, s["date"], topics.index(topic), s, keys, topic, d))
    scored.sort(key=lambda x: (-x[0], -x[1].timestamp(), x[2]))
    log(f"[{desk}] {len(scored)} candidate stories from approved feeds. "
        + ("COLD CASE slot: promise-vs-result stories first:" if focus == "cold" else "Hottest first:"))
    shown, seen = 0, set()
    for score, _, _, s, _, topic, d in scored:
        if shown >= 10:
            break
        if s["url"] in seen:
            continue  # another outlet's version of a story already listed
        seen.update([s["url"]] + [i["url"] for i in d["cluster"]])
        shown += 1
        log(f"  {score:>2} pts  [{topic}] {s['title'][:80]}  (outlets {d['outlets']}, fresh +{d['fresh']}, "
            f"trending +{d['trend']}, famous +{d['famous']}" + (f", result words +{d['cold']}" if focus == "cold" else "") + ")")
    tried, tries, attempted, later = set(), 0, [], []
    for score, _, _, seed, keys, topic, d in scored:
        if tries >= MAX_TRIES:
            log(f"  stopped after checking the {MAX_TRIES} hottest stories")
            break
        if topic in skip_fields or seed["url"] in tried:
            continue
        label = seed["title"][:90]
        if any(same_case(case_keys(seed["title"]), k) for k in known):
            log(f"  skip '{label}': already an existing case or today's article (the update desk follows it)")
            tried.add(seed["url"])
            continue
        ck = case_keys(seed["title"])
        if sum(1 for a in attempted if same_case(ck, a)) >= 2:
            continue  # this story already failed twice from other outlets' versions
        attempted.append(ck)
        tries += 1
        # the same story from other approved outlets first, then anything sharing a name (gather checks each page)
        related = d["cluster"] + [r for r in f.related_items(seed, keys) if r not in d["cluster"]]
        org_names = {t for t in tokens(seed["title"]) if len(t) >= 3 and t not in GENERIC}
        sources, reason = f.gather(seed, keys, related, org_names)
        if not sources:
            log(f"  skip '{label}': could not use the article: {reason}")
            continue
        ok, reasons = evaluate(sources, rules, False, now)
        outlets = sorted({f"{s['outlet']} ({s['tier']})" for s in sources})
        if not ok:
            log(f"  skip '{label}': " + "; ".join(reasons) + f" [sources: {', '.join(outlets)}]")
            continue
        if can_give_verdict(sources, rules):
            mode = "case"
        else:
            newest = max(dd for dd in (parse_date(s["date"]) for s in sources) if dd)
            if (now - newest).days > rules.get("report_max_age_days", 3):
                log(f"  skip '{label}': no time gap for a verdict, and too old for a news report [sources: {', '.join(outlets)}]")
                continue
            mode = "report"
        tried.update(x["url"] for x in sources)
        tried.update(i["url"] for i in d["cluster"])
        if focus == "cold" and mode != "case":
            log(f"  KEEP FOR LATER ({mode}, {score} pts) [{topic}] '{label}': no verdict possible; tried after verdict stories")
            later.append((topic, clean(sources, rules["max_sources"]), mode, seed["title"]))
            continue
        log(f"  PASS ({mode}, {score} pts) [{topic}] '{label}' with {len(sources)} sources: {', '.join(outlets)}")
        yield topic, clean(sources, rules["max_sources"]), mode
    for topic, sources, mode, title in later:   # cold slot: no verdict story passed, so use the best open case or report
        if topic in skip_fields or any(same_case(case_keys(title), k) for k in known):
            continue
        log(f"  PASS ({mode}, cold slot fallback) [{topic}] '{title[:80]}'")
        yield topic, sources, mode


CASE_STOP = set("""
about after again ahead also amid and announced announces are back before being both brings but can cheaper could
date dates day days deliveries delivery did does double early faster fewer first for from gets had has have higher how
into its just later less lower many measured month months more most much new news next not now off one only our out over
percent plan plans promised promises really reported reports review said says schedule set sets shipped ships slower some
still than that the their them then they this three time times twice two under unit units update updated updates was week
weeks were what when which while who why will with within without year years you your
january february march april may june july august september october november december
""".split()) | {w for w in OUTCOME_WORDS if " " not in w}
MODEL_NUMBER = re.compile(r"(?<![\d.,$A-Za-z])(\d{2,5})(?![\d.,%A-Za-z]|\s*(?:percent|per cent|x\b|times|gb|tb|mph|km|hours|days))", re.I)


def case_keys(title):
    """Name-like words (and model numbers such as 5090) of a case headline, to recognise later coverage of the SAME case."""
    words = {t for t in tokens(title) if t not in GENERIC and t not in CASE_STOP}
    nums = {n for n in MODEL_NUMBER.findall(title or "") if not re.fullmatch(r"(19|20)\d\d", n)}
    return words | nums


def _words(text):
    return set(tokens(text)) | set(MODEL_NUMBER.findall(text or ""))


def same_case(keys_a, keys_b):
    shared = len(keys_a & keys_b)
    return shared >= 2 and shared >= 0.6 * min(len(keys_a), len(keys_b))


# Everyday product words: they say what KIND of thing a story is about, not WHICH one, so they never count as distinctive.
CATEGORY_WORDS = set("""
laptop laptops notebook desktop gpu gpus cpu cpus chip chips processor graphics card cards console consoles tablet tablets
smartphone smartphones phone phones headset headsets glasses watch watches earbuds headphones monitor monitors keyboard
mouse router camera cameras drone drones robot robots game games gaming software browser model models server servers
battery batteries charger display screen storage memory driver drivers fps
""".split())


def find_update(case, finder, log=print, allow_single=False):
    """New, verified developments for an existing case, from approved feeds only.
    case: dict with title, since (datetime of the last update or publication) and urls (every URL already used).
    Returns (sources, reason). Every new source is dated AFTER 'since', is about the same case, and together they
    include at least one Tier A source or two different outlets.
    allow_single=True (used only by the past-due check, which adds official pages and applies the rule itself)
    also returns coverage from a single outlet."""
    f = finder
    keys = case_keys(case["title"])
    if not keys:
        return None, "headline has no distinctive names to search for"
    need = min(2, len(keys))  # a one-name case must have that name in the headline
    # at least one matching name must be distinctive (not in many feed items), so a generic "Nvidia RTX" story
    # is not mistaken for news about this case; the writer and the checker then confirm it is the same case
    rare = {k for k in keys if f.df.get(k, 0) <= HOT_KEY_MAX_DF and k not in CATEGORY_WORDS}
    since = case["since"]
    fresh = []
    for i in f.items:
        if i["date"] <= since or i["url"] in case["urls"] or DEAL_TITLE.search(i["title"]):
            continue
        found = keys & _words(i["title"] + ("" if len(keys) == 1 else " " + i.get("summary", "")))
        hits = len(found)
        if hits >= need and (found & rare or len(keys) <= 2):
            fresh.append((hits, i))
    if not fresh:
        return None, "no new coverage in approved feeds"
    fresh = [i for _, i in sorted(fresh, key=lambda x: (x[0], x[1]["date"]), reverse=True)]
    org_names = {t for t in tokens(case["title"]) if len(t) >= 3 and t not in GENERIC}
    reason = "new coverage could not be read"
    for seed in fresh[:3]:
        sources, why = f.gather(seed, keys, [i for i in fresh if i is not seed], org_names, skip_urls=set(case["urls"]))
        if not sources:
            reason = why
            continue
        new = [s for s in sources if s["url"] not in case["urls"]
               and (parse_date(s["date"]) is not None and parse_date(s["date"]) > since)]
        if not new:
            reason = "no new source is dated after the last check"
            continue
        outlets = {s["outlet"] for s in new}
        if not allow_single and not (any(s["tier"] == "A" for s in new) or len(outlets) >= 2):
            reason = f"new coverage only from {', '.join(sorted(outlets))}: needs an official source or a second outlet"
            continue
        return clean(new, f.rules["max_sources"]), ""
    return None, reason


# ---------------------------------------------------------------- past-due check (open cases whose date has passed)
# When a promise's date has passed and ordinary coverage is not enough to say what happened, look at the company's
# own pages directly: (1) its official feed posts published since the case, read in full (the outcome is often in the
# text, not the headline), and (2) the official pages its own announcement links to (product and store pages), read
# today. Coverage from a single outlet may be added. The usual rule still applies to the result: at least one
# official source, or two different outlets. The writer and the fact-checker then decide what the pages state.
MAX_DUE_FEED_FETCHES = 5
MAX_DUE_PAGE_FETCHES = 4
MAX_DUE_SOURCES = 4
DUE_FILLER = set("""
due starts start stores store adds add end five four three two one asks ask free around returns return completes
previous fall spring summer winter public wind sets set dates date nov dec jan feb mar apr jun jul aug sep sept oct
friday monday tuesday wednesday thursday saturday sunday display inch new now late early mid still more
""".split())
DUE_JUNK_PATH = re.compile(r"/(docs?|guides?|help|support|careers|jobs|legal|privacy|terms|cookies?|login|signin|signup|"
                           r"register|contact|account|cart|bag|feed|rss|tags?|author|category|search|subscribe|newsletter|"
                           r"sitemap|compare|accessories|trade-in|financing)(/|$)|\.(jpg|jpeg|png|gif|svg|pdf|zip|mp4|css|js|xml)$", re.I)
DATED_PAGE = re.compile(r"/20\d\d/|newsroom|/blog|/news|/press|/stories", re.I)


def due_names(title):
    """The words that NAME the thing a case is about ('ipad', 'mini', 'oled'), without date and filler words."""
    keys = case_keys(title)
    names = {k for k in keys if k not in DUE_FILLER}
    return names or keys


def official_outlets(case, cfg):
    """Official (Tier A) outlets tied to a case: those among its sources, and those named in its headline."""
    found = {}
    for src in case.get("sources") or []:
        o = outlet_for(src.get("url", ""), cfg)
        if o and o["tier"] == "A":
            found[o["id"]] = o
    title_words = set(tokens(case.get("title", "")))
    for o in cfg["outlets"]:
        name_words = {t for t in tokens(o["name"]) if t not in GENERIC and t not in CATEGORY_WORDS}
        if o["tier"] == "A" and name_words & title_words:
            found[o["id"]] = o
    return list(found.values())


def focus_excerpt(text, names, limit):
    """The part of a long page that talks about the case: the opening, plus the passage around its names when they
    appear further down than the normal excerpt reaches (e.g. one game in a long weekly list)."""
    if len(text) <= limit or key_hits(text[:limit], names) >= min(3, len(names)):
        return text[:limit]
    low, spots = text.lower(), []
    for k in names:
        m = re.search(r"\b" + re.escape(k) + r"\b", low)
        if m:
            spots.append(m.start())
    if not spots:
        return text[:limit]
    head = limit // 4
    start = max(head, sorted(spots)[len(spots) // 2] - (limit - head) // 2)
    return text[:head] + " [...] " + text[start:start + limit - head]


def _page(finder, url):
    """(html, data) for a page, downloaded at most once per run and counted against the run's page limit."""
    if url not in finder.cache:
        if finder.fetches >= MAX_ARTICLE_FETCHES:
            return None, None
        finder.fetches += 1
        try:
            html = fetch_html(url)
        except Exception:
            html = None
        finder.cache[url] = (html, extract(html, url) if html else None)
    return finder.cache[url]


def find_due_evidence(case, finder, log=print):
    """For an OPEN case whose due date has passed. case: title, since, urls, sources (the case's own source list).
    Returns (sources, reason) like find_update."""
    f, cfg = finder, finder.cfg
    names = due_names(case["title"])
    if not names:
        return None, "headline has no distinctive names to search for"
    need = min(3, len(names))
    since, used, today = case["since"], set(case["urls"]), iso(f.now)
    limit = f.rules["excerpt_chars"]
    officials = official_outlets(case, cfg)
    official_ids = {o["id"] for o in officials}
    found, read_posts, read_pages = [], 0, 0

    def relevant(url):
        html, data = _page(f, url)
        text = (data or {}).get("text") or ""
        if not html or len(text) < 400:
            return None, None
        excerpt = focus_excerpt(text, names, limit)
        return (data, excerpt) if key_hits(excerpt, names) >= need else (None, None)

    # 1. the company's own feed posts since the case, read in full
    posts = [i for i in f.items if i["outlet"]["id"] in official_ids and i["date"] > since and i["url"] not in used
             and not DEAL_TITLE.search(i["title"])]
    posts.sort(key=lambda i: (key_hits(i["title"] + " " + i.get("summary", ""), names), i["date"]), reverse=True)
    for i in posts[:MAX_DUE_FEED_FETCHES]:
        read_posts += 1
        data, excerpt = relevant(i["url"])
        if data:
            found.append({"outlet": i["outlet"]["name"], "tier": "A", "kind": "official", "title": data.get("title") or i["title"],
                          "url": i["url"], "date": iso(i["date"]), "excerpt": excerpt})

    # 2. official pages linked from the case's own official sources (product and store pages), as they read today
    orgs = {org_label(d) for o in officials for d in ("https://" + x for x in o["domains"])}
    candidates = {}
    for src in [x for x in case.get("sources") or [] if x.get("tier") == "A"][:3]:
        html, _ = _page(f, src["url"])
        for u in links_in(html, src["url"]):
            path = urlparse(u).path or "/"
            if u in used or u in candidates or path == "/" or DUE_JUNK_PATH.search(path) or org_label(u) not in orgs | {org_label(src["url"])}:
                continue
            hits = key_hits(re.sub(r"[-_/.]+", " ", path), names)
            if hits:
                candidates[u] = hits
    for u in sorted(candidates, key=candidates.get, reverse=True)[:MAX_DUE_PAGE_FETCHES]:
        if any(u == x["url"] for x in found):
            continue
        read_pages += 1
        data, excerpt = relevant(u)
        if not data:
            continue
        o = outlet_for(u, cfg)
        own = f"{org_label(u).capitalize()} (official page)"
        if DATED_PAGE.search(u):   # a dated post: it only counts if it was published after the case
            d = parse_date(data.get("date"))
            if not d or d <= since:
                continue
            found.append({"outlet": o["name"] if o else own, "tier": "A", "kind": "official", "title": data.get("title") or u,
                          "url": u, "date": iso(d), "excerpt": excerpt})
        else:                      # a live page (product, store): what it shows on the day it was read
            found.append({"outlet": o["name"] if o else own, "tier": "A", "kind": f"official page, read on {today}",
                          "title": data.get("title") or u, "url": u, "date": today, "excerpt": excerpt})

    # 3. newsroom coverage, even from a single outlet (it counts only together with the above, or with a second outlet)
    extra, _ = find_update(case, f, log, allow_single=True)
    for x in extra or []:
        if all(x["url"] != y["url"] for y in found):
            found.append(x)

    if not found:
        return None, (f"past-due check: read {read_posts} official post(s) and {read_pages} official page(s); "
                      "none of them is about this case yet")
    outlets = {x["outlet"] for x in found}
    if not (any(x["tier"] == "A" for x in found) or len(outlets) >= 2):
        return None, (f"past-due check: coverage only from {', '.join(sorted(outlets))}, and no official page about "
                      f"this case yet ({read_posts} official post(s), {read_pages} official page(s) read)")
    return clean(found, MAX_DUE_SOURCES), ""
