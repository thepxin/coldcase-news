"""Turns an article into "The Verdict": a 15-25 second vertical video for Instagram Reels, YouTube Shorts and
Facebook Reels: static/reels/<article>.mp4 (served at coldcasetech.com/reels/...).

The story is told in big on-screen cards, the way most people watch (sound off): the headline as the hook, the
article's 2-3 fact-checked Reel lines (front matter social.reel) as evidence, then the verdict stamp, then the sign-off.
Sound: an original score composed here from scratch (no one else's recording, so no copyright claim is possible):
calm, warm and slow, so the first second invites people to stay (see score()). No AI voice. When the editor records his own voice for an article (drafts/voice/<article>.m4a, .mp3 or .wav), it is
used over a quieter score. A Reel is a bonus: if anything fails, the article is unaffected.

Usage: python scripts/reel.py [--recent] content/posts/<article>.md [more.md ...]
  --recent also makes the videos missing for articles of the last 2 days (a run where the Reel step failed).
Needs ffmpeg and: pip install soundfile fonttools brotli pillow numpy pyyaml
"""
import glob
import json
import math
import os
import re
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timedelta, timezone

import numpy as np
import yaml
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.environ.get("REEL_OUT_DIR") or os.path.join(ROOT, "static", "reels")
KEEP_DAYS = int(os.environ.get("REEL_KEEP_DAYS", "21"))   # older videos are removed (Instagram keeps its own copy)
VOICE_DIR = os.path.join(ROOT, "drafts", "voice")   # the editor's own recordings, by article name
SR = 48000

W, H, FPS = 1080, 1920, 30
PAPER, INK, INK2, MUTED = "#0f1115", "#ece8df", "#c9c5bc", "#9a9fab"
BRASS, OK, WARN, BAD = "#c9a862", "#6fcf9f", "#e3bd6b", "#ee8f88"
X0, X1 = 96, 984          # safe area: Instagram's buttons sit on the right and at the bottom
MONTHS = {"Jan.": "January", "Feb.": "February", "Mar.": "March", "Apr.": "April", "Aug.": "August",
          "Sept.": "September", "Sep.": "September", "Oct.": "October", "Nov.": "November", "Dec.": "December"}


# ------------------------------------------------------------------------------------------------ inputs
def read_article(path):
    text = open(path, encoding="utf-8").read()
    fm = yaml.safe_load(text.split("\n---", 2)[0].lstrip("-\n")) or {}
    return fm


def kind_of(fm):
    """report / open / ok / warn / bad, as on the site's seal (layouts/_partials/seal_kind.html)."""
    if fm.get("status") == "open":
        return "open"
    if fm.get("status") == "report" or not fm.get("verdict"):
        return "report"
    v = str(fm.get("verdict", "")).lower()
    return "ok" if v in ("delivered", "verified") else "bad" if v in ("not delivered", "escalated") else "warn"


def reading_time(text):
    """Seconds a viewer needs to read a card: about 3.7 words a second, plus a moment to take it in."""
    return max(2.2, min(4.8, len(text.split()) / 3.7 + 0.8))


