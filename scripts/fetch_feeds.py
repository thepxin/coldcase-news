"""Fetch the live side-panel data and write it to data/feeds/*.json for Hugo.

Runs in GitHub Actions every 3 hours (see .github/workflows/feeds.yml).
Hugo reads these files at build time, so visitors' browsers never contact these sources.

Rules:
- Each feed is independent. One failing source never stops the others.
- A file is only rewritten when its data actually changed.
- If a source fails, the last good data is kept for up to STALE_HOURS.
  After that the file says "unavailable" and the panel hides itself.
- The script always exits 0, so a feed problem never fails the workflow.

Sources (all free):
  wire    newest headlines from the approved tech outlets in data/sources.json (their public RSS feeds)
  ai      AI model watch: LMArena's people's leaderboard + Epoch AI's newest models (both CC BY 4.0)
  crypto  Bitcoin, Ethereum and Solana prices in USD and INR from CoinGecko's free public API (credit shown)
  launches  the next rocket launches from The Space Devs' Launch Library 2 (free: 15 requests an hour without a key;
            we use 8 a day; they ask sites to keep a copy instead of sending visitors to them, which is what we do)
  support   when phones, Windows and Macs stop getting updates, from endoflife.date (free, open source, no key)
These two feed the Stakeout page (/stakeout/). Its outage board is live instead: functions/api/status.js.
"""
import json
import os
import re
import sys
import time
from datetime import datetime, timedelta, timezone

import requests

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

OUT_DIR = os.environ.get("FEEDS_OUT_DIR", "data/feeds")
STALE_HOURS = int(os.environ.get("FEEDS_STALE_HOURS", "48"))
TIMEOUT = 30
UA = "ColdCaseTech-feeds/1.0 (+https://coldcasetech.com/)"
COINGECKO_URL = ("https://api.coingecko.com/api/v3/simple/price"
                 "?ids=bitcoin,ethereum,solana&vs_currencies=usd,inr&include_24hr_change=true")
COINS = [("bitcoin", "BTC"), ("ethereum", "ETH"), ("solana", "SOL")]
LAUNCHES_URL = "https://ll.thespacedevs.com/2.3.0/launches/upcoming/?limit=12&mode=normal"
LAUNCHES_SHOWN = 6
EOL_URL = "https://endoflife.date/api/v1/products/{}"
WIRE_ITEMS = 8
WIRE_PER_OUTLET = 2
def now_utc():
    return datetime.now(timezone.utc)


def iso(dt):
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")


def get_json(url, **kw):
    headers = {"User-Agent": UA, "Accept": "application/json"}
    headers.update(kw.pop("headers", {}))
    r = requests.get(url, headers=headers, timeout=TIMEOUT, **kw)
    r.raise_for_status()
    return r.json()


# ---------------------------------------------------------------- sources

def fetch_wire():
    """Newest headlines from approved tech outlets (no deal posts), at most 2 per outlet."""
    import source_discovery as D
    cfg = D.load_config()
    items = [i for i in D.read_feeds(cfg, log=lambda *_: None, desk="tech")
             if not D.DEAL_TITLE.search(i["title"]) and not D.SECURITY_TITLE.search(i["title"])]
    if not items:
        raise RuntimeError("no feed items")
    items.sort(key=lambda i: i["date"], reverse=True)
    out, per = [], {}
    for i in items:
        name = i["outlet"]["name"]
        if per.get(name, 0) >= WIRE_PER_OUTLET:
            continue
        per[name] = per.get(name, 0) + 1
        out.append({"title": i["title"][:140], "url": i["url"], "outlet": name, "date": iso(i["date"])})
        if len(out) >= WIRE_ITEMS:
            break
    return {"items": out}


