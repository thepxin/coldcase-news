"""Reach test (12 Dec 2026): which approved sources can the checker actually open from GitHub's servers?

Run it from Actions -> "Reach test" -> Run workflow. It uses no AI and publishes nothing. For every site on the robot's
list (data/sources.json) and the editor's list (data/draft_sources.json) it opens, exactly as the checker does
(source_discovery.fetch_html + extract):
  1. a real article page: the newest page from that site cited in a published article, else a page a held draft
     could not open (from the drafts' notes history), else the newest item in its news feed;
  2. the site's front page.
It writes reports/reach_test.md (a table to read on GitHub) and reports/reach_test.json (outside the website's folders).
Results: OK = an article page opened with readable text; OPENS = only the front page could be tried, and it opened; THIN = opened but almost no text (often a page built by script);
BLOCKED = did not open. For an official site that did not open, it also says whether the Internet Archive has a copy
(the drafts' fallback can then read it).
"""
import glob
import json
import subprocess
import os
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

import requests

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import source_discovery as sd  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_MD = os.path.join(ROOT, "reports", "reach_test.md")
OUT_JSON = os.path.join(ROOT, "reports", "reach_test.json")
READABLE = 300      # the same minimum the drafts checker uses
WORKERS = 8


def sites():
    """Every approved site once: (name, list kind, tier, domains, feeds)."""
    seen, out = set(), []
    robot = json.load(open(os.path.join(ROOT, "data", "sources.json"), encoding="utf-8"))
    for o in robot["outlets"]:
        key = o["domains"][0]
        if key not in seen:
            seen.add(key)
            out.append((o["name"], "robot + editor" if o["tier"] == "A" else "robot", o["tier"], o["domains"],
                        o.get("feeds", [])))
    editor = json.load(open(os.path.join(ROOT, "data", "draft_sources.json"), encoding="utf-8"))
    shared = set(editor.get("editor_list", []))
    for i, (name, kind, tier, doms, feeds) in enumerate(out):
        if tier == "B" and (name in shared or doms[0] in shared or any(d in shared for d in doms)):
            out[i] = (name, "robot + editor", tier, doms, feeds)
    for o in editor.get("outlets", []):
        key = o["domains"][0]
        if key not in seen:
            seen.add(key)
            out.append((o["name"], "editor", "A" if o.get("kind") != "market data" else "prices", o["domains"], []))
    return out


def cited_pages():
    """The newest cited page for every host, from published articles' sources."""
    best = {}
    for f in glob.glob(os.path.join(ROOT, "content", "posts", "*.md")):
        t = open(f, encoding="utf-8").read()
        if not t.startswith("---"):
            continue
        fm = t.split("\n---", 2)[0]
        d = re.search(r'^date: "?(\d{4}-\d{2}-\d{2})', fm, re.M)
        d = d.group(1) if d else ""
        for u in re.findall(r'^\s+url: "(https?://[^"]+)"', fm, re.M):
            if "web.archive.org" in u:
                continue
            h = sd.host_of(u)
            if d >= best.get(h, ("", ""))[0]:
                best[h] = (d, u)
    return best


def failed_pages():
    """Pages a held draft could not use ("Not used: <url> (the page did not open ..." in the drafts' notes history),
    newest first per host, so the test answers "would that draft pass now?"."""
    try:
        log = subprocess.run(["git", "log", "-p", "--format=", "--", "drafts"], cwd=ROOT, capture_output=True,
                             text=True, timeout=120).stdout
    except Exception:
        return {}
    out = {}
    for m in re.finditer(r"^\+.*?Not used: (https?://\S+) \((?:the page did not open|too little readable text)", log,
                         re.M):
        out.setdefault(sd.host_of(m.group(1)), m.group(1))   # git log lists newest first
    return out


def feed_page(feeds):
    """The newest item link from the site's first feed that answers (feeds are fetched with the checker's headers)."""
    try:
        import feedparser
    except ImportError:
        return ""
    for url in feeds[:2]:
        try:
            r = requests.get(url, headers=getattr(sd, "READER_HEADERS", None), timeout=20)
            items = feedparser.parse(r.content).entries if r.status_code == 200 else []
            for e in items[:3]:
                if e.get("link", "").startswith("http"):
                    return e["link"]
        except Exception:
            continue
    return ""


def try_page(url):
    """OK / THIN / BLOCKED for one page, read exactly as the checker reads it."""
    if not url:
        return "", 0
    try:
        html = sd.fetch_html(url)
    except Exception:
        html = None
    if not html:
        return "BLOCKED", 0
    try:
        text = (sd.extract(html, url) or {}).get("text") or ""
    except Exception:
        text = ""
    return ("OK" if len(text) >= READABLE else "THIN"), len(text)