def plan(fm, today=None):
    """The scenes of The Verdict. Returns dict or None when the article has no Reel script."""
    lines = [str(x).strip() for x in ((fm.get("social") or {}).get("reel") or []) if str(x).strip()][:3]
    if len(lines) < 2:   # no Reel script: the article's fact-checked Then and Now lines, without their links
        unlink = lambda x: re.sub(r"\s*\(?\[([^\]]+)\]\([^)\s]+\)\)?", "", str(x or "")).strip()
        lines = [unlink(fm.get("then")), unlink(fm.get("now"))]
        lines = [x for x in lines if len(x.split()) >= 4 and len(x.split()) <= 40]
    if len(lines) < 2:
        return None
    k = kind_of(fm)
    today = today or datetime.now(timezone.utc).date()
    labels = {"report": ("THE NEWS", "THE DETAIL"), "open": ("PROMISED", "WHERE IT STANDS")}.get(k, ("PROMISED", "WHAT HAPPENED"))
    stamp, stamp_color, stamp_sub = None, BRASS, ""
    if k in ("ok", "warn", "bad"):
        stamp = str(fm["verdict"]).upper().replace("PARTIALLY ", "PARTLY ")
        stamp_color = {"ok": OK, "warn": WARN, "bad": BAD}[k]
    elif k == "open":
        stamp = "OPEN CASE"
        due = str(fm.get("due") or "").strip()
        try:
            days = (datetime.strptime(str(fm.get("due_by")), "%Y-%m-%d").date() - today).days
            stamp_sub = f"Due {due} · {days} day{'s' if days != 1 else ''} left" if days >= 0 else f"Was due {due}"
        except (TypeError, ValueError):
            stamp_sub = f"Due {due}" if due else ""
    tags = [t for t in (fm.get("tags") or []) if str(t).lower() != "tech"]
    field = str(tags[0]).upper() if tags else "TECH"
    kicker = f"{field} · " + {"report": "NEWS REPORT", "open": "OPEN CASE"}.get(k, "CASE FILE")
    title = str(fm.get("title", "")).strip()
    # the scenes, in order, with how long each stays up
    scenes = [("hook", title, 0.0, max(2.8, min(4.0, reading_time(title))))]
    for n, line in enumerate(lines):
        label = labels[n] if n < 2 else "ON THE RECORD"
        scenes.append(("line", (label, line), 0.0, reading_time(line)))
    if stamp:
        scenes.append(("stamp", None, 0.0, 2.4))
    scenes.append(("end", None, 0.0, 2.8))
    t = 0.0
    for n, (kind, data, _, dur) in enumerate(scenes):
        scenes[n] = (kind, data, t, t + dur)
        t += dur
    return {"lines": lines, "labels": labels, "kind": k, "stamp": stamp, "stamp_color": stamp_color,
            "stamp_sub": stamp_sub, "kicker": kicker, "title": title, "scenes": scenes, "total": t}


# ------------------------------------------------------------------------------------------------ sound
def _lowpass(x, cutoff, sr=SR):
    """Brick-wall low-pass by FFT (fast and simple; fine for a music bed)."""
    f = np.fft.rfft(x)
    f[int(len(f) * min(1.0, cutoff / (sr / 2))):] = 0
    return np.fft.irfft(f, n=len(x))


def _env(n, attack, release, sr=SR):
    t = np.arange(n) / sr
    return np.clip(np.minimum(t / max(attack, 1e-4), (n / sr - t) / max(release, 1e-4)), 0, 1)


def _tone(f, dur, harmonics=(1.0, 0.35, 0.12), sr=SR):
    t = np.arange(int(sr * dur)) / sr
    return sum(a * np.sin(2 * np.pi * f * (h + 1) * t + 0.3 * h) for h, a in enumerate(harmonics))


def _add(out, sig, at, gain=1.0, sr=SR):
    s = int(at * sr)
    if s >= len(out) or s < 0:
        return
    e = min(len(out), s + len(sig))
    out[s:e] += gain * sig[:e - s]


# The score's version, written into each video. A video made with an older score is made again (if it has not been
# posted yet), so the next Reels never go out with the old music.
SCORE_VERSION = "coldcase-score-2"

# Four progressions in the same mellow style (major-seventh colours, slow, nothing minor or tense). Each article gets
# one, chosen from its name, so the daily Reels share one sound but are not the same loop every day.
# Notes are in Hz, low to high: the bass root, then the chord.
_PROGRESSIONS = [
    # F major: Fmaj7, Em7, Dm7, Cmaj7 (a gentle walk down)
    [(87.31, (174.61, 220.00, 261.63, 329.63)), (82.41, (164.81, 196.00, 246.94, 293.66)),
     (73.42, (146.83, 174.61, 220.00, 261.63)), (65.41, (130.81, 164.81, 196.00, 246.94))],
    # D major: Dmaj7, Bm7, Gmaj7, A6
    [(73.42, (146.83, 185.00, 220.00, 277.18)), (61.74, (123.47, 146.83, 185.00, 220.00)),
     (98.00, (146.83, 196.00, 246.94, 293.66)), (55.00, (138.59, 164.81, 220.00, 277.18))],
    # C major: Cmaj7, Am7, Fmaj7, G6
    [(65.41, (130.81, 164.81, 196.00, 246.94)), (55.00, (130.81, 164.81, 196.00, 220.00)),
     (87.31, (174.61, 220.00, 261.63, 329.63)), (98.00, (146.83, 196.00, 246.94, 329.63))],
    # E-flat major: Ebmaj7, Cm7, Abmaj7, Bb6
    [(77.78, (155.56, 196.00, 233.08, 293.66)), (65.41, (155.56, 196.00, 233.08, 261.63)),
     (103.83, (155.56, 207.65, 261.63, 311.13)), (58.27, (146.83, 174.61, 233.08, 293.66))],
]


