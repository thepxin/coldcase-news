"""Daily AI comparison post on Bluesky and Telegram (19 Dec 2026).

Once a day (the first posting run of the UTC day), pick one comparison page from coldcasetech.com/ai/ and post it:
who leads on the people's leaderboard, where each model is stronger, what readers have voted (only once there are 20 or
more votes) and a link to vote. It rotates through the 15 comparison pages (the top six models, two at a time), the one
posted longest ago first; among those, the closest race first.

Everything comes from data/feeds/ai.json (LMArena + Epoch AI) and our own /api/vote. Nothing is estimated: a line is
left out when its number is missing. Log: data/promoted_ai.json. Secrets: the same Bluesky and Telegram ones as
scripts/promote.py. PROMOTE_MODE=dry-run prints the posts without sending them.
"""
import html
import json
import os
import re
import sys
from datetime import datetime, timedelta, timezone

import requests

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import promote  # noqa: E402  (shared Bluesky / Telegram helpers)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FEED = os.path.join(ROOT, "data", "feeds", "ai.json")
LOG = os.path.join(ROOT, "data", "promoted_ai.json")
SITE = promote.SITE
TOPICS = {"coding": "Coding", "math": "Maths", "creative_writing": "Writing", "hard_prompts": "Hard questions",
          "expert": "Expert questions", "instruction_following": "Following instructions"}
REASONS = {"coding": "better at coding", "accuracy": "fewer mistakes", "writing": "writes better", "speed": "faster",
           "price": "cheaper", "open": "open weights", "privacy": "privacy"}
MIN_VOTES = 20   # below this, reader votes are "too few to call" and are not posted


def today():
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def short(m):
    """'GPT-6.3 Astra (Max)' -> 'GPT-6.3 Astra' for the post text (the card and page keep the full name)."""
    n = m.get("label") or m["name"]
    return re.sub(r"\s*\([^)]*\)\s*$", "", n).strip() or n


def full(m):
    return m.get("label") or m["name"]


def tied(a, b):
    if a.get("rank") == b.get("rank"):
        return True
    try:
        return a["lo"] <= b["hi"] and b["lo"] <= a["hi"]
    except (KeyError, TypeError):
        return False


def pairs(models):
    top = models[:6]
    return [(a, b) for i, a in enumerate(top) for j, b in enumerate(top) if i < j]


def leads(a, b):
    """Which topics each model ranks higher on, grouped: ['Ranks higher on coding, maths: GPT-6.3 Astra', ...].
    Topics where both have the same rank are left out. A model that leads on none is not mentioned (no shaming)."""
    won = {a["slug"]: [], b["slug"]: []}
    for key, label in TOPICS.items():
        ra, rb = (a.get("cats") or {}).get(key), (b.get("cats") or {}).get(key)
        if ra and rb and ra != rb:
            won[a["slug"] if ra < rb else b["slug"]].append(label.lower())
    out = []
    for m in (a, b):
        t = won[m["slug"]]
        if t:
            out.append(f"{short(m)} ranks higher on " + (", ".join(t[:-1]) + " and " + t[-1] if len(t) > 1 else t[0]) + ".")
    return out


def reader_line(a, b):
    key = "__".join(sorted([a["slug"], b["slug"]]))
    try:
        r = requests.get(f"{SITE}/api/vote", params={"pair": key}, timeout=20)
        t = r.json() if r.ok else {}
    except Exception:
        return ""
    total = int(t.get("total") or 0)
    if total < MIN_VOTES:
        return ""
    picks = t.get("picks") or {}
    win = a if picks.get(a["slug"], 0) >= picks.get(b["slug"], 0) else b
    if not picks.get(win["slug"]):
        return ""
    pc = round(100 * picks.get(win["slug"], 0) / total)
    rs = {k: v for k, v in ((t.get("reasons") or {}).get(win["slug"]) or {}).items() if k}
    why = f" (top reason: {REASONS.get(max(rs, key=rs.get), '')})" if rs else ""
    return f"Our readers so far: {pc}% pick {short(win)}{why}, {total} votes."


