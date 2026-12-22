"""Read existing cases and append dated updates to them, without rewriting the original case.

A case is a post in content/posts/. Its original text (the body) is never changed by the robot.
An update is appended to the post's 'updates:' list in the top section (front matter), and the case's
current status lines (status, verdict, now, lastmod) are set to the newest state. Git keeps every earlier version.
"""
import glob
import json
import os
import re
from datetime import datetime, timedelta, timezone

import yaml

POSTS = "content/posts"
CHECKS_FILE = "data/case_checks.json"
FM = re.compile(r"^---\n(.*?)\n---\n(.*)$", re.S)


def read_case(path):
    text = open(path, encoding="utf-8").read()
    m = FM.match(text)
    if not m:
        return None
    fm = yaml.safe_load(m.group(1)) or {}
    fm["_path"] = path
    fm["_slug"] = os.path.splitext(os.path.basename(path))[0]
    return fm


def _day(value):
    try:
        return datetime.strptime(str(value)[:10], "%Y-%m-%d").replace(tzinfo=timezone.utc)
    except ValueError:
        return None


def last_activity(case):
    """Date of the newest update, or the publication date."""
    ups = case.get("updates") or []
    return _day(ups[-1].get("date")) if ups else _day(case.get("date"))


def all_urls(case):
    urls = {s.get("url") for s in case.get("sources") or [] if isinstance(s, dict)}
    for u in case.get("updates") or []:
        urls |= {s.get("url") for s in u.get("sources") or [] if isinstance(s, dict)}
    return {u for u in urls if u}


def load_cases(posts_dir=POSTS):
    out = []
    for p in sorted(glob.glob(os.path.join(posts_dir, "*.md"))):
        try:
            c = read_case(p)
        except Exception:
            c = None
        if c and c.get("sources") and c.get("desk") in ("tech", "security") and not c.get("draft"):
            out.append(c)
    return out


def update_candidates(cases, now=None, recent_days=180, limit=40, min_recent=15):
    """Which cases the update desk looks at, most urgent first:
    1. open cases whose due date has passed, 2. other open cases (soonest due first),
    3. closed cases and reports with activity in the last `recent_days` days (newest first). Hardware and performance
       stories run for months (firmware fixes, driver updates, price cuts, recalls), so they are followed for 6 months.
    EVERY open case is looked at (the site says "checked every day"); `limit` only bounds the rest, which always keep at
    least `min_recent` places. (22 Dec 2026: a flat limit of 40 had silently left out 15 of 55 open cases.)"""
    now = now or datetime.now(timezone.utc)
    open_cases = [c for c in cases if c.get("status") == "open"]
    due = lambda c: _day(c.get("due_by")) or now + timedelta(days=3650)
    past_due = sorted([c for c in open_cases if due(c) <= now], key=due)
    upcoming = sorted([c for c in open_cases if due(c) > now], key=due)
    recent = sorted([c for c in cases if c.get("status") != "open" and last_activity(c)
                     and (now - last_activity(c)).days <= recent_days], key=last_activity, reverse=True)
    first = past_due + upcoming
    return first + recent[:max(min_recent, limit - len(first))]


def _q(v):
    return json.dumps(v if v is not None else "", ensure_ascii=False)


def _set_scalar(fm_text, key, value):
    line = f"{key}: {_q(value)}"
    if re.search(rf"^{key}:.*$", fm_text, re.M):
        return re.sub(rf"^{key}:.*$", lambda _: line, fm_text, count=1, flags=re.M)
    return re.sub(r"^cover:", lambda _: line + "\ncover:", fm_text, count=1, flags=re.M) if re.search(r"^cover:", fm_text, re.M) \
        else fm_text.rstrip("\n") + "\n" + line


def source_yaml(sources, indent):
    pad = " " * indent
    return "".join(
        f"{pad}- outlet: {_q(x.get('outlet', ''))}\n"
        f"{pad}  tier: {_q(x.get('tier', ''))}\n"
        f"{pad}  kind: {_q(x.get('kind', ''))}\n"
        f"{pad}  date: {_q(x.get('date', ''))}\n"
        f"{pad}  title: {_q((x.get('title') or '')[:200])}\n"
        f"{pad}  url: {_q(x.get('url', ''))}\n" for x in sources)