def _keys(f, dur, sr=SR, bright=1.0):
    """A soft electric-piano note: round sine body, a little warmth on the attack, a slow gentle tremolo."""
    t = np.arange(int(sr * dur)) / sr
    body = np.sin(2 * np.pi * f * t) + 0.18 * bright * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 3.0)
    body += 0.05 * bright * np.sin(2 * np.pi * 3 * f * t) * np.exp(-t * 6.0)
    body += 0.025 * bright * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t * 9.0)   # a little air on the touch
    env = np.minimum(t / 0.018, 1.0) * np.exp(-t * (0.9 + f / 900))
    return body * env * (1 - 0.07 * (1 - np.cos(2 * np.pi * 4.2 * t)) / 2)


def _pad(freqs, dur, detune, sr=SR):
    """A warm, slow-breathing pad: each note as two slightly detuned sines, soft in and soft out."""
    t = np.arange(int(sr * dur)) / sr
    sig = sum(np.sin(2 * np.pi * (f + detune) * t) + 0.5 * np.sin(2 * np.pi * (f * 2 - detune) * t) for f in freqs)
    return _lowpass(sig / len(freqs), 1800, sr) * _env(len(t), 1.1, 1.0, sr)


def score(total, cuts, stamp_at=None, end_at=None, sr=SR, seed=7, variant=0):
    """The ColdCaseTech score: calm, warm and slow (72 beats a minute, close to a resting heartbeat), so the first
    second sounds like a pleasant room, not an alarm. A warm chord starts at once (no fade-in, no silence), a soft
    bass, a sparse piano melody, a quiet bed of air. Each new card gets one soft piano note in the same key (no
    whoosh). The verdict lands on a warm resolving chord with a gentle low knock, and the sign-off is the same three
    bell notes every time, so viewers learn our sound. Returns a stereo (n, 2) array."""
    rng = np.random.default_rng(seed)
    prog = _PROGRESSIONS[variant % len(_PROGRESSIONS)]
    n = int(sr * (total + 1.5))
    L, R = np.zeros(n), np.zeros(n)

    def put(sig, at, gain, pan=0.0):   # pan -1 (left) .. +1 (right), equal-power
        a = (pan + 1) * np.pi / 4
        _add(L, sig, at, gain * np.cos(a), sr)
        _add(R, sig, at, gain * np.sin(a), sr)

    beat = 60 / 72
    bar = 4 * beat
    tonic = prog[0][1]
    for i in range(int(total / bar) + 2):
        root, chord = prog[i % 4]
        at = i * bar
        if stamp_at is not None and at >= stamp_at - 0.05:
            root, chord = prog[0]   # after the verdict the music rests on home
        # pad, slightly wider on each side
        put(_pad(chord, bar + 1.2, 0.18, sr), at, 0.07, -0.5)
        put(_pad(chord, bar + 1.2, -0.21, sr), at, 0.07, 0.5)
        # piano chord on beat 1, rolled a little like a human hand, then a softer touch on beat 3
        # (an octave up, where phone speakers and earbuds carry warmth; the bass below is felt more than heard)
        for k, f in enumerate(chord):
            put(_keys(f * 2, bar + 0.8, sr), at + k * 0.022, 0.10, -0.4 + 0.27 * k)
            put(_keys(f * 2, bar * 0.5 + 0.6, sr, bright=0.6), at + 2 * beat + k * 0.018, 0.05, -0.4 + 0.27 * k)
        # soft bass
        bt = np.arange(int(sr * (bar + 0.4))) / sr
        bass = (np.sin(2 * np.pi * root * bt) + 0.25 * np.sin(2 * np.pi * root * 2 * bt)) * _env(len(bt), 0.06, 0.5, sr)
        put(bass, at, 0.075)
    # a sparse melody: one note every two beats from the home chord's notes an octave up, never at a cut
    tones = [f * 2 for f in tonic] + [tonic[1] * 4]
    m, step = 0, 2 * beat
    t_mel = bar * 0.5
    while t_mel < (stamp_at if stamp_at is not None else (end_at or total)) - 0.6:
        if all(abs(t_mel - c) > 0.35 for c in cuts):
            put(_keys(tones[(m * 3 + int(rng.integers(0, 2))) % len(tones)], 1.6, sr, bright=0.8), t_mel, 0.08, 0.35 * (-1) ** m)
        m += 1
        t_mel += step
    # each new card: one soft high note from the chord (the page turning, in tune), instead of a whoosh
    for j, c in enumerate(cuts):
        put(_keys(tonic[(j + 2) % len(tonic)] * 4, 1.4, sr, bright=0.5), max(0.0, c - 0.02), 0.06, 0.3 * (-1) ** j)
    # air: a very quiet, dark noise bed (the warmth of a room; it hides the sound of a phone speaker's silence)
    air = _lowpass(np.cumsum(rng.standard_normal(n)) * 0.02, 900, sr)
    air -= np.convolve(air, np.ones(4800) / 4800, mode="same")
    air = air / max(1e-9, np.max(np.abs(air)))
    L += 0.012 * air
    R += 0.012 * np.roll(air, 2400)
    # the verdict: a gentle low knock (a seal pressed into wax) under the home chord, played full
    if stamp_at is not None:
        kt = np.arange(int(sr * 0.9)) / sr
        knock = np.sin(2 * np.pi * (62 + 30 * np.exp(-kt * 20)) * kt) * np.exp(-kt * 7.5)
        put(knock, stamp_at, 0.30)
        for k, f in enumerate(tonic):
            put(_keys(f * 2, 3.2, sr, bright=0.9), stamp_at + 0.03 + k * 0.035, 0.10, -0.4 + 0.27 * k)
    # the signature on the sign-off: the same three bell notes every time (5th, 3rd, root of the home chord)
    if end_at is not None:
        home = tonic[0] * 4
        for k, f in enumerate((home * 1.5, home * 1.26, home)):
            bt = np.arange(int(sr * 2.2)) / sr
            bell = (np.sin(2 * np.pi * f * bt) + 0.25 * np.sin(2 * np.pi * 2.0 * f * bt) * np.exp(-bt * 4)) * np.exp(-bt * 1.9)
            put(bell * np.minimum(bt / 0.004, 1), end_at + 0.4 + k * 0.42, 0.09, (-0.3, 0.0, 0.3)[k])
    out = np.stack([L, R], axis=1)[:int(sr * total)]
    out = np.stack([_lowpass(out[:, 0], 9000, sr), _lowpass(out[:, 1], 9000, sr)], axis=1)   # no hiss, no fizz
    fade = int(sr * 1.4)
    out[-fade:] *= np.linspace(1, 0, fade)[:, None]
    out[:int(sr * 0.02)] *= np.linspace(0, 1, int(sr * 0.02))[:, None]
    return (0.89 * out / max(1e-9, np.max(np.abs(out)))).astype(np.float32), sr


