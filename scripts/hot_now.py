"""What is hot right now, saved for the share kit (9 Dec 2026).

Writes data/hot.json: the words people are searching for and reading about right now (Google Trends US + India,
the Hacker News front page; scripts/trends.py) plus the always-famous names (trends.HOT_NAMES). The share kit
(layouts/share.html) uses it only to RANK finished, fact-checked articles, so you post the strongest ones first.
It is never a source and never changes an article. If the trend feeds don't answer, the last file is kept.
"""
import json
import os
import sys
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import trends  # noqa: E402

OUT = "data/hot.json"
KEEP = 80   # the strongest words only


def main():
    hot = trends.Hot.fetch()
    words = dict(sorted(hot.weight.items(), key=lambda kv: (-kv[1], kv[0]))[:KEEP])
    if not words:
        print("Hot now: the trend feeds did not answer; keeping the last list.")
        return 0
    data = {"generated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "words": words, "famous": sorted(trends.HOT_NAMES)}
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1)
        f.write("\n")
    print(f"Hot now: {len(words)} trending words saved to {OUT}.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:   # never stop the run
        print(f"::warning::Hot now had a problem ({str(e)[:200]}); nothing else is affected.")
        sys.exit(0)
