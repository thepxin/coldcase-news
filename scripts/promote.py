"""Promote each new article on Bluesky, Telegram, the Facebook Page and Instagram, automatically, through their official APIs.

For every article published in the last MAX_AGE_HOURS that is not yet in data/promoted.json:
  Bluesky   a post with the fact-checked hook (and the verdict or due date), plus a link card showing the article's
            ColdCaseTech share image, title and summary. 300-character limit.
  Telegram  a photo post in your channel: the share image, the headline, the hook, and a "Read the full story" button.
  Facebook  a link post on the ColdCaseTech Page: the hook and status, with the article's link preview.
  Instagram a photo post: the site's 4:5 Instagram image (JPEG) and the article's ready-made Instagram caption.
A REEL FOR EVERY ARTICLE ("The Verdict", made by scripts/reel.py): each article with a video goes out as an Instagram
Reel, a YouTube Short and a Facebook Reel. On Instagram and Facebook the Reel takes the place of the photo post (the
photo is used only when an article has no video). Reels are spaced out: one per platform per run, at least
META_MIN_GAP_HOURS apart on Instagram and Facebook, and at most YT_REELS_PER_DAY a day on YouTube (its upload quota).
The queue: verdicts first, then open cases, then reports; the editor's articles first; then the newest.
All of it uses only text that already passed the fact-check (the article's hook, headline and summary).

Each platform turns on when its secrets exist and stays off otherwise:
  Bluesky:  BLUESKY_HANDLE (e.g. coldcasetech.bsky.social) and BLUESKY_APP_PASSWORD (Settings > App passwords)
  Telegram: TELEGRAM_BOT_TOKEN (from @BotFather) and TELEGRAM_CHAT_ID (e.g. @coldcasetech; the bot must be a channel admin)
  Facebook: META_PAGE_TOKEN (a Page access token that never expires) and META_PAGE_ID
  Instagram: META_PAGE_TOKEN and META_IG_USER_ID (the Instagram professional account linked to that Page)
  YouTube:  YT_CLIENT_ID, YT_CLIENT_SECRET and YT_REFRESH_TOKEN (the daily Short)

Modes (env PROMOTE_MODE): post (default) | dry-run (show what would be posted) | skip-existing (mark current articles as
done without posting, e.g. on the first run). Nothing is ever posted twice: data/promoted.json records each post.
"""
import html
import json
import os
import re
import sys
import time
from datetime import datetime, timedelta, timezone

import requests
import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import social  # noqa: E402

SITE = os.environ.get("SITE_BASE", "https://coldcasetech.com").rstrip("/")
BSKY = os.environ.get("BSKY_BASE", "https://bsky.social").rstrip("/")
TG = os.environ.get("TELEGRAM_BASE", "https://api.telegram.org").rstrip("/")
META = os.environ.get("META_GRAPH_BASE", "https://graph.facebook.com/v27.0").rstrip("/")
IG_WAIT_SECONDS = int(os.environ.get("IG_WAIT_SECONDS", "120"))   # Instagram needs a moment to fetch the image
REEL_WAIT_SECONDS = int(os.environ.get("REEL_WAIT_SECONDS", "420"))   # and longer to process a video
RUPLOAD = os.environ.get("META_RUPLOAD_BASE", "https://rupload.facebook.com/video-upload/v27.0").rstrip("/")
YT_REELS_PER_DAY = int(os.environ.get("YT_REELS_PER_DAY", "5"))   # YouTube's default quota allows about 6 uploads a day
REELS_DIR = "static/reels"   # made by scripts/reel.py in the daily run; served at <site>/reels/<article>.mp4
# Go gently on Facebook and Instagram (new accounts get security checks when they post in bursts):
META_MAX_PER_RUN = int(os.environ.get("META_MAX_PER_RUN", "1"))        # posts per platform per run
META_MIN_GAP_HOURS = float(os.environ.get("META_MIN_GAP_HOURS", "3"))  # hours between posts on each platform
META_CHANNELS = ("facebook", "instagram")
IG_REEL_RETRY_PAUSE = int(os.environ.get("IG_REEL_RETRY_PAUSE", "60"))  # seconds before sending a video Instagram rejected once
ALARM_AFTER = int(os.environ.get("PROMOTE_ALARM_AFTER", "3"))  # mark the run as failed only after this many failed runs in a row
# Problems only Xin can fix (a key, a login, a permission): these mark the run as failed straight away.
NEEDS_YOU = ("page key", "permission is missing", "confirm your account", "login", "app password", "secret")
LOG = "data/promoted.json"
POSTS = "content/posts"
MAX_AGE_HOURS = int(os.environ.get("PROMOTE_MAX_AGE_HOURS", "48"))
MAX_PER_RUN = 3
WAIT_FOR_SITE_MIN = int(os.environ.get("PROMOTE_WAIT_MINUTES", "15"))
POLL = int(os.environ.get("PROMOTE_POLL_SECONDS", "30"))
BSKY_LIMIT = 300
THUMB_MAX = 950_000   # Bluesky rejects link-card images over ~1 MB
TG_CAPTION = 1024