def _variant(slug):
    """The progression for this article, fixed by its name (the same article always sounds the same)."""
    return sum(ord(c) for c in slug) % len(_PROGRESSIONS)


def score_version(path):
    """The score version written into a video ("" for videos made before versions existed)."""
    try:
        with open(path, "rb") as f:
            m = re.search(rb"coldcase-score-\d+", f.read())
    except OSError:
        return ""
    return m.group(0).decode() if m else ""


def posted_as_reel(slug):
    """True when this article's Reel is already on a platform (then its video is never remade)."""
    try:
        with open(os.path.join(ROOT, "data", "promoted.json"), encoding="utf-8") as f:
            log = json.load(f)
    except (OSError, ValueError):
        return False
    entry = log.get(slug) or {}
    days = log.get("_reels") or {}
    return any(k.endswith("_reel") for k in entry) or any(isinstance(d, dict) and d.get("pick") == slug for d in days.values())


def editor_voice(slug, tmp):
    """The editor's own recording for this article, as a 48 kHz wav path, or ""."""
    for ext in ("m4a", "mp3", "wav", "aac", "ogg"):
        src = os.path.join(VOICE_DIR, f"{slug}.{ext}")
        if os.path.exists(src):
            out = os.path.join(tmp, f"{slug}.editor.wav")
            r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-ac", "1", "-ar", str(SR), out],
                               capture_output=True)
            return out if r.returncode == 0 else ""
    return ""