def append_update(path, entry, new_status, new_verdict, new_now):
    """Append one update to the case file. entry: date, summary, text, sources, verdict_from, verdict_to,
    status_from, status_to. The original body is copied through unchanged. Returns the new file text."""
    text = open(path, encoding="utf-8").read()
    m = FM.match(text)
    fm_text, body = m.group(1), m.group(2)
    block = (f"  - date: {_q(entry['date'])}\n"
             f"    summary: {_q(entry['summary'])}\n"
             f"    status_from: {_q(entry['status_from'])}\n"
             f"    status_to: {_q(entry['status_to'])}\n"
             f"    verdict_from: {_q(entry['verdict_from'])}\n"
             f"    verdict_to: {_q(entry['verdict_to'])}\n"
             f"    now_before: {_q(entry['now_before'])}\n"
             f"    text: {_q(entry['text'])}\n"
             f"    sources:\n" + source_yaml(entry["sources"], 6))
    lines = fm_text.split("\n")
    if "updates:" in lines:
        i = lines.index("updates:") + 1
        while i < len(lines) and (lines[i].startswith(" ") or lines[i].startswith("-")):
            i += 1
        lines[i:i] = block.rstrip("\n").split("\n")
        fm_text = "\n".join(lines)
    else:
        insert = "updates:\n" + block.rstrip("\n")
        if re.search(r"^cover:", fm_text, re.M):
            fm_text = re.sub(r"^cover:", lambda _: insert + "\ncover:", fm_text, count=1, flags=re.M)
        else:
            fm_text = fm_text.rstrip("\n") + "\n" + insert
    fm_text = _set_scalar(fm_text, "status", new_status)
    fm_text = _set_scalar(fm_text, "verdict", new_verdict)
    fm_text = _set_scalar(fm_text, "now", new_now)
    fm_text = _set_scalar(fm_text, "lastmod", entry["date"] + "T00:00:00Z")
    fm_text = _set_scalar(fm_text, "checked", entry["date"])
    new_text = f"---\n{fm_text}\n---\n{body}"
    # safety: the result must still be readable, keep the original body, and contain the new update
    check = yaml.safe_load(fm_text)
    assert check["updates"][-1]["text"] == entry["text"], "update did not round-trip"
    assert FM.match(new_text).group(2) == body, "original body changed"
    return new_text


def record_checks(results, path=CHECKS_FILE):
    """results: {slug: {"checked": "YYYY-MM-DD", "result": "..."}}. Kept for open cases only (the 'last checked' line)."""
    try:
        data = json.load(open(path, encoding="utf-8"))
    except Exception:
        data = {}
    data.update(results)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(dict(sorted(data.items())), f, ensure_ascii=False, indent=1)
        f.write("\n")


# ---------------------------------------------------------------------------------------------------------------
# Case numbers and case chains (7 Dec 2026)
#
# Case numbers (CC-0001 ...) were frozen on 7 Dec 2026: data/case_ids.json keeps the number every article had then
# (by page name), and every newer article carries its own `case_id:` line. A verdict, update or reopening on one of
# our own cases belongs to the same case and shares its number: the original promise, its verdict article and any
# reopened case form one chain. The "head" of a chain is its newest article: that is the one a new verdict, update
# or reopening applies to.
# ---------------------------------------------------------------------------------------------------------------
CASE_IDS = "data/case_ids.json"
CASE_NO = re.compile(r"^\s*(?:cc[\s-]*)?(\d{1,5})\s*$", re.I)


def _frozen():
    try:
        return json.load(open(CASE_IDS, encoding="utf-8"))
    except Exception:
        return {}


def case_number(case, frozen=None):
    """The case's number ("CC-0057"): its own case_id line, else the frozen list."""
    frozen = _frozen() if frozen is None else frozen
    return str(case.get("case_id") or frozen.get(case.get("_slug", ""), "") or "")


def _num(cc):
    m = CASE_NO.match(str(cc or ""))
    return int(m.group(1)) if m else 0


def freeze_loose(posts=None, path=CASE_IDS):
    """Articles published without a number (by the old robot, or added by hand) are numbered by the site after the
    highest number, oldest first (layouts/_partials/case_ids.html). Write exactly those numbers into the frozen list,
    so a new case can never take a number a page already shows. Returns the numbers added ({} when none)."""
    posts = all_posts() if posts is None else posts
    frozen = _frozen()
    nums = [_num(v) for v in frozen.values()] + [_num(c.get("case_id")) for c in posts]
    top = max(nums + [0])
    added = {}
    for c in sorted([c for c in posts if not case_number(c, frozen)], key=lambda c: (_date_of(c), str(c.get("date")))):
        top += 1
        added[c["_slug"]] = f"CC-{top:04d}"
    if added:
        frozen.update(added)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(frozen, f, indent=1)
            f.write("\n")
    return added