def fresh_models(models, hours=48):
    """Slugs of models named in the title or products of an AI article published in the last `hours`
    (21 Dec 2026: on a launch day, post that model's comparison first). Same whole-name rule as the site's box."""
    import glob
    import yaml
    cut = datetime.now(timezone.utc).timestamp() - hours * 3600
    names = {}
    for m in models:
        names.setdefault(short(m).lower(), m["slug"])
    found = set()
    for f in glob.glob(os.path.join(ROOT, "content", "posts", "*.md")):
        try:
            fm = yaml.safe_load(open(f, encoding="utf-8").read().split("---")[1]) or {}
            when = datetime.fromisoformat(str(fm.get("date", "")).replace("Z", "+00:00"))
            if when.tzinfo is None:
                when = when.replace(tzinfo=timezone.utc)
        except Exception:
            continue
        if when.timestamp() < cut or "AI" not in (fm.get("tags") or []) or fm.get("draft"):
            continue
        hay = " %s | %s " % (fm.get("title", ""), " | ".join(fm.get("products") or []))
        for n in sorted(names, key=len, reverse=True):
            rx = r"(?i)(^|[^\w.])%s($|[^\w.]|\.(\s|$))" % re.escape(n)
            if re.search(rx, hay):
                found.add(names[n])
                hay = re.sub(rx, r"\1 ~ \2", hay)
    return found


def page_card(url):
    """The comparison page must be live; returns its share image (og:image) or ''."""
    r = requests.get(url, timeout=30)
    if r.status_code != 200:
        raise RuntimeError(f"{url} answered {r.status_code}")
    m = re.search(r'<meta property="?og:image"? content="?([^" >]+)', r.text)
    return html.unescape(m.group(1)) if m else ""


def bluesky_text(a, b, ld, readers):
    tie = tied(a, b)
    up, dn = (a, b) if a["rank"] < b["rank"] else (b, a)
    rank = f"People's leaderboard: #{a['rank']} vs #{b['rank']}, " + (
        "too close to call." if tie else f"{short(up)} ahead.")
    tags = "#AI #LLM"
    for parts in ([f"{short(a)} vs {short(b)}: which would you use?", rank, " ".join(ld), readers,
                   "Vote and tell us why ↓", tags],
                  [f"{short(a)} vs {short(b)}: which would you use?", rank, " ".join(ld), readers, "Vote ↓"],
                  [f"{short(a)} vs {short(b)}: which would you use?", rank, readers, "Vote ↓"],
                  [f"{short(a)} vs {short(b)}: which would you use?", rank, "Vote ↓"]):
        text = "\n\n".join(x for x in parts if x)
        if len(text) <= promote.BSKY_LIMIT:
            return text
    return text[:promote.BSKY_LIMIT]


def post_bluesky(sess, text, url, title, desc, card):
    head = {"Authorization": f"Bearer {sess['jwt']}"}
    external = {"uri": url, "title": title[:300], "description": desc[:300]}
    if card:
        try:
            img = requests.get(card, timeout=30)
            if img.ok and len(img.content) <= promote.THUMB_MAX:
                up = requests.post(f"{promote.BSKY}/xrpc/com.atproto.repo.uploadBlob", data=img.content, timeout=60,
                                   headers={**head, "Content-Type": img.headers.get("content-type", "image/png")})
                if up.ok:
                    external["thumb"] = up.json()["blob"]
        except requests.RequestException:
            pass
    record = {"$type": "app.bsky.feed.post", "text": text, "createdAt": promote.iso(promote.now()), "langs": ["en"],
              "embed": {"$type": "app.bsky.embed.external", "external": external}}
    facets = promote.hashtag_facets(text)
    if facets:
        record["facets"] = facets
    r = requests.post(f"{promote.BSKY}/xrpc/com.atproto.repo.createRecord", headers=head, timeout=30,
                      json={"repo": sess["did"], "collection": "app.bsky.feed.post", "record": record})
    if not r.ok:
        return "", f"{r.status_code}: {r.text[:200]}"
    return r.json().get("uri", "posted"), ""


def telegram_text(a, b, ld, readers):
    e = lambda t: html.escape(t, quote=False)
    up = a if a["rank"] < b["rank"] else b
    lines = [f"<b>{e(full(a))} vs {e(full(b))}</b>",
             f"People's leaderboard: #{a['rank']} vs #{b['rank']}, "
             + ("too close to call: their margins of error overlap." if tied(a, b) else f"{e(short(up))} is ahead by more than the margin of error."),
             "\n".join(e(x) for x in ld), e(readers),
             "Which one would you use, and why? Vote on the page: it takes two taps."]
    return "\n\n".join(x for x in lines if x)