# ------------------------------------------------------------------------------------------------ pictures
class Fonts:
    def __init__(self, tmp):
        from fontTools.ttLib import TTFont
        self.files = {}
        for f in glob.glob(os.path.join(ROOT, "static", "fonts", "*.woff2")):
            t = TTFont(f)
            t.flavor = None
            out = os.path.join(tmp, os.path.basename(f).replace(".woff2", ".ttf"))
            t.save(out)
            self.files[os.path.basename(out)] = out
        self.cache = {}

    def get(self, name, size):
        key = (name, size)
        if key not in self.cache:
            self.cache[key] = ImageFont.truetype(self.files[name], size)
        return self.cache[key]

    cas = lambda self, s: self.get("libre-caslon-display-latin-400-normal.ttf", s)
    ser = lambda self, s: self.get("source-serif-4-latin-400-normal.ttf", s)
    mono = lambda self, s: self.get("jetbrains-mono-latin-400-normal.ttf", s)
    monob = lambda self, s: self.get("jetbrains-mono-latin-700-normal.ttf", s)


def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def back(x):
    x = clamp(x)
    return 1 + 2.9 * (x - 1) ** 3 + 1.9 * (x - 1) ** 2
def vis(t, a, b, d=0.35): return clamp((t - a) / d) * clamp((b - t) / d)


def wrap(text, font, width):
    lines, cur = [], ""
    for w in text.split():
        test = (cur + " " + w).strip()
        if font.getlength(test) <= width or not cur:
            cur = test
        else:
            lines.append(cur)
            cur = w
    return lines + ([cur] if cur else [])


def fit(fonts, text, maker, sizes, max_lines):
    for s in sizes:
        f = maker(s)
        if len(wrap(text, f, X1 - X0)) <= max_lines:
            return f
    return maker(sizes[-1])


def draw_text(img, xy, s, font, fill, alpha=1.0, dy=0.0, anchor="la"):
    if alpha <= 0.01:
        return
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).text((xy[0], xy[1] + dy), s, font=font, fill=fill, anchor=anchor)
    if alpha < 1:
        layer.putalpha(layer.getchannel("A").point(lambda v: int(v * alpha)))
    img.alpha_composite(layer)


def draw_block(img, y, s, font, fill, t, start, end, gap=1.18):
    lh = int(font.size * gap)
    rows = wrap(s, font, X1 - X0)
    for i, row in enumerate(rows):
        k = ease((t - start - i * 0.12) / 0.45)
        draw_text(img, (X0, y + i * lh), row, font, fill, alpha=k * vis(t, start, end), dy=(1 - k) * 36)
    return y + len(rows) * lh


def make_stamp(fonts, label, color, size=440):
    s = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(s)
    d.ellipse((8, 8, size - 8, size - 8), outline=color, width=7)
    d.ellipse((34, 34, size - 34, size - 34), outline=color, width=3)
    f = fonts.monob(int(size * 0.115))
    while f.getlength(label) > size - 110 and f.size > 26:
        f = fonts.monob(f.size - 2)
    d.text((size / 2, size / 2), label, font=f, fill=color, anchor="mm")
    return s.rotate(-8, resample=Image.BICUBIC, expand=True)