def now():
    return datetime.now(timezone.utc)


def iso(dt):
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")


def load_log():
    try:
        with open(LOG, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def save_log(log):
    os.makedirs("data", exist_ok=True)
    with open(LOG, "w", encoding="utf-8") as f:
        json.dump(log, f, indent=1, ensure_ascii=False, sort_keys=True)
        f.write("\n")


def recent_articles():
    """Articles from this checkout published in the last MAX_AGE_HOURS that have a share kit, oldest first."""
    out, cut = [], now() - timedelta(hours=MAX_AGE_HOURS)
    for name in sorted(os.listdir(POSTS)) if os.path.isdir(POSTS) else []:
        if not name.endswith(".md"):
            continue
        text = open(os.path.join(POSTS, name), encoding="utf-8").read()
        if not text.startswith("---\n"):
            continue
        try:
            fm = yaml.safe_load(text[4:].split("\n---\n", 1)[0]) or {}
        except yaml.YAMLError:
            continue
        try:
            date = datetime.strptime(str(fm.get("date", ""))[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)
        except ValueError:
            continue
        if date > cut and fm.get("social"):
            out.append({"slug": name[:-3], "fm": fm, "date": date, "body": text[4:].split("\n---\n", 1)[-1]})
    return sorted(out, key=lambda a: a["date"])


def site_cards(expect):
    """{slug: share-kit item} from the site ("card" 16:9 PNG, "image" 4:5 Instagram JPEG, "caption"),
    waiting (up to WAIT_FOR_SITE_MIN) until the new articles are listed."""
    deadline = time.time() + WAIT_FOR_SITE_MIN * 60
    while True:
        try:
            r = requests.get(f"{SITE}/share/index.json", params={"t": int(time.time())}, timeout=30)
            cards = {i["slug"]: i for i in r.json().get("items", [])} if r.ok else {}
        except (requests.RequestException, ValueError):
            cards = {}
        missing = sorted(set(expect) - set(cards))
        if not missing or time.time() > deadline:
            if missing:
                print(f"The site does not list these yet (still rebuilding?): {', '.join(missing)}. Next run.")
            return cards
        print(f"Waiting for the site to rebuild ({len(missing)} article(s) not listed yet)...")
        time.sleep(POLL)


def pieces(a):
    fm, s = a["fm"], a["fm"]["social"]
    status = social._status_line(fm.get("status", ""), fm.get("verdict", ""), fm.get("due", ""))
    field = next((t for t in fm.get("tags", []) if str(t).lower() != "tech"), "")
    # Hashtags that name the story (#Waymo #NHTSA). New articles carry them; older ones get them worked out here.
    names = s.get("tags")
    if not isinstance(names, list):
        names = social.story_tags(fm.get("title", ""), a.get("body", ""), skip=social.outlet_words(fm.get("sources")))
    return {"title": fm.get("title", ""), "hook": (s.get("hook") or fm.get("description") or "").strip(),
            "summary": (fm.get("description") or "").strip(), "status": status, "field": field,
            "names": [str(t) for t in names], "field_tag": social.field_tag_for(str(field)) if field else "Tech",
            "instagram": (s.get("instagram") or "").strip(), "url": f"{SITE}/posts/{a['slug']}/"}


# ---------------- Bluesky ----------------
def bluesky_text(p):
    tag_line = social.tag_line(p["names"], p["field_tag"], 2)   # e.g. "#Waymo #NHTSA"
    for parts in ([p["hook"], p["status"], tag_line], [p["hook"], p["status"]], [p["hook"]]):
        text = "\n\n".join(x for x in parts if x)
        if len(text) <= BSKY_LIMIT:
            return text
    return social._trim(p["hook"], BSKY_LIMIT)


def hashtag_facets(text):
    """Make #tags clickable: Bluesky needs their byte positions."""
    facets, b = [], text.encode("utf-8")
    for m in re.finditer(r"(?<!\w)#([A-Za-z][A-Za-z0-9]*)", text):
        start = len(text[:m.start()].encode("utf-8"))
        end = start + len(m.group(0).encode("utf-8"))
        if b[start:end].decode("utf-8") == m.group(0):
            facets.append({"index": {"byteStart": start, "byteEnd": end},
                           "features": [{"$type": "app.bsky.richtext.facet#tag", "tag": m.group(1)}]})
    return facets


def bluesky_login():
    handle, pw = os.environ.get("BLUESKY_HANDLE", "").strip(), os.environ.get("BLUESKY_APP_PASSWORD", "").strip()
    if not (handle and pw):
        return None, "not connected (no BLUESKY_HANDLE / BLUESKY_APP_PASSWORD secrets)"
    r = requests.post(f"{BSKY}/xrpc/com.atproto.server.createSession", json={"identifier": handle.lstrip("@"), "password": pw},
                      timeout=30)
    if not r.ok:
        return None, f"login failed ({r.status_code}: {r.text[:160]}). Check the handle and the app password."
    d = r.json()
    return {"did": d["did"], "jwt": d["accessJwt"]}, ""


def bluesky_post(sess, p, card_url):
    head = {"Authorization": f"Bearer {sess['jwt']}"}
    external = {"uri": p["url"], "title": p["title"][:300], "description": p["summary"][:300]}
    if card_url:
        try:
            img = requests.get(card_url, timeout=30)
            if img.ok and len(img.content) <= THUMB_MAX:
                up = requests.post(f"{BSKY}/xrpc/com.atproto.repo.uploadBlob", data=img.content, timeout=60,
                                   headers={**head, "Content-Type": img.headers.get("content-type", "image/png")})
                if up.ok:
                    external["thumb"] = up.json()["blob"]
        except requests.RequestException:
            pass   # the post still goes out, just without the picture on the link card
    text = bluesky_text(p)
    record = {"$type": "app.bsky.feed.post", "text": text, "createdAt": iso(now()), "langs": ["en"],
              "embed": {"$type": "app.bsky.embed.external", "external": external}}
    facets = hashtag_facets(text)
    if facets:
        record["facets"] = facets
    r = requests.post(f"{BSKY}/xrpc/com.atproto.repo.createRecord", headers=head, timeout=30,
                      json={"repo": sess["did"], "collection": "app.bsky.feed.post", "record": record})
    if not r.ok:
        return "", f"{r.status_code}: {r.text[:200]}"
    return r.json().get("uri", "posted"), ""


# ---------------- Telegram ----------------
def telegram_caption(p):
    e = lambda t: html.escape(t, quote=False)
    parts = [f"<b>{e(p['title'])}</b>", e(p["hook"]) if p["hook"] != p["title"] else "", e(p["status"]),
             "Every line links to its source.", social.tag_line(p["names"], p["field_tag"], 3)]
    plain = lambda t: len(re.sub(r"<[^>]+>", "", html.unescape(t)))
    for keep in (parts, parts[:-1], parts[:1]):   # too long for a photo caption: drop the hashtags, then the rest
        text = "\n\n".join(x for x in keep if x)
        if plain(text) <= TG_CAPTION:
            break
    return text


def telegram_post(p, card_url):
    token, chat = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip(), os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    button = {"inline_keyboard": [[{"text": "Read the full story", "url": p["url"]}]]}
    if card_url:
        r = requests.post(f"{TG}/bot{token}/sendPhoto", timeout=60, json={
            "chat_id": chat, "photo": card_url, "caption": telegram_caption(p), "parse_mode": "HTML", "reply_markup": button})
    else:
        r = requests.post(f"{TG}/bot{token}/sendMessage", timeout=60, json={
            "chat_id": chat, "text": telegram_caption(p) + f"\n\n{html.escape(p['url'])}", "parse_mode": "HTML",
            "reply_markup": button})
    d = r.json() if r.headers.get("content-type", "").startswith("application/json") else {}
    if card_url and not (r.ok and d.get("ok")) and "url" in str(d.get("description", "")).lower():
        # Telegram could not download the picture from our site (seen right after an article went live). Download it
        # here and upload it to Telegram directly instead.
        try:
            img = requests.get(card_url, timeout=30)
            img.raise_for_status()
            r = requests.post(f"{TG}/bot{token}/sendPhoto", timeout=60,
                              data={"chat_id": chat, "caption": telegram_caption(p), "parse_mode": "HTML",
                                    "reply_markup": json.dumps(button)},
                              files={"photo": ("coldcasetech.png", img.content, img.headers.get("content-type", "image/png"))})
            d = r.json() if r.headers.get("content-type", "").startswith("application/json") else {}
        except Exception as e:
            return "", f"Telegram couldn't fetch the picture, and uploading it ourselves failed too ({e})"
    if not (r.ok and d.get("ok")):
        return "", f"{r.status_code}: {d.get('description', r.text[:200])}"
    return str(d["result"]["message_id"]), ""


# ---------------- Facebook Page and Instagram (Meta Graph API) ----------------
def meta_error(r):
    try:
        e = r.json().get("error", {})
    except ValueError:
        return f"{r.status_code}: {r.text[:200]}"
    msg = f"{r.status_code}: {e.get('message', r.text[:200])}"
    if "cannot call api for app" in str(e.get("message", "")).lower():
        msg = msg.split(" (")[0] + (" (Meta wants you to confirm your account: log in at developers.facebook.com and"
                                    " complete the check, e.g. verify email and phone. Then check the Page key is still valid)")
    elif e.get("code") == 190:
        msg += " (the Page key is invalid or expired: make a new one and update the META_PAGE_TOKEN secret)"
    elif e.get("code") in (10, 200) or "permission" in str(e.get("message", "")).lower():
        msg += " (a permission is missing: check the app's permissions and make the Page key again)"
    return msg


def needs_you(err):
    """True when the problem can't fix itself (an expired key, a missing permission, a failed login)."""
    low = (err or "").lower()
    return any(w in low for w in NEEDS_YOU)


def note_failure(entry, key, err):
    """Count failed runs in a row for one post (kept under "fails", so nothing mistakes it for a post).
    Returns True when the run should be marked as failed: the problem needs Xin, or it has failed ALARM_AFTER runs
    in a row. A one-off hiccup that the next run retries stays a note in the log, not a red run and an email."""
    fails = entry.setdefault("fails", {})
    fails[key] = int(fails.get(key, 0) or 0) + 1
    return needs_you(err) or fails[key] >= ALARM_AFTER


def note_success(entry, key):
    fails = entry.get("fails") or {}
    fails.pop(key, None)
    if not fails:
        entry.pop("fails", None)


def facebook_text(p, link_line="Every line links to its source."):
    tags = social.tag_line(p["names"], p["field_tag"], 3)
    return "\n\n".join(x for x in [p["hook"], p["status"], link_line, tags] if x)


def facebook_post(p, card_url=""):
    """A picture post with the link in the first comment: Meta is testing a limit of 2 link posts a month for Pages
    without paid verification (links in comments are not limited), and picture posts reach more people anyway.
    No picture -> the old link post. If the comment can't be added, the link goes into the post's text instead,
    so a post never goes out without its link (and is never posted twice)."""
    page, token = os.environ["META_PAGE_ID"].strip(), os.environ["META_PAGE_TOKEN"].strip()
    if not card_url:
        r = requests.post(f"{META}/{page}/feed", timeout=60, data={
            "message": facebook_text(p), "link": p["url"], "access_token": token})
        if not r.ok:
            return "", meta_error(r)
        return r.json().get("id", "posted"), ""
    r = requests.post(f"{META}/{page}/photos", timeout=90, data={
        "url": card_url, "caption": facebook_text(p, "Every line sourced: link in the first comment."),
        "access_token": token})
    if not r.ok:
        return "", meta_error(r)
    d = r.json()
    post = d.get("post_id") or f"{page}_{d.get('id', '')}"
    c = requests.post(f"{META}/{post}/comments", timeout=60, data={
        "message": f"Every line, with its source: {p['url']}", "access_token": token})
    if c.ok:
        return post, ""
    print(f"  facebook: couldn't add the link as a comment ({meta_error(c)}); putting it in the post's text instead."
          " To use comments, the Page key needs the pages_manage_engagement permission.")
    e = requests.post(f"{META}/{post}", timeout=60, data={
        "message": facebook_text(p, f"Every line sourced: {p['url']}"), "access_token": token})
    if not e.ok:
        print(f"  facebook: couldn't add the link to the text either ({meta_error(e)}). The post is up without its link.")
    return post, ""


def instagram_caption(p, item):
    cap = (p["instagram"] or item.get("caption") or "").strip()
    lines = cap.split("\n")
    if lines and lines[-1].startswith("#coldcasetech") and p["names"]:   # captions written before story hashtags existed
        lines[-1] = social.tag_line(p["names"], p["field_tag"], 5, brand=True, lower=True)
        cap = "\n".join(lines)
    return cap[:2200]


def ig_wait(container, token, limit, what):
    """Instagram downloads and checks the media before it can be published. Returns "" when ready, else the problem."""
    deadline = time.time() + limit
    while True:
        s = requests.get(f"{META}/{container}", timeout=30, params={"fields": "status_code", "access_token": token})
        code = (s.json().get("status_code") if s.ok else "") or ""
        if code == "FINISHED":
            return ""
        if code in ("ERROR", "EXPIRED") or time.time() > deadline:
            return f"Instagram checking the {what}: status {code or 'unknown'}"
        time.sleep(5 if what == "image" else 10)


IG_PUBLISH_WAITS = (20, 40, 60)   # seconds between tries when Instagram says the media "is not ready" (error 9007)


def ig_not_ready(r):
    """Meta's error 9007 ("Media ID is not available" / "not ready for publishing"): wait and try again."""
    try:
        e = r.json().get("error", {})
    except ValueError:
        return False
    return e.get("code") == 9007 or e.get("error_subcode") == 2207027 or "not available" in str(e.get("message", "")).lower()


def ig_publish(ig, container, token, waits=IG_PUBLISH_WAITS):
    """Publish a checked container. Instagram sometimes says "not ready" for a short while even after the check
    said FINISHED; Meta's advice is to wait a moment and try again. A failed try publishes nothing, so this
    never posts twice."""
    for pause in (0, *waits):
        if pause:
            time.sleep(pause)
        r = requests.post(f"{META}/{ig}/media_publish", timeout=90, data={"creation_id": container, "access_token": token})
        if r.ok:
            return r.json().get("id", "posted"), ""
        if not ig_not_ready(r):
            break
    return "", "publish: " + meta_error(r)


def reel_caption(p):
    """The daily Reel's caption: line 1 the hook, line 2 the verdict or status, line 3 where the receipts are."""
    tags = social.tag_line(p["names"], p["field_tag"], 5, brand=True, lower=True)
    return "\n\n".join(x for x in [p["hook"], p["status"], "Full case, every source: link in bio.",
                                     "ColdCaseTech · An independent record of technology's promises", tags] if x)[:2200]


def instagram_reel(p, item, slug, ig, token):
    """The article's short video as a Reel. Returns (ref, error, fall_back_to_picture)."""
    url = f"{SITE}/reels/{slug}.mp4"
    try:
        h = requests.head(url, timeout=30, allow_redirects=True)
        live = h.ok and "video" in h.headers.get("content-type", "video")
    except requests.RequestException:
        live = False
    if not live:   # the site is still deploying: try again on the next run rather than post the picture
        return "", "the Reel video isn't on the site yet; it will be tried again next run", False
    r = requests.post(f"{META}/{ig}/media", timeout=90, data={
        "media_type": "REELS", "video_url": url, "caption": reel_caption(p),
        "share_to_feed": "true", "access_token": token})
    if not r.ok:
        return "", "Reel step 1 (send video): " + meta_error(r), True
    container = r.json()["id"]
    problem = ig_wait(container, token, REEL_WAIT_SECONDS, "video")
    if problem.endswith("status ERROR"):
        # Instagram's own check sometimes fails once on a video it accepts the next time (Facebook took the same
        # file). Send it once more as a fresh upload. Nothing was published, so this can't post twice.
        print(f"  instagram: Instagram's video check said ERROR; sending the video once more in {IG_REEL_RETRY_PAUSE} s.")
        time.sleep(IG_REEL_RETRY_PAUSE)
        r = requests.post(f"{META}/{ig}/media", timeout=90, data={
            "media_type": "REELS", "video_url": url, "caption": reel_caption(p),
            "share_to_feed": "true", "access_token": token})
        if not r.ok:
            return "", "Reel step 1, second try (send video): " + meta_error(r), True
        container = r.json()["id"]
        problem = ig_wait(container, token, REEL_WAIT_SECONDS, "video")
        if problem:
            problem += " (twice)"
    if problem:
        return "", "Reel step 2: " + problem, True
    ref, err = ig_publish(ig, container, token)
    return ref, ("Reel step 3: " + err if err else ""), bool(err)


def instagram_post(p, item, slug=""):
    image = item.get("image", "")
    if not instagram_caption(p, item):
        return "", "this article has no Instagram caption"
    ig, token = os.environ["META_IG_USER_ID"].strip(), os.environ["META_PAGE_TOKEN"].strip()
    if not image:
        return "", "the site has no Instagram image for this article"
    r = requests.post(f"{META}/{ig}/media", timeout=90,
                      data={"image_url": image, "caption": instagram_caption(p, item), "access_token": token})
    if not r.ok:
        return "", "step 1 (send image): " + meta_error(r)
    container = r.json()["id"]
    problem = ig_wait(container, token, IG_WAIT_SECONDS, "image")
    if problem:
        return "", "step 2 (" + problem + ")"
    ref, err = ig_publish(ig, container, token)
    return ref, ("step 3 (" + err + ")" if err else "")


# ---------------- YouTube Shorts (the article's Reel video) ----------------
def youtube_token():
    """A short-lived access key from the long-lived one saved in GitHub secrets. Returns (key, problem)."""
    r = requests.post("https://oauth2.googleapis.com/token", timeout=30, data={
        "client_id": os.environ["YT_CLIENT_ID"].strip(), "client_secret": os.environ["YT_CLIENT_SECRET"].strip(),
        "refresh_token": os.environ["YT_REFRESH_TOKEN"].strip(), "grant_type": "refresh_token"})
    if r.ok and r.json().get("access_token"):
        return r.json()["access_token"], ""
    why = f"{r.status_code}: {r.text[:160]}"
    if "invalid_grant" in r.text:
        why += (" (the YouTube key has expired or was withdrawn: is the app set to 'In production'? Make a new key in"
                " the OAuth Playground and update YT_REFRESH_TOKEN)")
    return "", "YouTube login failed " + why


def youtube_meta(p):
    clean = lambda t: re.sub(r"[<>]", "", t or "").strip()
    title = clean(p["title"])
    if len(title) > 100 - len(" #Shorts"):
        title = title[:100 - len(" #Shorts") - 1].rsplit(" ", 1)[0] + "…"
    desc = "\n\n".join(x for x in [
        clean(p["hook"]), clean(p["status"]), "Follow for the next verdict.", f"Every line sourced: {p['url']}",
        "ColdCaseTech, an independent record of technology's promises. Music: original, made by ColdCaseTech.",
        "#Shorts " + " ".join("#" + re.sub(r"\W", "", n) for n in p["names"][:3] if re.sub(r"\W", "", n))] if x)
    return {"snippet": {"title": title + " #Shorts", "description": desc[:4900], "categoryId": "28",
                        "tags": [n for n in p["names"][:8]] + ["tech news"], "defaultLanguage": "en",
                        "defaultAudioLanguage": "en"},
            "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False, "containsSyntheticMedia": False,
                       "embeddable": True}}


def youtube_post(p, slug, token):
    path = os.path.join(REELS_DIR, f"{slug}.mp4")
    data = open(path, "rb").read()
    head = {"Authorization": f"Bearer {token}"}
    r = requests.post("https://www.googleapis.com/upload/youtube/v3/videos", timeout=60,
                      params={"uploadType": "resumable", "part": "snippet,status"}, json=youtube_meta(p),
                      headers={**head, "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(len(data))})
    if not r.ok or not r.headers.get("Location"):
        why = f"{r.status_code}: {r.text[:200]}"
        if "quotaExceeded" in r.text or "uploadLimitExceeded" in r.text:
            why += " (YouTube's daily upload limit; it will go out tomorrow)"
        return "", "YouTube step 1 (start upload): " + why
    u = requests.put(r.headers["Location"], data=data, timeout=300, headers={**head, "Content-Type": "video/mp4"})
    if not u.ok:
        return "", f"YouTube step 2 (send video): {u.status_code}: {u.text[:200]}"
    vid = (u.json() or {}).get("id", "")
    return (f"https://youtu.be/{vid}" if vid else "posted"), ""


# ---------------- Facebook Reels ----------------
def facebook_reel(p, slug):
    """The day's Reel on the Facebook Page (Graph API video_reels: start, upload from the site's URL, publish),
    then the link as the first comment."""
    page, token = os.environ["META_PAGE_ID"].strip(), os.environ["META_PAGE_TOKEN"].strip()
    url = f"{SITE}/reels/{slug}.mp4"
    r = requests.post(f"{META}/{page}/video_reels", timeout=60, data={"upload_phase": "start", "access_token": token})
    if not r.ok or not r.json().get("video_id"):
        return "", "Facebook Reel step 1 (start): " + meta_error(r)
    vid = r.json()["video_id"]
    up = requests.post(f"{RUPLOAD}/{vid}", timeout=120, headers={"Authorization": f"OAuth {token}", "file_url": url})
    if not up.ok:
        return "", "Facebook Reel step 2 (send video): " + meta_error(up)
    tags = social.tag_line(p["names"], p["field_tag"], 3)
    text = "\n\n".join(x for x in [p["hook"], p["status"], "Every line sourced: link in the first comment.", tags] if x)
    fin = requests.post(f"{META}/{page}/video_reels", timeout=90, data={
        "upload_phase": "finish", "video_id": vid, "video_state": "PUBLISHED", "description": text, "access_token": token})
    if not fin.ok:
        return "", "Facebook Reel step 3 (publish): " + meta_error(fin)
    c = requests.post(f"{META}/{vid}/comments", timeout=60, data={
        "message": f"Every line, with its source: {p['url']}", "access_token": token})
    if not c.ok:
        print(f"  facebook reel: posted, but the link comment failed ({meta_error(c)}).")
    return vid, ""


def is_case(a):
    """An open case or a verdict (status open or closed). News reports are not cases. (15 Dec 2026: YouTube Shorts
    carry cases only, the format that is most representative of the site.)"""
    return a["fm"].get("status") in ("open", "closed")


def reel_rank(a):
    """Which article makes the day's Reel: a verdict first, then an open case, then a news report; the editor's
    articles before AI-written ones; then the newest."""
    fm = a["fm"]
    kind = 0 if fm.get("verdict") and fm.get("status") not in ("open", "report") else 1 if fm.get("status") == "open" else 2
    return (kind, 0 if fm.get("origin") == "editor" else 1, -a["date"].timestamp())


def has_reel(slug):
    """The article has a Reel video (then Instagram and Facebook wait for the Reel instead of a photo post)."""
    return os.path.exists(os.path.join(REELS_DIR, f"{slug}.mp4"))


def reel_ready(slug):
    """The video is made with the current, mellow score (scripts/reel.py writes "coldcase-score-<n>" into each
    video; version 1 had no mark). An older video waits: the next daily run makes it again with the new music."""
    try:
        with open(os.path.join(REELS_DIR, f"{slug}.mp4"), "rb") as f:
            m = re.search(rb"coldcase-score-(\d+)", f.read())
    except OSError:
        return False
    return bool(m) and int(m.group(1)) >= 2


def reels_for_articles(log, articles, on, yt_token, tries, last, mode="post"):
    """Posts the next article's Reel on each platform: one per platform per run. Instagram and Facebook share the
    spacing of the photo posts (tries / last); YouTube is limited to YT_REELS_PER_DAY. Returns failures."""
    chans = [c for c in ("instagram", "facebook", "youtube") if c in on]
    queue = sorted([a for a in articles if reel_ready(a["slug"])], key=reel_rank)
    if not chans or not queue:
        return 0
    today = now().strftime("%Y-%m-%d")
    yt_today = log.setdefault("_reel_count", {}).get(today, 0)
    failed = 0
    for ch in chans:
        if ch in tries and tries[ch] >= META_MAX_PER_RUN:
            continue   # this platform already posted this run, or posted too recently
        if ch == "youtube" and yt_today >= YT_REELS_PER_DAY:
            print(f"  youtube: {YT_REELS_PER_DAY} Shorts today already (the daily upload quota); the rest go out tomorrow.")
            continue
        def wanted(x):
            e = log.get(x["slug"], {})
            if e.get(ch + "_reel"):
                return False
            if ch == "youtube":   # cases only: open cases and verdicts, never news reports (15 Dec 2026)
                return is_case(x) and not str(e.get("youtube", "")).startswith("https://youtu.be")
            return True   # even after a photo post: photos reach followers, Reels reach new people
        a = next((x for x in queue if wanted(x)), None)
        if not a:
            continue
        p, slug = pieces(a), a["slug"]
        if mode == "dry-run":
            print(f"Reel -> {ch}: {slug}")
            continue
        try:
            if ch == "instagram":
                ref, err, _ = instagram_reel(p, {}, slug, os.environ["META_IG_USER_ID"].strip(), os.environ["META_PAGE_TOKEN"].strip())
            elif ch == "youtube":
                ref, err = youtube_post(p, slug, yt_token) if yt_token else ("", "no YouTube login")
            else:
                ref, err = facebook_reel(p, slug)
        except requests.RequestException as e:
            ref, err = "", f"network problem: {str(e)[:160]}"
        entry = log.setdefault(slug, {})
        if ref:
            note_success(entry, ch + "_reel")
            entry[ch + "_reel"] = ref
            if ch in tries:
                entry.setdefault(ch, ref)   # the Reel is this article's post on Instagram / Facebook
                tries[ch] += 1
                last[ch] = iso(now())
            else:
                yt_today += 1
                log["_reel_count"] = {today: yt_today}
            entry["at"] = iso(now())
            print(f"  {ch}: REEL POSTED {slug}")
        else:
            alarm = note_failure(entry, ch + "_reel", err)
            failed += 1 if alarm else 0
            if ch in tries:
                tries[ch] += 1   # don't follow a failed upload with another post in the same run
            n = entry["fails"][ch + "_reel"]
            print(f"  {ch}: Reel NOT posted {slug} ({err}). It will be tried again next run"
                  + (f" (failed {n} runs in a row: please look)." if alarm and not needs_you(err) else
                     " (this one needs you)." if alarm else f" (try {n}; not an alarm yet)."))
        save_log(log)
    return failed


def main():
    mode = (os.environ.get("PROMOTE_MODE") or "post").strip().lower()
    meta = bool(os.environ.get("META_PAGE_TOKEN", "").strip())
    want = {"bluesky": bool(os.environ.get("BLUESKY_HANDLE") and os.environ.get("BLUESKY_APP_PASSWORD")),
            "telegram": bool(os.environ.get("TELEGRAM_BOT_TOKEN") and os.environ.get("TELEGRAM_CHAT_ID")),
            "facebook": meta and bool(os.environ.get("META_PAGE_ID", "").strip()),
            "instagram": False,   # off: the Instagram account was disabled by Meta on 15 Dec 2026
            "youtube": all(os.environ.get(k, "").strip() for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN"))}
    on = [k for k, v in want.items() if v]
    if not on and mode != "dry-run":
        print("No platform is connected yet (no secrets). Nothing to do.")
        return 0
    log = load_log()
    articles = recent_articles()
    # YouTube gets each article as a Short (reels_for_articles), never a photo post.
    per_article = [c for c in (on or [k for k in want]) if c != "youtube"]
    # (on Instagram and Facebook an article with a video goes out as a Reel, below, so it doesn't wait here)
    todo = [a for a in articles if any(not log.get(a["slug"], {}).get(ch) for ch in per_article
                                       if not (ch in META_CHANNELS and has_reel(a["slug"])))]
    print(f"Connected: {', '.join(on) or 'none'}. {len(articles)} recent article(s); {len(todo)} still to share.")
    if mode == "skip-existing":
        for a in todo:
            for ch in on:
                log.setdefault(a["slug"], {}).setdefault(ch, "skipped")
            print(f"  marked as done without posting: {a['slug']}")
        save_log(log)
        return 0
    cards = site_cards([a["slug"] for a in todo]) if todo else {}
    if mode == "dry-run":
        if "youtube" in on:   # test the YouTube key without uploading anything
            yt_token, why = youtube_token()
            print("YouTube login: OK (the saved key works; nothing was uploaded)" if yt_token else "YouTube login: FAILED. " + why)
        reels_for_articles(log, articles, on, "", {c: 0 for c in META_CHANNELS}, {}, mode="dry-run")
        for a in todo[:MAX_PER_RUN]:
            p, item = pieces(a), cards.get(a["slug"], {})
            print(f"\n--- {a['slug']}\ncard: {item.get('card', '(not listed yet)')}\n"
                  f"BLUESKY ({len(bluesky_text(p))}/{BSKY_LIMIT}):\n{bluesky_text(p)}\n[link card: {p['url']}]\n"
                  f"TELEGRAM:\n{telegram_caption(p)}\n[button: Read the full story -> {p['url']}]\n"
                  f"FACEBOOK:\n{facebook_text(p)}\n[link preview: {p['url']}]\n"
                  f"INSTAGRAM (image: {item.get('image', '(none yet)')}):\n{instagram_caption(p, item)}")
        return 0
    sess, why = (bluesky_login() if "bluesky" in on else (None, ""))
    failed = 0
    if "bluesky" in on and not sess:
        print("Bluesky: " + why)
        on.remove("bluesky")
        failed += 1
    yt_token = ""
    if "youtube" in on:
        yt_token, why = youtube_token()
        if not yt_token:
            print("  youtube: " + why)
            on.remove("youtube")
            failed += 1
    last = log.setdefault("_last_post", {})   # when Facebook / Instagram last got a post (not an article)
    tries = {ch: 0 for ch in META_CHANNELS}
    for ch in META_CHANNELS:
        if ch in on and last.get(ch):
            try:
                ago = (now() - datetime.strptime(last[ch], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)).total_seconds() / 3600
            except ValueError:
                ago = 99
            if ago < META_MIN_GAP_HOURS:
                tries[ch] = META_MAX_PER_RUN   # too soon: wait for a later run
                print(f"  {ch}: last post {ago:.1f} h ago; waiting until {META_MIN_GAP_HOURS:g} h have passed (keeps the account calm).")
    for a in [a for a in todo if a["slug"] in cards][:MAX_PER_RUN]:
        p, item = pieces(a), cards.get(a["slug"], {})
        card = item.get("card", "")
        entry = log.setdefault(a["slug"], {})
        for ch in on:
            if ch == "youtube" or entry.get(ch):
                continue
            if ch in META_CHANNELS and has_reel(a["slug"]):
                continue   # this article goes out as a Reel on this platform (reels_for_articles)
            if ch in tries:
                if tries[ch] >= META_MAX_PER_RUN:
                    continue   # this article goes to this platform on a later run
                tries[ch] += 1
            try:
                ref, err = {"bluesky": lambda: bluesky_post(sess, p, card), "telegram": lambda: telegram_post(p, card),
                            "facebook": lambda: facebook_post(p, card), "instagram": lambda: instagram_post(p, item)}[ch]()
            except requests.RequestException as e:
                ref, err = "", f"network problem: {str(e)[:160]}"
            if ref:
                note_success(entry, ch)
                entry[ch] = ref
                if ch in tries:
                    last[ch] = iso(now())
                print(f"  {ch}: POSTED {a['slug']}")
            else:
                alarm = note_failure(entry, ch, err)
                failed += 1 if alarm else 0
                n = entry["fails"][ch]
                print(f"  {ch}: NOT posted {a['slug']} ({err}). It will be tried again next run"
                      + (f" (failed {n} runs in a row: please look)." if alarm and not needs_you(err) else
                         " (this one needs you)." if alarm else f" (try {n}; not an alarm yet)."))
        if entry:
            entry["at"] = iso(now())
        save_log(log)
    failed += reels_for_articles(log, articles, on, yt_token, tries, last)
    save_log(log)
    if failed:
        print(f"{failed} problem(s) need a look (see the lines above). This run is marked as failed so GitHub tells you.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