def archive_has(url):
    try:
        r = requests.get("https://archive.org/wayback/available", params={"url": url}, timeout=20,
                         headers={"User-Agent": "ColdCaseTech reach test (+https://coldcasetech.com/about/)"})
        snap = ((r.json() or {}).get("archived_snapshots") or {}).get("closest") or {}
        return "yes" if snap.get("available") else "no"
    except Exception:
        return "?"


def test(site, cited, failed):
    name, lists, tier, doms, feeds = site
    article, src, newest = "", "", ""
    for d in doms:
        for h, (day, u) in cited.items():
            if (h == d or h.endswith("." + d)) and day >= newest:
                article, src, newest = u, "cited", day
    if not article:
        for d in doms:
            for h, u in failed.items():
                if h == d or h.endswith("." + d):
                    article, src = u, "failed before"
                    break
            if article:
                break
    if not article and feeds:
        article, src = feed_page(feeds), "feed"
    a_res, a_len = try_page(article)
    front = f"https://{doms[0]}/"
    f_res, f_len = try_page(front)
    if a_res:
        verdict = a_res
    else:   # only the front page could be tried: a front page has little article text, so "opened" is all it shows
        verdict = "OPENS" if f_res == "OK" else f_res
    arch = ""
    if verdict in ("BLOCKED", "THIN") and tier == "A":
        arch = archive_has(article or front)
    return {"name": name, "lists": lists, "tier": tier, "domain": doms[0], "verdict": verdict,
            "article": article, "article_from": src, "article_result": a_res, "article_chars": a_len,
            "front_result": f_res, "front_chars": f_len, "archive_copy": arch}


def main():
    cited, failed = cited_pages(), failed_pages()
    all_sites = sites()
    with ThreadPoolExecutor(WORKERS) as pool:
        results = list(pool.map(lambda s: test(s, cited, failed), all_sites))
    now = datetime.now(timezone.utc)
    order = {"BLOCKED": 0, "THIN": 1, "OPENS": 2, "OK": 3}
    results.sort(key=lambda r: (order.get(r["verdict"], 4), r["name"].lower()))
    count = {k: sum(r["verdict"] == k for r in results) for k in order}
    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    json.dump({"tested": now.isoformat(timespec="seconds"), "results": results}, open(OUT_JSON, "w", encoding="utf-8"),
              indent=1, ensure_ascii=False)
    icon = {"OK": "✅ OK", "OPENS": "🟢 OPENS", "THIN": "⚠️ THIN", "BLOCKED": "❌ BLOCKED"}
    lines = [
        "# Reach test: can the checker open each approved source?",
        "",
        f"Tested {now.strftime('%d %b %Y, %H:%M')} UTC from GitHub's servers, exactly as the checker reads pages. "
        f"**{count['OK']} OK · {count['OPENS']} open (front page only) · {count['THIN']} thin · "
        f"{count['BLOCKED']} blocked** out of {len(results)} sites.",
        "",
        "- **✅ OK:** opened with readable text. Safe for your drafts.",
        "- **🟢 OPENS:** the front page opened, but no article page from this site was known to test. Very likely "
        "fine; the first draft citing it is the real test.",
        "- **⚠️ THIN:** opened, but almost no text came through (often a page built by script). Pair it with "
        "another source.",
        "- **❌ BLOCKED:** did not open from GitHub's servers. For official sites, *Archive copy: yes* means the "
        "drafts' Internet Archive fallback can probably still read it.",
        "- *Article* = a real article page: one we cited before, else one a held draft could not open (*failed before*), else the newest in its feed. *Front* = the site's "
        "front page. A site is judged on the article page when there is one.",
        "",
        "| Result | Site | Lists | Article page | Front page | Archive copy |",
        "|---|---|---|---|---|---|",
    ]
    for r in results:
        art = f"{r['article_result']} ({r['article_from']})" if r["article_result"] else "no article known"
        lines.append(f"| {icon[r['verdict']]} | {r['name']} ({r['domain']}) | {r['lists']} | {art} | "
                     f"{r['front_result']} | {r['archive_copy'] or ''} |")
    open(OUT_MD, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print(f"[reach] {count['OK']} OK, {count['OPENS']} open (front only), {count['THIN']} thin, "
          f"{count['BLOCKED']} blocked of {len(results)} sites.")
    for r in results:
        if r["verdict"] in ("BLOCKED", "THIN"):
            print(f"[reach] {r['verdict']}: {r['name']} ({r['domain']}) archive={r['archive_copy']}")


if __name__ == "__main__":
    main()