def renderer(fonts, p):
    """Returns frame(t) for The Verdict: the masthead stays; each card slides in, holds, and fades for the next."""
    total = p["total"]
    hook_label = {"report": "THE NEWS", "open": "OPEN CASE"}.get(p["kind"], "THE CASE")
    second_color = p["stamp_color"] if p["kind"] in ("ok", "warn", "bad") else BRASS
    cards = []
    for kind, data, a, b in p["scenes"]:
        if kind == "hook":
            cards.append((kind, a, b, hook_label, BRASS, data, fit(fonts, data, fonts.cas, (112, 104, 96, 88, 80, 72), 5), INK, 1.14))
        elif kind == "line":
            label, text = data
            n = sum(1 for c in cards if c[0] == "line")
            font = fit(fonts, text, fonts.cas, (96, 88, 80, 72, 64), 5) if n < 2 else fit(fonts, text, fonts.ser, (66, 60, 54, 48), 6)
            color = second_color if n == 1 else (MUTED if n == 2 else BRASS)
            cards.append((kind, a, b, label, color, text, font, INK if n < 2 else INK2, 1.18 if n < 2 else 1.32))
        else:
            cards.append((kind, a, b, None, None, None, None, None, None))
    stamp = make_stamp(fonts, p["stamp"], p["stamp_color"], size=580) if p["stamp"] else None

    def frame(t):
        img = Image.new("RGBA", (W, H), PAPER)
        d = ImageDraw.Draw(img)
        d.rectangle((0, 0, int(W * clamp(t / total)), 9), fill=BRASS)   # progress bar
        cas52 = fonts.cas(52)
        draw_text(img, (X0, 214), "ColdCase", cas52, INK)
        draw_text(img, (X0 + cas52.getlength("ColdCase"), 214), "Tech", cas52, BRASS)
        draw_text(img, (X1, 236), "THE RECORD OF TECH PROMISES", fonts.mono(19), MUTED, anchor="ra")
        d.line((X0, 300, X1, 300), fill=BRASS, width=2)
        d.line((X0, 308, X1, 308), fill=BRASS, width=1)
        draw_text(img, (X0, 352), p["kicker"], fonts.mono(26), BRASS)
        for kind, a, b, label, lcolor, text, font, tcolor, gap in cards:
            last = b >= total - 1e-6
            end = total + 1 if last else b - 0.05
            if t < a - 0.05 or t > end + 0.4:
                continue
            if kind in ("hook", "line"):
                rows = len(wrap(text, font, X1 - X0))
                top = int(1010 - rows * font.size * gap / 2)   # the card sits around the middle of the screen
                draw_text(img, (X0, top - 76), label, fonts.monob(34), lcolor, alpha=vis(t, a + 0.05, end))
                draw_block(img, top, text, font, tcolor, t, a + 0.12, end, gap=gap)
            elif kind == "stamp":
                k = vis(t, a - 0.02, end, d=0.18)
                if k > 0:
                    draw_text(img, (W / 2, 640), "VERDICT" if p["kind"] in ("ok", "warn", "bad") else "STATUS",
                              fonts.monob(36), MUTED, alpha=k, anchor="ma")
                    sc = 1.9 - 0.9 * back((t - a) / 0.42)
                    st = stamp.resize((int(stamp.width * sc), int(stamp.height * sc)), Image.BICUBIC)
                    st.putalpha(st.getchannel("A").point(lambda v: int(v * k)))
                    img.alpha_composite(st, (int(W / 2 - st.width / 2), int(1040 - st.height / 2)))
                    if p["stamp_sub"]:
                        draw_text(img, (W / 2, 1420), p["stamp_sub"], fonts.mono(32), INK2,
                                  alpha=k * ease((t - a - 0.4) / 0.4), anchor="ma")
            elif kind == "end":
                y = draw_block(img, 820, "Follow for the next verdict.", fonts.cas(104), INK, t, a + 0.1, end)
                draw_text(img, (X0, y + 70), "Every claim, sourced:", fonts.ser(46), INK2, alpha=ease((t - a - 0.5) / 0.4))
                draw_text(img, (X0, y + 140), "coldcasetech.com", fonts.monob(58), BRASS, alpha=ease((t - a - 0.7) / 0.4))
        return img.convert("RGB")
    return frame