def post_telegram(text, url, card):
    token, chat = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip(), os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    button = {"inline_keyboard": [[{"text": "Vote: which would you use?", "url": url}]]}
    r = None
    if card:   # the share image with the text as its caption; if Telegram can't fetch the image, send the text alone
        r = requests.post(f"{promote.TG}/bot{token}/sendPhoto", timeout=60, json={
            "chat_id": chat, "photo": card, "caption": text, "parse_mode": "HTML", "reply_markup": button})
    if r is None or not r.ok:
        r = requests.post(f"{promote.TG}/bot{token}/sendMessage", timeout=60, json={
            "chat_id": chat, "text": text, "parse_mode": "HTML", "reply_markup": button})
    d = r.json() if r.headers.get("content-type", "").startswith("application/json") else {}
    if not (r.ok and d.get("ok")):
        return "", f"{r.status_code}: {d.get('description', r.text[:200])}"
    return str(d["result"]["message_id"]), ""


def main():
    mode = (os.environ.get("PROMOTE_MODE") or "post").strip().lower()
    try:
        feed = json.load(open(FEED, encoding="utf-8"))
    except (OSError, ValueError):
        print("ai-post: no AI data yet; nothing to post.")
        return 0
    models = ((feed.get("arena") or {}).get("models") or []) if feed.get("status") == "ok" else []
    if len(models) < 6:
        print("ai-post: fewer than six models in the data; nothing to post.")
        return 0
    try:
        log = json.load(open(LOG, encoding="utf-8"))
    except (OSError, ValueError):
        log = {"days": {}, "last": {}}
    day = today()
    if day in log["days"] and mode != "dry-run":
        print(f"ai-post: today's comparison already went out ({log['days'][day].get('pair')}).")
        return 0
    want = {"bluesky": bool(os.environ.get("BLUESKY_HANDLE") and os.environ.get("BLUESKY_APP_PASSWORD")),
            "telegram": bool(os.environ.get("TELEGRAM_BOT_TOKEN") and os.environ.get("TELEGRAM_CHAT_ID"))}
    if not any(want.values()) and mode != "dry-run":
        print("ai-post: Bluesky and Telegram are not connected; nothing to do.")
        return 0
    gap = lambda ab: abs(ab[0]["score"] - ab[1]["score"])
    hot = fresh_models(models)
    recent = lambda ab: log["last"].get(f"{ab[0]['slug']}-vs-{ab[1]['slug']}", "")
    # a model in a fresh AI article goes first, unless its pair already went out in the last 3 days
    soon = (datetime.now(timezone.utc) - timedelta(days=3)).strftime("%Y-%m-%d")
    boost = lambda ab: 0 if (ab[0]["slug"] in hot or ab[1]["slug"] in hot) and recent(ab) < soon else 1
    cand = sorted(pairs(models), key=lambda ab: (boost(ab), recent(ab), gap(ab)))
    if hot:
        print(f"ai-post: fresh article names {', '.join(sorted(hot))}")
    a, b = cand[0]
    path = f"{a['slug']}-vs-{b['slug']}"
    url = f"{SITE}/ai/{path}/"
    try:
        card = page_card(url)
    except Exception as e:
        print(f"ai-post: the page isn't live yet ({e}); trying again on the next run.")
        return 0
    ld, readers = leads(a, b), reader_line(a, b)
    title = f"{full(a)} vs {full(b)}"
    desc = "The people's leaderboard, coding and maths ranks, open or closed, and which one readers pick. Vote in two taps."
    bs, tg = bluesky_text(a, b, ld, readers), telegram_text(a, b, ld, readers)
    if mode == "dry-run":
        print(f"ai-post (dry run): {url}\ncard: {card}\n--- Bluesky ({len(bs)} chars) ---\n{bs}\n--- Telegram ---\n{tg}")
        return 0
    entry = {"pair": path}
    if want["bluesky"]:
        sess, why = promote.bluesky_login()
        ref, err = post_bluesky(sess, bs, url, title, desc, card) if sess else ("", why)
        entry["bluesky"] = ref or f"failed: {err}"
        print(f"ai-post: Bluesky {'posted' if ref else 'FAILED: ' + err}")
    if want["telegram"]:
        ref, err = post_telegram(tg, url, card)
        entry["telegram"] = ref or f"failed: {err}"
        print(f"ai-post: Telegram {'posted' if ref else 'FAILED: ' + err}")
    log["days"][day] = entry
    log["last"][path] = day
    log["days"] = dict(sorted(log["days"].items())[-60:])   # keep two months of history
    with open(LOG, "w", encoding="utf-8") as f:
        json.dump(log, f, indent=1, ensure_ascii=False)
        f.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
