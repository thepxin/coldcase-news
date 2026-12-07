"""Saved copies of the official page behind each open case (7 Dec 2026).

When an open case is published, and again on its due date, ask the Internet Archive (web.archive.org) to save a copy
of the official page the case cites, and list it on the case as "Saved copy". If the company later edits or removes
that page, the promise as it was stated stays on the record. Nothing here can stop or change an article: if the
Archive does not answer, the copy is simply tried again on the next run.

Run after the daily run (it adds the case pages it changed to run_result.json, so they are committed with the run).
Usage: python scripts/snapshots.py [--dry-run]
"""
import json
import os
import re
import sys
import time
from datetime import datetime, timedelta, timezone

import requests

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cases  # noqa: E402

START = "2026-12-07"          # open cases filed from this day get a copy when published (older ones only on the due date)
DUE_WINDOW_DAYS = 3           # a due-date copy is tried for 3 days after the due date (in case the Archive is busy)
MAX_PER_RUN = 4               # the Archive limits how often one visitor may ask; the rest wait for the next run
PAUSE = 12                    # seconds between requests
SAVE = "https://web.archive.org/save/"
UA = "ColdCaseTech/1.0 (+https://coldcasetech.com/about/; saved copies of official pages for open cases)"
STAMP = re.compile(r"/web/(\d{14})/")


def official_url(case):
    """The official page the case cites (the first official source)."""
    for s in case.get("sources") or []:
        if s.get("tier") == "A" and str(s.get("url", "")).startswith("http"):
            return s["url"]
    return ""


def wanted(case, today):
    """Why this case needs a copy now ("published" / "due"), or ""."""
    if case.get("status") != "open" or not official_url(case):
        return ""
    have = [str(x.get("date", "")) for x in case.get("snapshots") or [] if isinstance(x, dict)]
    filed = str(case.get("date", ""))[:10]
    due = str(case.get("due_by", ""))[:10]
    day = today.strftime("%Y-%m-%d")
    if due and due <= day and (today - cases._day(due)).days <= DUE_WINDOW_DAYS and not any(h >= due for h in have):
        return "due"
    if filed >= START and not have:
        return "published"
    return ""


def save(url):
    """Ask the Archive to save url. Returns the saved copy's address, or "" when it did not work."""
    try:
        r = requests.get(SAVE + url, headers={"User-Agent": UA}, timeout=120, allow_redirects=True)
    except requests.RequestException as e:
        print(f"  the Archive did not answer ({str(e)[:100]})")
        return ""
    where = r.headers.get("Content-Location", "") or r.url
    m = STAMP.search(where)
    if r.status_code != 200 or not m:
        print(f"  the Archive did not save it (HTTP {r.status_code})")
        return ""
    return f"https://web.archive.org/web/{m.group(1)}/{url}"


def main(dry_run=False):
    today = datetime.now(timezone.utc)
    todo = [(c, why) for c in cases.load_cases() for why in [wanted(c, today)] if why]
    if not todo:
        print("Saved copies: nothing to save today.")
        return 0
    changed = []
    for i, (c, why) in enumerate(todo[:MAX_PER_RUN]):
        url = official_url(c)
        print(f"Saved copies: {c['_slug']} ({'due date' if why == 'due' else 'new open case'}): {url}")
        if dry_run:
            continue
        if i:
            time.sleep(PAUSE)
        copy = save(url)
        if not copy:
            continue
        path = c["_path"]
        new_text = cases.add_snapshot(path, today.strftime("%Y-%m-%d"), copy)
        with open(path, "w", encoding="utf-8") as f:
            f.write(new_text)
        changed.append(path)
        print(f"  saved: {copy}")
    if len(todo) > MAX_PER_RUN:
        print(f"Saved copies: {len(todo) - MAX_PER_RUN} more wait for the next run.")
    if changed and os.path.exists("run_result.json"):
        result = json.load(open("run_result.json", encoding="utf-8"))
        result["case_files"] = sorted(set(result.get("case_files") or []) | set(changed))
        with open("run_result.json", "w", encoding="utf-8") as f:
            json.dump(result, f)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main("--dry-run" in sys.argv))
    except Exception as e:     # never let a saved copy stop the run
        print(f"::warning::Saved copies had a problem ({str(e)[:200]}); nothing else is affected.")
        sys.exit(0)