def fetch_crypto():
    key = os.environ.get("COINGECKO_API_KEY", "").strip()  # optional free "Demo" key from coingecko.com
    d = get_json(COINGECKO_URL, headers={"x-cg-demo-api-key": key} if key else {})
    items = []
    for cid, sym in COINS:
        c = d.get(cid) or {}
        if "usd" not in c:
            continue
        items.append({"symbol": sym, "usd": c["usd"], "inr": c.get("inr"),
                      "change_24h": round(float(c.get("usd_24h_change") or 0), 2)})
    if not items:
        raise RuntimeError("no prices returned")
    return {"items": items, "source": "CoinGecko", "source_url": "https://www.coingecko.com/"}


SHORT_PROVIDER = {
    "China Aerospace Science and Technology Corporation": "CASC (China)",
    "China Aerospace Science and Industry Corporation": "CASIC (China)",
    "Russian Federal Space Agency (ROSCOSMOS)": "Roscosmos",
    "United Launch Alliance": "ULA",
    "Indian Space Research Organization": "ISRO",
    "National Aeronautics and Space Administration": "NASA",
    "Japan Aerospace Exploration Agency": "JAXA",
    "Mitsubishi Heavy Industries": "Mitsubishi (Japan)",
}
SHORT_PLACE = {", People's Republic of China": ", China", ", Republic of Kazakhstan": ", Kazakhstan",
               ", Russian Federation": ", Russia"}