def next_case_id(all_cases=None):
    """The next free number for a brand-new case: one more than the highest number ever given."""
    frozen = _frozen()
    nums = [_num(v) for v in frozen.values()]
    for c in all_cases if all_cases is not None else all_posts():
        nums.append(_num(c.get("case_id")))
    return f"CC-{max(nums + [0]) + 1:04d}"


def all_posts(posts_dir=POSTS):
    """Every article (also the few without sources), for case numbers and chains."""
    out = []
    for p in sorted(glob.glob(os.path.join(posts_dir, "*.md"))):
        try:
            c = read_case(p)
        except Exception:
            c = None
        if c and not c.get("draft"):
            out.append(c)
    return out


def _date_of(case):
    d = _day(case.get("date"))
    return d or datetime.min.replace(tzinfo=timezone.utc)


def resolve(ref, posts=None):
    """The case a `case:` line points at. ref is a case number ("CC-0057", "cc 57", "57"), a page address
    ("/posts/2026-10-30-some-case/", "https://coldcasetech.com/posts/...") or a page name. Returns
    (head, chain, problem): head = the chain's newest article (the one a verdict, update or reopening applies to),
    chain = every article of the case, oldest first, and problem = "" or why the line cannot be used."""
    posts = all_posts() if posts is None else posts
    frozen = _frozen()
    ref = str(ref or "").strip()
    if not ref:
        return None, [], "the case: line is empty"
    if CASE_NO.match(ref):
        cc = f"CC-{_num(ref):04d}"
    else:
        slug = re.sub(r"^https?://[^/]+", "", ref).strip().strip("/")
        slug = slug.split("/")[-1] if slug else ""
        slug = re.sub(r"\.md$", "", slug)
        found = [c for c in posts if c.get("_slug") == slug]
        if not found:
            return None, [], f"no article at '{ref}' (use the case number, e.g. CC-0057, or the article's address)"
        cc = case_number(found[0], frozen)
        if not cc:
            return found[0], [found[0]], ""
    chain = sorted([c for c in posts if case_number(c, frozen) == cc], key=_date_of)
    if not chain:
        return None, [], f"there is no case {cc}"
    return chain[-1], chain, ""


def set_fields(path, values: dict):
    """Set top-section lines (e.g. closed_by, reopened_by, due, due_by) on an article without touching its body."""
    text = open(path, encoding="utf-8").read()
    m = FM.match(text)
    fm_text, body = m.group(1), m.group(2)
    for k, v in values.items():
        fm_text = _set_scalar(fm_text, k, v)
    new_text = f"---\n{fm_text}\n---\n{body}"
    yaml.safe_load(fm_text)                                  # still readable
    assert FM.match(new_text).group(2) == body, "original body changed"
    return new_text


def add_snapshot(path, date: str, url: str):
    """Add one saved copy ({date, url}) to an article's `snapshots:` list, keeping the body. Returns the new text."""
    text = open(path, encoding="utf-8").read()
    m = FM.match(text)
    fm_text, body = m.group(1), m.group(2)
    block = [f"  - date: {_q(date)}", f"    url: {_q(url)}"]
    lines = fm_text.split("\n")
    if "snapshots:" in lines:
        i = lines.index("snapshots:") + 1
        while i < len(lines) and (lines[i].startswith(" ") or lines[i].startswith("-")):
            i += 1
        lines[i:i] = block
        fm_text = "\n".join(lines)
    else:
        insert = "\n".join(["snapshots:"] + block)
        if re.search(r"^cover:", fm_text, re.M):
            fm_text = re.sub(r"^cover:", lambda _: insert + "\ncover:", fm_text, count=1, flags=re.M)
        else:
            fm_text = fm_text.rstrip("\n") + "\n" + insert
    new_text = f"---\n{fm_text}\n---\n{body}"
    check = yaml.safe_load(fm_text)
    assert check["snapshots"][-1]["url"] == url, "snapshot did not round-trip"
    assert FM.match(new_text).group(2) == body, "original body changed"
    return new_text