# ------------------------------------------------------------------------------------------------ one Reel
def make(path, fonts, tmp, today=None):
    slug = os.path.splitext(os.path.basename(path))[0]
    out = os.path.join(OUT_DIR, slug + ".mp4")
    if os.path.exists(out):
        if score_version(out) == SCORE_VERSION or posted_as_reel(slug):
            print(f"  reel: {slug} already has a video")
            return out
        print(f"  reel: {slug} has a video with the old music and is not posted yet: making it again")
    p = plan(read_article(path), today)
    if not p:
        print(f"  reel: {slug} has no Reel script; Instagram gets the picture instead")
        return ""
    t0 = time.time()
    voice = editor_voice(slug, tmp)
    total = p["total"]
    if voice:
        import soundfile as sf
        vlen = len(sf.read(voice)[0]) / SR
        if vlen + 0.8 > total:   # the editor speaks longer than the cards: hold the last card longer
            kind, data, a, _ = p["scenes"][-1]
            p["scenes"][-1] = (kind, data, a, vlen + 0.8)
            total = p["total"] = vlen + 0.8
    if total > 59:
        print(f"  reel: {slug} would run {total:.0f} s (over 59 s); skipped")
        return ""
    import soundfile as sf
    mpath, video = (os.path.join(tmp, f"{slug}.{x}") for x in ("music.wav", "video.mp4"))
    cuts = [a for kind, _, a, _ in p["scenes"] if kind in ("line", "end")]
    stamp_at = next((a for kind, _, a, _ in p["scenes"] if kind == "stamp"), None)
    end_at = next(a for kind, _, a, _ in p["scenes"] if kind == "end")
    m, msr = score(total, cuts, stamp_at, end_at, variant=_variant(slug))
    sf.write(mpath, m, msr)
    frame = renderer(fonts, p)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "23",
                           # Meta's Reel spec: fixed frame rate, closed GOP of 2-5 s (a key frame every 2 s here)
                           "-g", str(2 * FPS), "-keyint_min", str(2 * FPS), "-sc_threshold", "0",
                           "-pix_fmt", "yuv420p", video], stdin=subprocess.PIPE)
    for i in range(int(total * FPS)):
        ff.stdin.write(frame(i / FPS).tobytes())
    ff.stdin.close()
    if ff.wait() != 0:
        raise RuntimeError("ffmpeg could not encode the frames")
    os.makedirs(OUT_DIR, exist_ok=True)
    # Loudness: -16 LUFS, a touch under the platforms' usual -14, so the Reel arrives gently, never as a jolt
    if voice:   # the editor's voice in front, the score underneath
        mix = ["-i", voice, "-i", mpath, "-filter_complex", "[1:a]aformat=channel_layouts=stereo[v];[2:a]volume=0.16[m];"
               "[v][m]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-16:TP=-2:LRA=11[a]"]
    else:
        mix = ["-i", mpath, "-filter_complex", "[1:a]loudnorm=I=-16:TP=-2:LRA=11[a]"]
    r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", video] + mix + [
                        "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2",
                        "-shortest", "-metadata", f"comment={SCORE_VERSION}", "-movflags", "+faststart", out],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError("ffmpeg could not add the sound: " + r.stderr[-300:])
    print(f"  reel: made {os.path.relpath(out, ROOT)} ({total:.1f} s, {os.path.getsize(out) // 1024} KB, "
          f"{'editor voice + score' if voice else 'score only'}, {time.time() - t0:.0f} s)")
    return out


def prune(today=None):
    """Remove videos older than KEEP_DAYS (by the date at the start of the file name). Instagram keeps its copy."""
    today = today or datetime.now(timezone.utc).date()
    for f in glob.glob(os.path.join(OUT_DIR, "*.mp4")):
        m = re.match(r"(\d{4}-\d{2}-\d{2})-", os.path.basename(f))
        if m and datetime.strptime(m.group(1), "%Y-%m-%d").date() < today - timedelta(days=KEEP_DAYS):
            os.remove(f)
            print(f"  reel: removed {os.path.basename(f)} (older than {KEEP_DAYS} days)")


def missing_recent(days=2, today=None):
    """Articles from the last `days` days that have a Reel script but no video yet."""
    today = today or datetime.now(timezone.utc).date()
    out = []
    for f in sorted(glob.glob(os.path.join(ROOT, "content", "posts", "*.md"))):
        m = re.match(r"(\d{4}-\d{2}-\d{2})-", os.path.basename(f))
        if not m or datetime.strptime(m.group(1), "%Y-%m-%d").date() < today - timedelta(days=days):
            continue
        slug = os.path.splitext(os.path.basename(f))[0]
        video = os.path.join(OUT_DIR, slug + ".mp4")
        if os.path.exists(video) and (score_version(video) == SCORE_VERSION or posted_as_reel(slug)):
            continue
        try:
            if plan(read_article(f), today):
                out.append(os.path.relpath(f, ROOT))
        except Exception:
            continue
    return out


def main(args):
    recent = "--recent" in args
    paths = [p for p in args if p.endswith(".md") and os.path.exists(p)]
    if recent:
        for p in missing_recent():
            if p not in paths and os.path.join(ROOT, p) not in paths:
                paths.append(p)
    prune()
    if not paths:
        print("reel: no new articles")
        return 0
    with tempfile.TemporaryDirectory() as tmp:
        fonts = Fonts(tmp)
        for p in paths:
            try:
                make(p, fonts, tmp)
            except Exception as e:   # one Reel failing never stops the others, or the article
                print(f"  reel: {os.path.basename(p)} failed ({str(e)[:200]}); Instagram gets the picture instead")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