def _parse_iso(v):
    try:
        return datetime.strptime(v[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)
    except Exception:
        return None


def fetch_launches():
    """Next rocket launches. Only what the page shows is kept: rocket, mission, time and how exact it is, status."""
    d = get_json(LAUNCHES_URL)
    out = []
    for l in d.get("results") or []:
        net = _parse_iso(l.get("net") or "")
        if not net or net < now_utc() - timedelta(hours=1):
            continue   # already launched
        name = l.get("name") or ""
        parts = name.split(" | ", 1)
        rocket = (((l.get("rocket") or {}).get("configuration") or {}).get("name") or parts[0]).strip()
        mission = ((l.get("mission") or {}).get("name") or (parts[1] if len(parts) > 1 else "")).strip()
        rocket = re.sub(r" Block \d+$", "", rocket)   # "Falcon 9 Block 5" -> "Falcon 9"
        mission = mission.replace(" TBD?", "").strip()
        provider = ((l.get("launch_service_provider") or {}).get("name") or "").strip()
        place = (((l.get("pad") or {}).get("location") or {}).get("name") or "").strip()
        for long, short in SHORT_PLACE.items():
            place = place.replace(long, short)
        status = ((l.get("status") or {}).get("abbrev") or "").strip()
        precision = ((l.get("net_precision") or {}).get("name") or "").strip()
        if not rocket:
            continue
        out.append({"rocket": rocket, "mission": mission, "net": iso(net), "status": status,
                    "precision": precision or "Day", "provider": SHORT_PROVIDER.get(provider, provider), "pad": place})
        if len(out) >= LAUNCHES_SHOWN:
            break
    if not out:
        raise RuntimeError("no upcoming launches returned")
    return {"items": out, "source": "The Space Devs (Launch Library 2)", "source_url": "https://thespacedevs.com/llapi"}


# Support clock: one card per product. "prefix" is put in front of the API's model labels; dates for Pixel are months.
SUPPORT = [
    {"id": "pixel", "name": "Google Pixel", "prefix": "", "month": True,
     "note": "Google publishes an end date for every Pixel."},
    {"id": "windows", "name": "Windows", "prefix": "Windows ", "only": "-w",
     "note": "Home and Pro editions. Each yearly update gets about 2 years of fixes."},
    {"id": "iphone", "name": "iPhone", "prefix": "iPhone ", "still": True,
     "note": "Apple doesn't announce end dates; it drops models when a new iOS comes out."},
    {"id": "macos", "name": "Mac", "prefix": "", "still": True,
     "note": "Apple doesn't announce end dates; older macOS versions stop getting fixes."},
]


def _label(rel, cfg):
    lab = (rel.get("label") or rel.get("name") or "").strip()
    lab = lab.replace(" (W)", "")
    if lab.startswith("macOS ") and "(" in lab:   # "macOS 14 (Sonoma)" -> "macOS 14 Sonoma"
        lab = lab.replace("(", "").replace(")", "")
    return cfg["prefix"] + lab


def _join(labels, prefix_word):
    """["Pixel 7", "Pixel 7 Pro"] -> "Pixel 7 and 7 Pro" (the shared first word is said once)."""
    if not labels:
        return ""
    first, rest = labels[0], labels[1:]
    rest = [x[len(prefix_word):] if prefix_word and x.startswith(prefix_word) else x for x in rest]
    allx = [first] + rest
    return allx[0] if len(allx) == 1 else ", ".join(allx[:-1]) + " and " + allx[-1]


def support_card(cfg, releases, today):
    rels = [r for r in releases if not cfg.get("only") or str(r.get("name", "")).endswith(cfg["only"])]
    word = (cfg["prefix"] or (_label(rels[0], cfg).split(" ")[0] + " ")) if rels else ""

    def group(rs):
        rs = sorted(rs, key=lambda r: (r.get("releaseDate") or "", len(_label(r, cfg))))
        return _join([_label(r, cfg) for r in rs], word)

    by_date = {}
    for r in rels:
        e = r.get("eolFrom")
        if isinstance(e, str) and len(e) >= 10:
            by_date.setdefault(e[:10], []).append(r)
    card = {"name": cfg["name"], "note": cfg["note"], "link": f"https://endoflife.date/{cfg['id']}"}
    if cfg.get("month"):
        card["month"] = True
    ended = sorted(d for d in by_date if d <= today)
    future = sorted(d for d in by_date if d > today)
    if ended:
        card["ended"] = {"what": group(by_date[ended[-1]]), "date": ended[-1]}
    if future:
        card["next"] = [{"what": group(by_date[d]), "date": d} for d in future[:2]]
    if cfg.get("still"):
        live = [r for r in rels if r.get("isMaintained") and not r.get("isEol")]
        live.sort(key=lambda r: r.get("releaseDate") or "")
        if live and cfg["id"] == "iphone":
            oldest = live[0]
            card["still"] = f"{_label(oldest, cfg)} ({(oldest.get('releaseDate') or '')[:4]}) and newer"
        elif live:
            card["still"] = _join([_label(r, cfg) for r in live], word)
    if not (card.get("ended") or card.get("next") or card.get("still")):
        return None
    return card


def fetch_support():
    today = now_utc().strftime("%Y-%m-%d")
    items = []
    for cfg in SUPPORT:
        try:
            d = get_json(EOL_URL.format(cfg["id"]))
            releases = (d.get("result") or {}).get("releases") or []
            card = support_card(cfg, releases, today)
            if card:
                items.append(card)
        except Exception as e:   # one product failing never hides the others
            print(f"support: {cfg['id']} failed ({e})")
    if not items:
        raise RuntimeError("no product data returned")
    return {"items": items, "source": "endoflife.date", "source_url": "https://endoflife.date/"}


# ---------------------------------------------------------------- AI model watch (19 Dec 2026)
# Two open datasets, both CC BY 4.0 and credited on the page:
#  - LMArena's leaderboard (people vote between two anonymous answers), read from its Hugging Face dataset;
#  - Epoch AI's database of AI models (release dates, who made them, open or closed), read about once a day.
# Only what the page shows is kept. Nothing is estimated: a model with no matching release row simply shows "—".
ARENA_ROWS = "https://datasets-server.huggingface.co/rows"
ARENA_DATASET = "lmarena-ai/leaderboard-dataset"
ARENA_CONFIGS = ("text_style_control",)     # one view only, so ranks never switch; on failure the last good data stays
ARENA_KEEP = 40                                     # top models kept for the compare tool
EPOCH_CSV = "https://epoch.ai/data/all_ai_models.csv"
RELEASES_DAYS = 365   # a year, so the top models can find their release date; the page shows the newest 8
RELEASES_EVERY_HOURS = 20
MAJOR_LABS = ("openai", "anthropic", "google", "deepmind", "meta", "xai", "mistral", "deepseek", "alibaba", "qwen",
              "moonshot", "zhipu", "z.ai", "microsoft", "amazon", "nvidia", "tencent", "bytedance", "baidu", "cohere",
              "minimax", "ai21", "apple", "ibm", "samsung")
ORG_NAMES = {"openai": "OpenAI", "anthropic": "Anthropic", "google": "Google", "meta": "Meta", "xai": "xAI",
             "deepseek": "DeepSeek", "moonshot": "Moonshot AI", "zai": "Z.ai", "mistral": "Mistral", "alibaba": "Alibaba",
             "amazon": "Amazon", "microsoft": "Microsoft", "nvidia": "NVIDIA", "tencent": "Tencent", "minimax": "MiniMax",
             "bytedance": "ByteDance", "cohere": "Cohere", "ibm": "IBM", "baidu": "Baidu"}


def slugify(name):
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", str(name).lower())).strip("-")[:60]


def _norm(name):
    return re.sub(r"[^a-z0-9]", "", str(name).lower())


def _base(name):
    """A model's name without its setting in brackets: "GPT-6.3 Astra (Max)" -> "gpt63astra" (Epoch AI lists the model,
    LMArena lists each setting of it)."""
    return _norm(re.sub(r"\s*\([^)]*\)\s*$", "", str(name)))


def _num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def _pick(row, *keys):
    return next((row[k] for k in keys if row.get(k) not in (None, "")), None)


ARENA_FILTER = "https://datasets-server.huggingface.co/filter"
ARENA_TOPICS = ("coding", "math", "creative_writing", "hard_prompts", "expert", "instruction_following",
                "multi_turn", "longer_query")   # the topics the compare tool can show (languages are left out)


ARENA_WAITS = (2, 5, 10, 20)      # seconds before asking again when the data server is busy (it often is)
ARENA_BUDGET = 240                # seconds in all: after this, no more second tries (the job itself has 10 minutes)
ARENA_HOLD_DAYS = 4               # how long a complete older leaderboard may stand in for an incomplete new one
# Every comparison page that has existed (the top six change). fetch_ai keeps the list in ai.json ("pages") from here on,
# so a link we posted or a search engine saved never turns into "page not found".
ARENA_PAGES_SEED = (
    "gpt-6-3-astra-max-vs-gemini-4-carbon-high",
    "gpt-6-3-astra-max-vs-gemini-4-argon-high",
    "gpt-6-3-astra-max-vs-muse-wonder-max",
    "gpt-6-3-astra-max-vs-gemini-4-neon-xhigh",
    "gpt-6-3-astra-max-vs-claude-fable-5-2-max",
    "gemini-4-carbon-high-vs-gemini-4-argon-high",
    "gemini-4-carbon-high-vs-muse-wonder-max",
    "gemini-4-carbon-high-vs-gemini-4-neon-xhigh",
    "gemini-4-carbon-high-vs-claude-fable-5-2-max",
    "gemini-4-argon-high-vs-muse-wonder-max",
    "gemini-4-argon-high-vs-gemini-4-neon-xhigh",
    "gemini-4-argon-high-vs-claude-fable-5-2-max",
    "muse-wonder-max-vs-gemini-4-neon-xhigh",
    "muse-wonder-max-vs-claude-fable-5-2-max",
    "gemini-4-neon-xhigh-vs-claude-fable-5-2-max",
    "gemini-4-neon-xhigh-vs-muse-wonder-max",
    "gpt-6-3-astra-max-vs-claude-opus-5-5-high",
    "gpt-6-3-astra-max-vs-claude-fable-5-1-max",
    "gemini-4-carbon-high-vs-claude-opus-5-5-high",
    "gemini-4-carbon-high-vs-claude-fable-5-1-max",
    "gemini-4-argon-high-vs-claude-opus-5-5-high",
    "gemini-4-argon-high-vs-claude-fable-5-1-max",
    "gemini-4-neon-xhigh-vs-claude-opus-5-5-high",
    "gemini-4-neon-xhigh-vs-claude-fable-5-1-max",
    "claude-opus-5-5-high-vs-claude-fable-5-1-max")
ARENA_PAGES_MAX = 150


def _arena_get(params, deadline):
    """One request, with patient second tries. 22 Dec 2026: without them, a busy server dropped topics at random, so
    rows on the compare page came and went from one refresh to the next."""
    if time.monotonic() > deadline:
        raise RuntimeError("no time left in this run")
    for wait in ARENA_WAITS + (None,):
        try:
            return get_json(ARENA_FILTER, params=params)
        except Exception:
            if wait is None or time.monotonic() + wait > deadline:
                raise
            time.sleep(wait)


def _arena_query(cfg, where, deadline):
    """Every row of the 'latest' split that matches one condition, 100 at a time."""
    rows, off = [], 0
    while True:
        d = _arena_get({"dataset": ARENA_DATASET, "config": cfg, "split": "latest",
                        "where": where, "offset": off, "length": 100}, deadline)
        batch = [r.get("row") or {} for r in d.get("rows") or []]
        rows += batch
        off += len(batch)
        if not batch or off >= int(d.get("num_rows_total") or 0) or off >= 2000:
            return rows


def _arena_rows():
    """The overall leaderboard plus the topics we show, from the first config that answers. Asked topic by topic,
    so no topic is cut off by a row limit (19 Dec fix: a 3,000-row cap had dropped maths and the rest)."""
    last, deadline = None, time.monotonic() + ARENA_BUDGET
    for cfg in ARENA_CONFIGS:
        try:
            rows = _arena_query(cfg, "\"category\"='overall'", deadline)
            if not rows:
                continue
            for t in ARENA_TOPICS:
                try:
                    rows += _arena_query(cfg, f"\"category\"='{t}'", deadline)
                except Exception as e:      # one missing topic is not a failure
                    print(f"ai: topic {t} skipped ({e})")
            return cfg, rows
        except Exception as e:  # try the next config
            last = e
    raise RuntimeError(f"LMArena leaderboard did not answer ({last})")


def fetch_arena():
    cfg, rows = _arena_rows()
    date_of = lambda r: str(_pick(r, "leaderboard_publish_date", "publish_date") or "")[:10]
    published = max(date_of(r) for r in rows)
    rows = [r for r in rows if date_of(r) == published]
    by_cat = {}
    for r in rows:
        by_cat.setdefault(str(r.get("category") or "overall").lower(), []).append(r)
    overall = by_cat.get("overall") or []
    if len(overall) < 5:
        raise RuntimeError(f"LMArena: only {len(overall)} overall rows")
    score_of = lambda r: _num(_pick(r, "rating", "index_score", "score"))
    overall.sort(key=lambda r: (_num(_pick(r, "rank")) or 9999, -(score_of(r) or 0)))
    models, seen = [], set()
    for r in overall:
        name = str(_pick(r, "model_name", "model") or "").strip()
        if not name or slugify(name) in seen:
            continue
        seen.add(slugify(name))
        lic = str(_pick(r, "license") or "").strip()
        org = str(_pick(r, "organization") or "").strip()
        lo, hi = _num(_pick(r, "index_score_ci_lower", "rating_q025", "rating_lower")), \
            _num(_pick(r, "index_score_ci_upper", "rating_q975", "rating_upper"))
        models.append({
            "name": name, "slug": slugify(name),
            "org": ORG_NAMES.get(org.lower(), org[:1].upper() + org[1:] if org else ""),
            "license": lic, "open": bool(lic) and lic.lower() not in ("proprietary", "closed"),
            "score": round(score_of(r) or 0, 1),
            "lo": round(lo, 1) if lo is not None else None, "hi": round(hi, 1) if hi is not None else None,
            "votes": int(_num(_pick(r, "session_count", "vote_count", "num_battles", "votes")) or 0),
            "rank": int(_num(_pick(r, "rank")) or 0), "cats": {}})
        if len(models) >= ARENA_KEEP:
            break
    keep = {m["name"]: m for m in models}
    cats = []
    for cat, crow in sorted(by_cat.items()):
        if cat == "overall":
            continue
        hit = 0
        for r in crow:
            m = keep.get(str(_pick(r, "model_name", "model") or "").strip())
            rk = int(_num(_pick(r, "rank")) or 0)
            if m and rk:
                m["cats"][cat] = rk
                hit += 1
        if hit:
            cats.append(cat)
    return {"config": cfg, "published": published, "categories": cats, "models": models,
            "source": "LMArena leaderboard", "source_url": "https://huggingface.co/datasets/lmarena-ai/leaderboard-dataset",
            "license": "CC BY 4.0"}


def fetch_releases():
    """Newest AI models from Epoch AI's database: language or multimodal models from the last RELEASES_DAYS days,
    notable ones or from a major lab."""
    import csv
    import io
    r = requests.get(EPOCH_CSV, headers={"User-Agent": UA}, timeout=90)
    r.raise_for_status()
    rows = csv.DictReader(io.StringIO(r.content.decode("utf-8-sig", errors="replace")))
    today = now_utc().date()
    out = []
    for row in rows:
        get = lambda *ks: next((str(row[k]).strip() for k in ks if k in row and str(row[k] or "").strip()), "")
        try:
            d = datetime.strptime(get("Publication date")[:10], "%Y-%m-%d").date()
        except ValueError:
            continue
        if (today - d).days > RELEASES_DAYS or d > today:
            continue
        dom = get("Domain").lower()
        if "language" not in dom and "multimodal" not in dom:
            continue
        org = get("Organization")
        if not get("Notability criteria") and not any(k in org.lower() for k in MAJOR_LABS):
            continue
        link = re.split(r"[\s,]+", get("Link").strip())[0] if get("Link") else ""
        out.append({"name": get("Model"), "org": org.split(",")[0].strip(), "date": d.isoformat(),
                    "link": link if link.startswith("https://") else "", "access": get("Model accessibility")})
    out = [o for o in out if o["name"]]
    out.sort(key=lambda o: o["date"], reverse=True)
    if not out:
        raise RuntimeError("Epoch AI: no recent language models found")
    return {"items": out[:40], "source": "Epoch AI, Data on AI Models", "source_url": "https://epoch.ai/data/ai-models",
            "license": "CC BY 4.0", "fetched": iso(now_utc())}


def complete_arena(new, old):
    """A topic that still did not answer must not vanish from the site. Same leaderboard date: take the missing topic's
    ranks from the last good copy. A newer leaderboard with topics missing: keep the last complete one (with its own
    date) for up to ARENA_HOLD_DAYS, so ranks from two different days are never mixed."""
    had = set((old or {}).get("categories") or [])
    missing = sorted((had & set(ARENA_TOPICS)) - set(new["categories"]))
    if not missing or old.get("config") != new["config"]:
        return new
    if old.get("published") == new["published"]:
        before = {m["slug"]: m.get("cats") or {} for m in old.get("models") or []}
        for m in new["models"]:
            for t in missing:
                if t in before.get(m["slug"], {}):
                    m["cats"][t] = before[m["slug"]][t]
        new["categories"] = sorted(set(new["categories"]) | set(missing))
        print(f"ai: {', '.join(missing)} did not answer; kept from the last copy of the same leaderboard")
        return new
    try:
        gap = (datetime.strptime(new["published"], "%Y-%m-%d") - datetime.strptime(old["published"], "%Y-%m-%d")).days
    except (KeyError, TypeError, ValueError):
        return new
    if 0 < gap <= ARENA_HOLD_DAYS and len(had) > len(new["categories"]):
        print(f"ai: the {new['published']} leaderboard came without {', '.join(missing)}; "
              f"keeping the complete one of {old['published']} until the next run")
        return old
    return new


def remember_pages(arena, pages):
    """The comparison pages to keep: every pair that has had one, oldest first, plus today's top six."""
    out = list(dict.fromkeys(list(pages or ARENA_PAGES_SEED)))
    top = [m["slug"] for m in arena["models"][:6]]
    for i, a in enumerate(top):
        for b in top[i + 1:]:
            p = f"{a}-vs-{b}"
            if p in out:
                out.remove(p)
            out.append(p)     # today's pairs go last, so the size limit drops the longest-gone ones first
    return out[-ARENA_PAGES_MAX:]


def fetch_ai():
    """The AI model watch feed: the leaderboard (every run) plus new releases (about once a day)."""
    old = load("ai") or {}
    arena = complete_arena(fetch_arena(), old.get("arena") if old.get("status") == "ok" else None)
    rel = old.get("releases") if old.get("status") == "ok" and (old.get("releases") or {}).get("items") else None
    try:
        fresh = bool(rel) and (now_utc() - datetime.strptime(rel["fetched"], "%Y-%m-%dT%H:%M:%SZ").replace(
            tzinfo=timezone.utc)) < timedelta(hours=RELEASES_EVERY_HOURS)
    except Exception:
        fresh = False
    if not fresh:
        try:
            rel = fetch_releases()
        except Exception as e:
            print(f"ai: releases FAILED ({e}); " + ("keeping the last list" if rel else "none to show"))
    by_name = {}
    for i in (rel or {}).get("items", []):
        by_name.setdefault(_base(i["name"]), i)
    for m in arena["models"]:
        hit = by_name.get(_base(m["name"]))
        if hit:
            m["released"], m["link"] = hit["date"], hit["link"]
            if m["name"] == m["name"].lower():   # a code-style name ("gpt-6-astra"): show the lab's own spelling
                m["label"] = hit["name"]
    return {"arena": arena, "releases": rel or {"items": []}, "items": arena["models"],
            "pages": remember_pages(arena, old.get("pages"))}


# ---------------------------------------------------------------- writing

def load(name):
    try:
        with open(os.path.join(OUT_DIR, f"{name}.json"), encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def comparable(d):
    return {k: v for k, v in (d or {}).items() if k not in ("updated", "checked")}


def save(name, payload):
    """Write only if the data changed. Returns True when the file changed."""
    payload = {k: v for k, v in payload.items() if not k.startswith("_")}
    old = load(name)
    new = {"status": "ok", **payload}
    if old and old.get("status") == "ok" and comparable(old) == comparable(new):
        print(f"{name}: unchanged")
        return False
    new["updated"] = iso(now_utc())
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(os.path.join(OUT_DIR, f"{name}.json"), "w", encoding="utf-8") as f:
        json.dump(new, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")
    print(f"{name}: updated ({len(new.get('items', []))} items)")
    return True


def mark_failed(name, err):
    old = load(name)
    if old and old.get("status") == "ok":
        try:
            age = now_utc() - datetime.strptime(old["updated"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
        except Exception:
            age = timedelta(days=999)
        if age < timedelta(hours=STALE_HOURS):
            print(f"{name}: FAILED ({err}); keeping last good data from {old['updated']}")
            return False
    if old and old.get("status") == "unavailable":
        print(f"{name}: still unavailable ({err})")
        return False
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(os.path.join(OUT_DIR, f"{name}.json"), "w", encoding="utf-8") as f:
        json.dump({"status": "unavailable", "updated": iso(now_utc())}, f, indent=1)
        f.write("\n")
    print(f"{name}: FAILED ({err}); marked unavailable, panel will hide")
    return True


def run(name, fn, *args):
    try:
        return fn(*args)
    except Exception as e:
        mark_failed(name, e)
        return None


def main():
    for name, fn in (("wire", fetch_wire), ("crypto", fetch_crypto), ("launches", fetch_launches),
                     ("support", fetch_support), ("ai", fetch_ai)):
        data = run(name, fn)
        if data:
            save(name, data)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # never fail the workflow
        print(f"fetch_feeds: unexpected error: {e}")
    sys.exit(0)
