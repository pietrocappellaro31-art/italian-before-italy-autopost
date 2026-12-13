"""Italian Before Italy motion engine (owner standard of 13 Dec 2026, behaviour adopted from his brief; colours,
fonts and identity are the channel's own, all from brand.json by role, never hard-coded here).

  python3 build/motion/engine.py SCRIPT.json CLIPS_DIR OUT_DIR [--stills]

SCRIPT: {"series": "cafe", "episode": 1, "beats": [{"say": ..., "show": ... (*stars* = emphasis words),
          "visual": {"type": "cup|chat|list|arrows|circles|stamp", ...}}]}
  chat  : {"messages": [{"who": "them"|"me", "label": "Barista", "text": exact clip text, "clip": "IBI-W01-009"}]}
  list  : {"items": ["Un caffè · a coffee", ...]}
  arrows: {"lanes": [{"from": "You", "to": "Barista", "label": "Un caffè, per favore", "dir": 1}, ...]}
  circles: {"gap": 420, "left": "You", "right": "Stranger", "tag": "Lei · polite"}   (gap morphs across beats)
  stamp : {"text": "READY FOR ITALY", "center": "IBI"}
Italian is ALWAYS Pietro's own clip, shown with its exact manifest text; the English narrator never says Italian.
Writes reel.mp4, captions.srt, cover.jpg, qc.json (and stills/ with --stills).
"""
import json
import math
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import wave

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = pathlib.Path(__file__).resolve().parent
BUILD = HERE.parent
sys.path.insert(0, str(BUILD))
sys.path.insert(0, str(HERE))
import sfx  # noqa: E402

BRAND = json.loads((HERE / "brand.json").read_text())
RENDER_VERSION = BRAND["render_version"]
W, H, FPS, SR = 1080, 1920, 30, 48000
SAFE = BRAND["safe_zone"]
SX0, SY0, SX1, SY1 = SAFE["left"], SAFE["top"], W - SAFE["right"], H - SAFE["bottom"]
CX = (SX0 + SX1) // 2                       # optical centre of the safe zone (500)


def rgb(role, c=BRAND["colors"]):
    h = c[role].lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=np.float32)


BG, TEXT, SEC, ACC, ACC2, EMPH, CARD, ONACC = (rgb(r) for r in
                                              ("background", "text", "secondary", "accent", "accent2", "emphasis",
                                               "card", "on_accent"))
F = BRAND["fonts"]
WORD_LEAD, ENTER, EXIT = 0.05, 0.26, 0.18
BODY_PX, HOOK_BOOST = 74, 1.3


# ----------------------------------------------------------------------------------------------- easing
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease_out(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def ease_in_out(x):
    x = clamp(x)
    return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2


def ease_out_back(x, s=1.2):
    x = clamp(x)
    c3 = s + 1
    return 1 + c3 * (x - 1) ** 3 + s * (x - 1) ** 2


def smoothstep(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


# ----------------------------------------------------------------------------------------------- fonts & sprites
_fonts = {}


def font(kind, px):
    key = (kind, int(px))
    if key not in _fonts:
        f = ImageFont.truetype(F[kind], int(px))
        if kind == "emphasis":
            try:
                f.set_variation_by_axes([600])
            except Exception:
                pass
        _fonts[key] = f
    return _fonts[key]


_sprites = {}


def text_mask(txt, kind, px, blur=0, tracking=0):
    """Alpha mask (float32 0..1) of a text run, padded for blur; cached with its blur level."""
    key = (txt, kind, int(px), blur, tracking)
    if key in _sprites:
        return _sprites[key]
    f = font(kind, px)
    pad = 40
    if tracking:
        widths = [f.getlength(ch) for ch in txt]
        w = int(sum(widths) + tracking * (len(txt) - 1)) + 2 * pad
    else:
        w = int(f.getlength(txt)) + 2 * pad
    asc, desc = f.getmetrics()
    h = asc + desc + 2 * pad
    im = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(im)
    if tracking:
        x = pad
        for ch, cw in zip(txt, widths):
            d.text((x, pad), ch, font=f, fill=255)
            x += cw + tracking
    else:
        d.text((pad, pad), txt, font=f, fill=255)
    m = np.asarray(im, dtype=np.float32) / 255.0
    if blur:
        m = cv2.GaussianBlur(m, (0, 0), blur / 2.0)
    _sprites[key] = (m, pad)
    return m, pad


# ----------------------------------------------------------------------------------------------- compositing
def blend_mask(img, mask, color, x, y, opacity=1.0):
    """Paint `color` through `mask` (float 0..1) onto img (float32 HxWx3 or premultiplied HxWx4) at (x, y)."""
    if opacity <= 0.003:
        return
    h, w = mask.shape
    x, y = int(round(x)), int(round(y))
    x0, y0, x1, y1 = max(0, x), max(0, y), min(img.shape[1], x + w), min(img.shape[0], y + h)
    if x1 <= x0 or y1 <= y0:
        return
    m = mask[y0 - y:y1 - y, x0 - x:x1 - x, None] * opacity
    reg = img[y0:y1, x0:x1]
    if img.shape[2] == 4:
        reg[..., :3] = reg[..., :3] * (1 - m) + color * m
        reg[..., 3:] = reg[..., 3:] * (1 - m) + m
    else:
        reg[:] = reg * (1 - m) + color * m


def scaled(mask, s):
    if abs(s - 1) < 1e-3:
        return mask
    return cv2.resize(mask, (max(1, int(mask.shape[1] * s)), max(1, int(mask.shape[0] * s))),
                      interpolation=cv2.INTER_LINEAR)


def shape_mask(w, h, draw):
    """Antialiased coverage mask drawn by cv2 (LINE_AA) at 2x and reduced: smooth vector edges."""
    m = np.zeros((h * 2, w * 2), np.uint8)
    draw(m, 2)
    return cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0


def rrect(m, x0, y0, x1, y1, r, k=1, fill=True, thick=2):
    x0, y0, x1, y1, r = (int(v * k) for v in (x0, y0, x1, y1, r))
    r = max(1, min(r, (x1 - x0) // 2, (y1 - y0) // 2))
    if fill:
        cv2.rectangle(m, (x0 + r, y0), (x1 - r, y1), 255, -1, cv2.LINE_AA)
        cv2.rectangle(m, (x0, y0 + r), (x1, y1 - r), 255, -1, cv2.LINE_AA)
        for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)):
            cv2.circle(m, (cx, cy), r, 255, -1, cv2.LINE_AA)
    else:
        t = int(thick * k)
        for (a, b) in (((x0 + r, y0), (x1 - r, y0)), ((x0 + r, y1), (x1 - r, y1)),
                       ((x0, y0 + r), (x0, y1 - r)), ((x1, y0 + r), (x1, y1 - r))):
            cv2.line(m, a, b, 255, t, cv2.LINE_AA)
        for (cx, cy, a0) in ((x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90)):
            cv2.ellipse(m, (cx, cy), (r, r), 0, a0, a0 + 90, 255, t, cv2.LINE_AA)


_rr_cache = {}


def rr_mask(w, h, r, fill=True, thick=3):
    key = (int(w), int(h), int(r), fill, thick)
    if key not in _rr_cache:
        _rr_cache[key] = shape_mask(int(w) + 8, int(h) + 8,
                                    lambda m, k: rrect(m, 4, 4, int(w) + 4, int(h) + 4, r, k, fill, thick))
    return _rr_cache[key]


# ----------------------------------------------------------------------------------------------- background
class LivingBackground:
    """Channel background + 3 soft drifting colour fields (quarter res), soft light-theme tint, static grain."""

    def __init__(self, series_accent):
        self.qw, self.qh = W // 4, H // 4
        yy, xx = np.mgrid[0:self.qh, 0:self.qw].astype(np.float32)
        self.xx, self.yy = xx / self.qw, yy / self.qh * (H / W)
        self.fields = [(ACC, 0.13, 0.45, (0.27, 0.18), (0.30, 0.71)),
                       (series_accent, 0.10, 0.40, (0.21, 0.30), (0.74, 1.25)),
                       (ACC2, 0.06, 0.52, (0.17, 0.24), (0.55, 0.42))]
        r = np.sqrt((self.xx - 0.5) ** 2 + (self.yy - 0.5 * H / W) ** 2)
        self.tint = (np.clip((r - 0.55) / 0.6, 0, 1) ** 1.6 * 0.05)[..., None]      # light theme: soft accent tint
        rng = np.random.default_rng(7)
        self.grain = np.clip(rng.normal(0, 3, (H, W, 1)), -9, 9).astype(np.float32)   # sigma 3/255, made once

    def frame(self, t):
        img = np.empty((self.qh, self.qw, 3), np.float32)
        img[:] = BG
        for i, (col, strength, rad, (wx, wy), (cx, cy)) in enumerate(self.fields):
            px = cx + 0.10 * math.sin(t * wx + i * 1.7)
            py = cy + 0.07 * (H / W) * math.sin(t * wy + i * 2.3)
            rr = rad * (1 + 0.06 * math.sin(t * 0.21 + i))
            d2 = ((self.xx - px) ** 2 + (self.yy - py) ** 2) / (rr * rr)
            a = (np.exp(-d2 * 2.2) * strength)[..., None]
            img = img * (1 - a) + col * a
        img = img * (1 - self.tint) + ACC * self.tint
        return cv2.resize(img, (W, H), interpolation=cv2.INTER_LINEAR)


# ----------------------------------------------------------------------------------------------- audio
def to48k(src, dst):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-ac", "1", "-ar", str(SR), "-f", "f32le", str(dst)],
                   check=True)
    return np.fromfile(dst, dtype=np.float32)


def trim(x, thr=0.02):
    env = np.convolve(np.abs(x), np.ones(480) / 480, mode="same")
    idx = np.where(env > thr * env.max())[0]
    if not len(idx):
        return x
    return x[max(0, idx[0] - 240): idx[-1] + 480]


def syllables(w):
    w = re.sub(r"[^a-z]", "", w.lower())
    n = len(re.findall(r"[aeiouy]+", w)) - (1 if w.endswith("e") and len(w) > 3 else 0)
    return max(1, n)


def word_times(audio, words):
    """Word starts within a synthesized phrase: syllable-weighted, snapped to the nearest energy dip (+-60 ms)."""
    dur = len(audio) / SR
    wts = np.array([syllables(w) + 0.35 for w in words], dtype=float)
    cuts = np.concatenate([[0], np.cumsum(wts)]) / wts.sum() * dur
    env = np.sqrt(np.convolve(audio ** 2, np.ones(480) / 480, mode="same"))
    starts = [0.0]
    for c in cuts[1:-1]:
        a, b = int((c - 0.06) * SR), int((c + 0.06) * SR)
        a, b = max(0, a), min(len(env) - 1, b)
        starts.append((a + int(np.argmin(env[a:b]))) / SR if b > a else c)
    ends = starts[1:] + [dur]
    return list(zip(starts, ends))


def tokens(show):
    """show line -> [(word, emphasised)] ; punctuation stays attached to its word."""
    out = []
    for tok in show.split():
        emph = tok.startswith("*") or "*" in tok
        out.append((tok.replace("*", ""), emph))
    return out


def chunks(toks, limit=7):
    """At most 7 words on screen; break at punctuation first, then split long runs into balanced halves
    (never a lone orphan word)."""
    runs, cur = [], []
    for i, tk in enumerate(toks):
        cur.append(tk)
        if tk[0][-1:] in ".?!;:" or (tk[0][-1:] == "," and len(cur) >= 3) or i == len(toks) - 1:
            runs.append(cur)
            cur = []
    out = []
    for r in runs:
        if out and len(r) == 1 and len(out[-1]) < limit:      # a one-word run joins the previous chunk
            out[-1] = out[-1] + r
            continue
        n = math.ceil(len(r) / limit)
        size = math.ceil(len(r) / n)
        out += [r[i:i + size] for i in range(0, len(r), size)]
    return out


# ----------------------------------------------------------------------------------------------- timeline
def build_timeline(script, clips_dir, work):
    import voice
    if not (os.environ.get("KOKORO_DIR") and os.environ.get("SHERPA_DIR")):
        raise SystemExit("narrator not set up: bash build/setup_voice.sh && source ~/voice-tools/env.sh")
    voice_track = np.zeros(SR * 120, np.float32)
    phrases, beats, events, subs = [], [], [], []
    t = 0.15
    nb = len(script["beats"])
    for bi, beat in enumerate(script["beats"]):
        say, show = beat["say"], beat["show"]
        if bi == nb - 1:                                     # engine appends the follow line
            say, show = say + " Follow for more.", show + " *Follow* for more."
        b = {"start": t if bi else 0.0, "visual": beat["visual"], "words": []}
        toks = tokens(show)
        say_words = say.split()
        if [w for w, _ in toks] != say_words:
            raise SystemExit(f"beat {bi + 1}: show must be the spoken words (say) with *stars* only")
        def speak(toks_, cur):
            for ch in chunks(toks_):
                text = " ".join(w for w, _ in ch)
                wav = pathlib.Path(work, f"n{len(phrases):02d}.wav")
                voice.narrate(text, str(wav))
                a = trim(to48k(wav, pathlib.Path(work, "tmp.f32")))
                i = int(cur * SR)
                voice_track[i:i + len(a)] += a
                wt = word_times(a, [w for w, _ in ch])
                ph = {"beat": bi, "words": [{"w": w, "emph": e, "t": cur + s, "end": cur + en}
                                             for (w, e), (s, en) in zip(ch, wt)], "end": cur + len(a) / SR}
                phrases.append(ph)
                cur = ph["end"] + 0.14
            return cur
        cur = speak(toks, t)
        b["narration_end"] = cur
        v = beat["visual"]
        scene_end = cur
        if v["type"] == "chat":
            k = cur + 0.15
            v["_times"] = []
            for msg in v["messages"]:
                clip = trim(to48k(pathlib.Path(clips_dir, msg["clip"] + ".flac"), pathlib.Path(work, "tmp.f32")), 0.04)
                if msg["who"] == "them":
                    typing, pop = k, k + 0.5
                    events.append(("ding", pop))
                    nxt = pop + max(1.05, len(clip) / SR + 0.2)
                else:
                    typing, pop = None, k
                    events.append(("swoop_up", pop - 0.2))
                    nxt = pop + max(0.6, len(clip) / SR + 0.2)
                i = int((pop + 0.08) * SR)
                voice_track[i:i + len(clip)] += clip
                v["_times"].append({"typing": typing, "pop": pop})
                k = nxt
                last_clip_end = pop + 0.08 + len(clip) / SR
            scene_end = last_clip_end + 0.15            # the next line follows the last message closely
        if v["type"] == "list":
            n = len(v["items"])
            for kk in range(n):
                events.append(("pen", b["start"] + 0.5 + kk * 0.9 + 0.12))
            scene_end = max(scene_end, b["start"] + 0.5 + n * 0.9 + 0.5)
        if v["type"] == "arrows":
            prev = beats[-1]["visual"]["type"] if beats else None
            if prev != "arrows":
                events.append(("zip", b["start"] + 0.05))
            scene_end = max(scene_end, b["start"] + 0.6 * len(v["lanes"]) + 1.2)
        if v["type"] == "circles":
            prev = beats[-1]["visual"] if beats else {}
            closing = prev.get("type") == "circles" and v["gap"] < prev.get("gap", 9999)
            events.append(("swell_up" if closing else "swell_down", b["start"]))
            scene_end = max(scene_end, b["start"] + 1.4)
        if v["type"] in ("listen", "quiz") and v.get("clip"):
            clip = trim(to48k(pathlib.Path(clips_dir, v["clip"] + ".flac"), pathlib.Path(work, "tmp.f32")), 0.04)
            at = cur + 0.1
            i = int(at * SR)
            voice_track[i:i + len(clip)] += clip
            v["_clip"] = (at - b["start"], at - b["start"] + len(clip) / SR)
            events.append(("card_in" if v["type"] == "listen" else "swoop_up", at - 0.25))
            scene_end = max(scene_end, at + len(clip) / SR)
        if v["type"] == "listen":
            v["_en_at"] = scene_end - b["start"] + 0.1
            scene_end = scene_end + 1.0
        if v["type"] == "quiz":
            think = v.get("think", 0.9)
            start_think = scene_end + 0.1
            for kk in range(int(round(think / 0.5))):
                events.append(("tick", start_think + kk * 0.5))
            v["_reveal"] = start_think + think - b["start"]
            events.append(("reveal", b["start"] + v["_reveal"]))
            scene_end = start_think + think + 0.6
            if v.get("reveal_say"):                       # the narrator says the answer as it lights up
                rt = tokens(v.get("reveal_show", v["reveal_say"]))
                if [w for w, _ in rt] != v["reveal_say"].split():
                    raise SystemExit(f"beat {bi + 1}: reveal_show must be reveal_say with *stars* only")
                scene_end = speak(rt, start_think + think + 0.15) + 0.2
        if v["type"] == "stamp" and not (beats and beats[-1]["visual"]["type"] == "stamp"):
            v["_lock"] = b["start"] + 0.95
            events.append(("lock", v["_lock"]))
            scene_end = max(scene_end, b["start"] + 1.6)
        b["end"] = max(scene_end, cur) + 0.2
        beats.append(b)
        t = b["end"]
    last = beats[-1]
    follow = next(w for ph in phrases if ph["beat"] == nb - 1 for w in ph["words"] if w["w"].lower().startswith("follow"))
    outro = max(last["start"] + 0.6, follow["t"] - 1.0)
    last_word = phrases[-1]["words"][-1]["end"]
    total = max(last_word + 1.0, outro + 3.4 + 0.4)
    last["end"] = total
    events += [("boom", phrases[0]["words"][0]["t"] - 0.1), ("soft_swell", outro), ("click", outro + 1.0),
               ("ding_hi", outro + 1.12), ("swoop_up", outro + 1.95), ("whoosh", outro + 2.30),
               ("chime", outro + 2.80)]
    # phrase visibility: enter with the first word, exit 0.16 s before the next phrase (hold <= 1 s after its last
    # word), zoom-through when it is the last phrase of its beat; nothing after the outro starts
    for i, ph in enumerate(phrases):
        nxt = phrases[i + 1]["words"][0]["t"] - WORD_LEAD if i + 1 < len(phrases) else total
        ph["exit"] = min(nxt - 0.16, ph["words"][-1]["end"] + 1.0, outro - 0.05)
        ph["zoom"] = i + 1 == len(phrases) or phrases[i + 1]["beat"] != ph["beat"]
    return {"phrases": phrases, "beats": beats, "events": events, "outro": outro, "total": total,
            "voice": voice_track[: int(total * SR) + SR]}


# ----------------------------------------------------------------------------------------------- captions
def layout_phrase(ph, hook):
    """Lines of words within the safe width; hook 1.3x larger, shrinking 7% steps (min 0.6) to fit 4 lines."""
    scale = HOOK_BOOST if hook else 1.0
    maxw = SX1 - SX0
    while True:
        px = BODY_PX * scale
        lines, cur, curw = [], [], 0
        space = font("headline", px).getlength(" ")
        for w in ph["words"]:
            ww = font("emphasis" if w["emph"] else "headline", px * (1.06 if w["emph"] else 1)).getlength(w["w"])
            if cur and curw + space + ww > maxw:
                lines.append((cur, curw))
                cur, curw = [], 0
            cur.append((w, ww))
            curw += (space if len(cur) > 1 else 0) + ww
        if cur:
            lines.append((cur, curw))
        if len(lines) <= 4 or scale <= 0.6:
            break
        scale *= 0.93
    lh = px * 1.2
    top = 560 - len(lines) * lh / 2 if hook else 470 - len(lines) * lh / 2
    top = max(top, SY0 + 110)
    placed = []
    for li, (ws, lw) in enumerate(lines):
        x = CX - lw / 2
        row = []
        for w, ww in ws:
            row.append({"w": w, "x": x, "y": top + li * lh, "px": px * (1.06 if w["emph"] else 1), "ww": ww})
            x += ww + space
        for i, pw in enumerate(row):                  # pop may grow into at most 80% of the gap to each neighbour
            gap = space * 0.8
            pw["room"] = 1 + 0.9 * space / max(1.0, pw["ww"]) if len(row) > 1 else 1.35
        placed += row
    return placed


def draw_captions(img, tl, t, safe_log):
    for ph in tl["phrases"]:
        start = ph["words"][0]["t"] - WORD_LEAD
        if t < start or t > ph["exit"] + (0.26 if ph["zoom"] else EXIT):
            continue
        if "_layout" not in ph:
            ph["_layout"] = layout_phrase(ph, ph["beat"] == 0)
        lay = ph["_layout"]
        ex = (t - ph["exit"]) / (0.26 if ph["zoom"] else EXIT) if t > ph["exit"] else -1
        if ph["zoom"] and ex >= 0:                        # zoom-through: whole phrase flies at the camera
            xs = [p["x"] for p in lay] + [p["x"] + p["ww"] for p in lay]
            ys = [p["y"] for p in lay] + [p["y"] + p["px"] * 1.2 for p in lay]
            pcx, pcy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
            s = 1 + 0.7 * ease_in_out(ex)
            blur = 7 if ex < 0.5 else 14
            for p in lay:
                kind = "emphasis" if p["w"]["emph"] else "headline"
                m, pad = text_mask(p["w"]["w"], kind, p["px"], blur)
                m = scaled(m, s)
                x = pcx + (p["x"] - pad - pcx) * s
                y = pcy + (p["y"] - pad - pcy) * s
                blend_mask(img, m, EMPH if p["w"]["emph"] else TEXT, x, y, 1 - ease_out(ex))
            continue
        for p in lay:
            w = p["w"]
            ws = w["t"] - WORD_LEAD
            if t < ws:
                continue
            u = (t - ws) / ENTER
            alpha = ease_out(u)
            dy = 46 * (1 - ease_out_back(u, 1.2))
            blur = 14 if u < 0.35 else 7 if u < 0.7 else 0
            if ex >= 0:                                    # phrase exit: fade, lift 34 px, blur 0 -> 7 -> 14
                alpha *= 1 - ease_out(ex)
                dy -= 34 * ease_out(ex)
                blur = max(blur, 0 if ex < 0.33 else 7 if ex < 0.66 else 14)
            kind = "emphasis" if w["emph"] else "headline"
            m, pad = text_mask(w["w"], kind, p["px"], blur)
            s = 1.0
            if w["emph"]:
                k = clamp((t - ws) / 0.4)
                s = 1 + 0.35 * math.sin(math.pi * k) * (1 - k)
                room = p.get("room", 1.35)
                s = min(s, room)
            if s != 1.0:
                m2 = scaled(m, s)
                x = p["x"] - pad - (m2.shape[1] - m.shape[1]) / 2
                y = p["y"] - pad - (m2.shape[0] - m.shape[0]) / 2
                m = m2
            else:
                x, y = p["x"] - pad, p["y"] - pad
            blend_mask(img, m, EMPH if w["emph"] else TEXT, x, y + dy, alpha)
            if alpha > 0.5 and ex < 0:
                gx0, gy0 = p["x"], p["y"]
                safe_log.append((gx0, gy0 + 0.15 * p["px"], gx0 + p["ww"], gy0 + p["px"] * 1.15, "caption"))


# ----------------------------------------------------------------------------------------------- scenes
STAGE = (SX0, 760, SX1, 1430)               # stage box inside the safe zone
SWH = (STAGE[2] - STAGE[0], STAGE[3] - STAGE[1])


def new_canvas():
    return np.zeros((SWH[1], SWH[0], 4), np.float32)


def put_text(cv, txt, kind, px, color, x, y, opacity=1.0, anchor="l", tracking=0, blur=0):
    m, pad = text_mask(txt, kind, px, blur, tracking)
    w = m.shape[1] - 2 * pad
    if anchor == "c":
        x -= w / 2
    elif anchor == "r":
        x -= w
    blend_mask(cv, m, color, x - pad, y - pad, opacity)
    return w


def scene_cup(cv, lt, v, st):
    w, h = SWH
    cx, cy = w // 2, int(h * 0.58)

    def saucer(m, k):
        cv2.ellipse(m, (int(cx * k), int((cy + 150) * k)), (int(250 * k), int(48 * k)), 0, 0, 360, 255, -1, cv2.LINE_AA)
    blend_mask(cv, shape_mask(w, h, saucer), CARD, 0, 0)
    blend_mask(cv, shape_mask(w, h, lambda m, k: cv2.ellipse(m, (int(cx * k), int((cy + 150) * k)),
                                                              (int(250 * k), int(48 * k)), 0, 0, 360, 255,
                                                              int(5 * k), cv2.LINE_AA)), ACC, 0, 0)

    def body(m, k):
        pts = np.array([[cx - 170, cy - 110], [cx + 170, cy - 110], [cx + 125, cy + 130], [cx - 125, cy + 130]]) * k
        cv2.fillPoly(m, [pts.astype(np.int32)], 255, cv2.LINE_AA)
        cv2.ellipse(m, (int(cx * k), int((cy + 128) * k)), (int(125 * k), int(26 * k)), 0, 0, 180, 255, -1, cv2.LINE_AA)
    blend_mask(cv, shape_mask(w, h, body), ACC, 0, 0)
    blend_mask(cv, shape_mask(w, h, lambda m, k: cv2.ellipse(m, (int((cx + 175) * k), int(cy * k)),
                                                              (int(62 * k), int(52 * k)), 0, -80, 100, 255,
                                                              int(22 * k), cv2.LINE_AA)), ACC, 0, 0)
    blend_mask(cv, shape_mask(w, h, lambda m, k: cv2.ellipse(m, (int(cx * k), int((cy - 110) * k)),
                                                              (int(170 * k), int(34 * k)), 0, 0, 360, 255, -1,
                                                              cv2.LINE_AA)), TEXT, 0, 0)
    blend_mask(cv, shape_mask(w, h, lambda m, k: cv2.ellipse(m, (int(cx * k), int((cy - 110) * k)),
                                                              (int(170 * k), int(34 * k)), 0, 0, 360, 255,
                                                              int(6 * k), cv2.LINE_AA)), CARD, 0, 0)
    band = shape_mask(w, h, lambda m, k: cv2.rectangle(m, (int((cx - 160) * k), int((cy - 20) * k)),
                                                       (int((cx + 160) * k), int((cy + 4) * k)), 255, -1, cv2.LINE_AA))
    blend_mask(cv, band * shape_mask(w, h, body), ACC2, 0, 0)
    for i in range(3):                                   # steam rising, never still

        def steam(m, k, i=i):
            pts = []
            for j in range(40):
                yy = cy - 160 - j * 6
                xx = cx + (i - 1) * 70 + 18 * math.sin(lt * 3 + j * 0.25 + i * 2)
                pts.append([xx * k, yy * k])
            cv2.polylines(m, [np.array(pts, np.int32)], False, 255, int(9 * k), cv2.LINE_AA)
        a = 0.55 * (0.5 + 0.5 * math.sin(lt * 2 + i))
        blend_mask(cv, shape_mask(w, h, steam), SEC, 0, 0, a)


def scene_chat(cv, lt, v, st, bstart):
    w, h = SWH
    bubbles = []
    for msg, tm in zip(v["messages"], v["_times"]):
        tpop = tm["pop"] - bstart
        if lt < (tm["typing"] - bstart if tm["typing"] else tpop):
            continue
        bubbles.append((msg, tpop, tm["typing"] - bstart if tm["typing"] else None))
    y = 80
    heights = []
    px = 46
    maxtw = w - 180

    def wrap(txt):
        lines, cur = [], ""
        for word in txt.split():
            trial = (cur + " " + word).strip()
            if cur and font("headline", px).getlength(trial) > maxtw:
                lines.append(cur)
                cur = word
            else:
                cur = trial
        lines = lines + [cur]
        if len(lines) == 2:                         # balance two lines: no lone last word
            ws = txt.split()
            best = min(range(1, len(ws)), key=lambda i: max(font("headline", px).getlength(" ".join(ws[:i])),
                                                            font("headline", px).getlength(" ".join(ws[i:]))))
            lines = [" ".join(ws[:best]), " ".join(ws[best:])]
        return lines
    for msg, tpop, ttyp in bubbles:
        nl = len(wrap(msg["text"]))
        heights.append((96 + 58 * (nl - 1) + 54) if lt >= tpop else 110)
    overflow = max(0, 80 + sum(heights) + 24 * len(heights) - (h - 30))
    put_text(cv, "Bar · Roma", "semibold", 34, SEC, w / 2, 8, clamp(1 - overflow / 60), anchor="c")
    y -= overflow
    for (msg, tpop, ttyp), bh in zip(bubbles, heights):
        me = msg["who"] == "me"
        if lt < tpop:                                    # typing indicator, three bouncing dots
            bw = 150
            x = 0
            blend_mask(cv, rr_mask(bw, 84, 42), CARD, x - 4, y - 4)
            blend_mask(cv, rr_mask(bw, 84, 42, False, 3), SEC, x - 4, y - 4, 0.35)
            for d in range(3):
                bounce = 10 * max(0, math.sin((lt - (ttyp or 0)) * 9 - d * 0.9))
                dm = shape_mask(30, 30, lambda m, k: cv2.circle(m, (int(15 * k), int(15 * k)), int(10 * k), 255, -1,
                                                                cv2.LINE_AA))
                blend_mask(cv, dm, SEC, x + 30 + d * 34, y + 27 - bounce)
            y += bh + 24
            continue
        k = clamp((lt - tpop) / 0.35)
        s = ease_out_back(k, 1.6)
        lines = wrap(msg["text"])
        tw = max(font("headline", px).getlength(ln) for ln in lines)
        bw = tw + 64
        bhh = 96 + 58 * (len(lines) - 1)
        label = msg.get("label", "")
        put_text(cv, label, "semibold", 28, SEC, (w - 10) if me else 10, y - 6, min(1, k * 2), anchor="r" if me else "l")
        bx = w - bw if me else 0
        mask = rr_mask(bw, bhh, 46)
        mask = scaled(mask, max(0.05, s))
        ox = (bx + bw - mask.shape[1] + 4) if me else bx - 4
        oy = y + 30 + (bhh - mask.shape[0]) / 2
        blend_mask(cv, mask, ACC if me else CARD, ox, oy, min(1, k * 3))
        if not me:
            blend_mask(cv, scaled(rr_mask(bw, bhh, 46, False, 3), max(0.05, s)), SEC, ox, oy, 0.3 * min(1, k * 3))
        if k > 0.5:
            for li, ln in enumerate(lines):
                put_text(cv, ln, "headline", px, ONACC if me else TEXT, bx + 32, y + 52 + li * 58, clamp((k - 0.5) * 3))
        y += bh + 24


def scene_list(cv, lt, v, st):
    w, h = SWH
    items = v["items"]
    t0 = 0.5
    k_active = clamp(math.floor((lt - t0) / 0.9), -1, len(items) - 1)
    frac = clamp((lt - t0 - max(0, k_active) * 0.9) / 0.35) if k_active >= 0 else 0
    scroll = (max(0, k_active - 1) + (ease_out_back(frac, 1.2) if k_active >= 1 else 0)) * 150
    for i, it in enumerate(items):
        y = 120 + i * 150 - scroll
        if y < -80 or y > h:
            continue
        active = i == k_active
        done = i < k_active
        if active:
            put_text(cv, "→", "headline", 64, ACC, 8, y - 8)
            apx = 58
            while apx > 40 and font("headline", apx).getlength(it) > w - 92 - 130:
                apx -= 2
            put_text(cv, it, "headline", apx, TEXT, 92, y + (58 - apx) * 0.5)
            ck = clamp((lt - (t0 + i * 0.9) - 0.12) / 0.3)
            if ck > 0:

                def tick(m, kk, ck=ck, y=y):
                    p = np.array([[w - 110, y + 34], [w - 84, y + 62], [w - 30, y + 2]], float)
                    seg = ck * 2
                    a = p[0] + (p[1] - p[0]) * clamp(seg)
                    pts = [p[0], a]
                    if seg > 1:
                        pts.append(p[1] + (p[2] - p[1]) * clamp(seg - 1))
                    cv2.polylines(m, [(np.array(pts) * kk).astype(np.int32)], False, 255, int(11 * kk), cv2.LINE_AA)
                blend_mask(cv, shape_mask(w, h, tick), ACC, 0, 0)
        else:
            put_text(cv, it, "semibold", 44, SEC, 92, y + 8, 0.55 if not done else 0.45, blur=5)
            if done:
                put_text(cv, "✓", "headline", 44, SEC, w - 90, y + 8, 0.5)


def scene_arrows(cv, lt, v, st):
    w, h = SWH
    lanes = v["lanes"]
    for li, lane in enumerate(lanes):
        y = 150 + li * 270
        a = clamp((lt - 0.15 - li * 0.6) / 0.9)
        left, right = (lane["from"], lane["to"]) if lane.get("dir", 1) > 0 else (lane["to"], lane["from"])
        for txt, x, anc in ((left, 0, "l"), (right, w, "r")):
            pw = font("semibold", 38).getlength(txt) + 48
            px = x if anc == "l" else x - pw
            blend_mask(cv, rr_mask(pw, 72, 36), CARD, px - 4, y - 4, clamp(lt * 4))
            blend_mask(cv, rr_mask(pw, 72, 36, False, 3), ACC, px - 4, y - 4, clamp(lt * 4))
            put_text(cv, txt, "semibold", 38, TEXT, px + 24, y + 14, clamp(lt * 4))
        x0, x1 = 230, w - 230
        if lane.get("dir", 1) < 0:
            x0, x1 = x1, x0
        tip = x0 + (x1 - x0) * ease_out(a)

        def arrow(m, k, tip=tip, x0=x0, y=y, d=np.sign(x1 - x0)):
            cv2.line(m, (int(x0 * k), int((y + 36) * k)), (int(tip * k), int((y + 36) * k)), 255, int(8 * k), cv2.LINE_AA)
            head = np.array([[tip + d * 26, y + 36], [tip - d * 8, y + 14], [tip - d * 8, y + 58]]) * k
            cv2.fillPoly(m, [head.astype(np.int32)], 255, cv2.LINE_AA)
        if a > 0:
            blend_mask(cv, shape_mask(w, h, arrow), ACC2 if li % 2 else ACC, 0, 0)
            for j in range(4):                            # travelling dots along the lane
                q = (lt * 0.9 + j / 4) % 1
                if q < a:
                    xx = x0 + (x1 - x0) * q
                    blend_mask(cv, shape_mask(24, 24, lambda m, k: cv2.circle(m, (int(12 * k), int(12 * k)), int(7 * k),
                                                                              255, -1, cv2.LINE_AA)), EMPH, xx - 12, y + 72, 0.7)
            put_text(cv, lane["label"], "emphasis", 44, EMPH, (x0 + x1) / 2, y + 100, clamp((a - 0.3) * 2), anchor="c")


def scene_circles(cv, lt, v, st):
    w, h = SWH
    prev = st.get("circles_prev")
    gap0 = prev["gap"] if prev else v["gap"] + 120
    gap = gap0 + (v["gap"] - gap0) * ease_in_out(lt / 0.9)
    r = 160
    cy = h * 0.45
    lx, rx = w / 2 - gap / 2, w / 2 + gap / 2

    def circ(m, k, x):
        cv2.circle(m, (int(x * k), int(cy * k)), int(r * k), 255, -1, cv2.LINE_AA)
    ml, mr = shape_mask(w, h, lambda m, k: circ(m, k, lx)), shape_mask(w, h, lambda m, k: circ(m, k, rx))
    blend_mask(cv, ml, ACC, 0, 0, 0.85)
    blend_mask(cv, mr, EMPH, 0, 0, 0.85)
    blend_mask(cv, ml * mr, ACC2, 0, 0, 0.95)
    put_text(cv, v["left"], "semibold", 40, ONACC, lx, cy - 22, anchor="c")
    if prev and prev.get("right") != v["right"] and lt < 0.5:
        put_text(cv, prev["right"], "semibold", 40, ONACC, rx, cy - 22, 1 - lt / 0.5, anchor="c")
        put_text(cv, v["right"], "semibold", 40, ONACC, rx, cy - 22, lt / 0.5, anchor="c")
    else:
        put_text(cv, v["right"], "semibold", 40, ONACC, rx, cy - 22, anchor="c")
    put_text(cv, v["tag"], "emphasis", 64, EMPH, w / 2, cy + r + 50, clamp((lt - 0.4) * 3), anchor="c")


def scene_stamp(cv, lt, v, st, lock_lt):
    """Signature end scene: a passport stamp whose two rings slide together and lock (ready for Italy)."""
    w, h = SWH
    cx, cy = w / 2, h * 0.46
    k = clamp(lt / max(0.01, lock_lt))
    off = (1 - ease_out_back(k, 1.7)) * 360
    squash = 1 + (0.06 * math.sin(clamp((lt - lock_lt) / 0.25) * math.pi) if lt > lock_lt else 0)

    def ring(m, kk, x, rr, th):
        cv2.circle(m, (int(x * kk), int(cy * kk)), int(rr * squash * kk), 255, int(th * kk), cv2.LINE_AA)
    blend_mask(cv, shape_mask(w, h, lambda m, kk: ring(m, kk, cx - off, 250, 14)), ACC, 0, 0)
    blend_mask(cv, shape_mask(w, h, lambda m, kk: ring(m, kk, cx + off, 205, 7)), EMPH, 0, 0)
    if lt > lock_lt:
        a = clamp((lt - lock_lt) / 0.3)
        txt = v.get("text", "READY FOR ITALY")
        for i, ch in enumerate(txt):                      # letters around the band between the rings
            ang = math.radians(-150 + i * (120 / max(1, len(txt) - 1)))
            put_text(cv, ch, "headline", 34, ACC, cx + 228 * math.cos(ang), cy + 228 * math.sin(ang) - 22, a, anchor="c")
        ctr = v.get("center", "IBI")
        px = fit_px(ctr, "emphasis", 120, 300, 56)            # stays inside the inner ring (r 205)
        put_text(cv, ctr, "emphasis", px, EMPH, cx, cy - 78 + (120 - px) * 0.45, a, anchor="c")
        put_text(cv, str(v.get("year") or __import__("datetime").date.today().year), "semibold", 34, ACC,
                 cx, cy + 70, a, anchor="c")


def wave_bars(cv, lt, x, y, active, color, n=9):
    for i in range(n):
        hgt = 14 + (46 * abs(math.sin(lt * 9 + i * 0.8)) if active else 6)
        m = rr_mask(12, hgt, 6)
        blend_mask(cv, m, color, x + i * 22, y - hgt / 2)


def fit_px(txt, kind, px, maxw, minpx=34):
    while px > minpx and font(kind, px).getlength(txt) > maxw:
        px -= 2
    return px


def wrap_lines(txt, kind, px, maxw):
    lines, cur = [], ""
    for word in txt.split():
        trial = (cur + " " + word).strip()
        if cur and font(kind, px).getlength(trial) > maxw:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    return lines + [cur]


def scene_listen(cv, lt, v, st):
    """Pietro's recorded line: the exact Italian, a live waveform while he speaks, then its English."""
    w, h = SWH
    c0, c1 = v.get("_clip", (0.1, 1.5))
    k = clamp((lt - (c0 - 0.25)) / 0.35)
    s = ease_out_back(k, 1.6)
    px = 64
    lines = wrap_lines(v["text"], "emphasis", px, w - 120)
    ch = 150 + 80 * len(lines)
    cy = h * 0.42
    m = scaled(rr_mask(w - 20, ch, 40), max(0.05, s))
    blend_mask(cv, m, CARD, w / 2 - m.shape[1] / 2, cy - m.shape[0] / 2, clamp(k * 3))
    blend_mask(cv, scaled(rr_mask(w - 20, ch, 40, False, 3), max(0.05, s)), ACC, w / 2 - m.shape[1] / 2,
               cy - m.shape[0] / 2, clamp(k * 3))
    if k > 0.5:
        a = clamp((k - 0.5) * 3)
        put_text(cv, v.get("label", "Pietro, native speaker"), "semibold", 30, SEC, 60, cy - ch / 2 + 34, a)
        wave_bars(cv, lt, w - 260, cy - ch / 2 + 54, c0 <= lt <= c1, ACC)
        for li, ln in enumerate(lines):
            put_text(cv, ln, "emphasis", px, EMPH, w / 2, cy - ch / 2 + 100 + li * 80, a, anchor="c")
    en_at = v.get("_en_at", c1 + 0.1)
    if v.get("en") and lt > en_at:
        e = clamp((lt - en_at) / 0.3)
        put_text(cv, "= " + v["en"], "headline", fit_px("= " + v["en"], "headline", 48, w - 60), TEXT, w / 2,
                 cy + ch / 2 + 40 - 30 * (1 - ease_out(e)), e, anchor="c")


def scene_quiz(cv, lt, v, st):
    """Challenge first: options, Pietro's clip, a short countdown, then the answer lights up with its meaning."""
    w, h = SWH
    opts = v["options"]
    rev = v.get("_reveal", 3.0)
    n = len(opts)
    gap = 26
    ow = (w - gap * (n - 1)) / n if n <= 2 else w
    oh = 170 if n <= 2 else 110
    for i, o in enumerate(opts):
        k = clamp((lt - 0.1 - i * 0.12) / 0.35)
        s = ease_out_back(k, 1.6)
        if n <= 2:
            x, y = i * (ow + gap), h * 0.18
        else:
            x, y = 0, h * 0.06 + i * (oh + 22)
        right = i == v["answer"]
        revealed = lt >= rev
        fill = ACC if (revealed and right) else CARD
        m = scaled(rr_mask(ow, oh, 36), max(0.05, s))
        op = clamp(k * 3) * (0.45 if revealed and not right else 1)
        blend_mask(cv, m, fill, x + (ow - m.shape[1]) / 2, y + (oh - m.shape[0]) / 2, op)
        blend_mask(cv, scaled(rr_mask(ow, oh, 36, False, 3), max(0.05, s)), ACC, x + (ow - m.shape[1]) / 2,
                   y + (oh - m.shape[0]) / 2, op)
        kind = "emphasis" if v.get("italian_options", True) else "headline"
        px = fit_px(o, kind, 60 if n <= 2 else 50, ow - 50)
        if k > 0.5:
            put_text(cv, o, kind, px, ONACC if (revealed and right) else TEXT, x + ow / 2, y + oh / 2 - px * 0.62,
                     op, anchor="c")
        if revealed and right:
            p = clamp((lt - rev) / 0.3)

            def tick_(m_, kk, p=p, x=x, y=y):
                pts = np.array([[x + ow - 70, y + 30], [x + ow - 52, y + 50], [x + ow - 22, y + 14]])
                seg = p * 2
                q = [pts[0], pts[0] + (pts[1] - pts[0]) * clamp(seg)]
                if seg > 1:
                    q.append(pts[1] + (pts[2] - pts[1]) * clamp(seg - 1))
                cv2.polylines(m_, [(np.array(q) * kk).astype(np.int32)], False, 255, int(8 * kk), cv2.LINE_AA)
            blend_mask(cv, shape_mask(w, h, tick_), ONACC, 0, 0)
    c0, c1 = v.get("_clip", (None, None))
    if c0 is not None:
        wave_bars(cv, lt, w / 2 - 99, h * 0.58 if n <= 2 else h * 0.74, c0 <= lt <= c1, ACC)
    if lt < rev and c1 is not None and lt > c1:            # countdown ring
        q = clamp((lt - c1) / max(0.1, rev - c1))

        def ring(m_, kk, q=q):
            cv2.ellipse(m_, (int(w / 2 * kk), int(h * 0.80 * kk)), (int(44 * kk), int(44 * kk)), -90, 0, 360 * (1 - q),
                        255, int(8 * kk), cv2.LINE_AA)
        blend_mask(cv, shape_mask(w, h, ring), EMPH, 0, 0)
    if lt >= rev and v.get("explain"):
        e = clamp((lt - rev - 0.2) / 0.3)
        lines = wrap_lines(v["explain"], "headline", 44, w - 40)
        for li, ln in enumerate(lines):
            put_text(cv, ln, "headline", 44, TEXT, w / 2, h * 0.74 + li * 56 - 24 * (1 - ease_out(e)), e, anchor="c")


# ----------------------------------------------------------------------------------------------- stage camera
def tilt_homography(w, h, deg):
    """Card swinging toward the viewer: rotation about the horizontal axis, simple pinhole projection."""
    a = math.radians(deg)
    f = 1400.0
    pts = []
    for (x, y) in ((0, 0), (w, 0), (w, h), (0, h)):
        X, Y = x - w / 2, y - h / 2
        Y2, Z = Y * math.cos(a), Y * math.sin(a)
        s = f / (f + Z)
        pts.append([w / 2 + X * s, h / 2 + Y2 * s])
    return cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), np.float32(pts))


def place_stage(img, cv, scale, blur, alpha, tilt=0.0):
    if alpha <= 0.003:
        return
    w, h = SWH
    M = np.eye(3)
    if tilt:
        M = tilt_homography(w, h, tilt)
    sx, sy = STAGE[0] + w / 2, STAGE[1] + h / 2
    T = np.array([[scale, 0, sx - scale * w / 2], [0, scale, sy - scale * h / 2], [0, 0, 1]])
    Hm = T @ M
    band0, band1 = 600, 1600
    Hb = np.array([[1, 0, 0], [0, 1, -band0], [0, 0, 1]]) @ Hm
    out = cv2.warpPerspective(cv, Hb, (W, band1 - band0), flags=cv2.INTER_LINEAR)
    if blur > 0.5:
        out = cv2.GaussianBlur(out, (0, 0), blur / 2)
    a = out[..., 3:] * alpha
    reg = img[band0:band1]
    reg[:] = reg * (1 - a) + out[..., :3] * alpha


# ----------------------------------------------------------------------------------------------- outro
class Outro:
    def __init__(self, avatar):
        self.avatar = avatar            # float32 RGBA premultiplied, square
        self.card_w, self.card_h = 860, 520
        self.cx, self.cy = CX, 900
        self.btn = (self.cx - 180 - 135, self.cy + 150, 270, 84)       # follow button (x, y, w, h)

    def draw_card(self, u, hide_avatar=False):
        cw, ch = self.card_w, self.card_h
        cv = np.zeros((ch + 40, cw + 40, 4), np.float32)
        blend_mask(cv, rr_mask(cw, ch, 44), CARD, 16, 16)
        blend_mask(cv, rr_mask(cw, ch, 44, False, 3), ACC, 16, 16)
        av = self.avatar
        ax, ay = 60, 50
        ring = shape_mask(av.shape[1] + 20, av.shape[0] + 20,
                          lambda m, k: cv2.circle(m, (int((av.shape[1] / 2 + 10) * k), int((av.shape[0] / 2 + 10) * k)),
                                                  int((av.shape[1] / 2 + 6) * k), 255, int(6 * k), cv2.LINE_AA))
        if not hide_avatar:
            self._paste(cv, av, ax, ay)
        blend_mask(cv, ring, ACC, ax - 10, ay - 10)
        self.av_local = (ax + av.shape[1] / 2, ay + av.shape[0] / 2)
        tx = ax + av.shape[1] + 40
        put_text(cv, BRAND["channel"]["display_name"], "headline", 44, TEXT, tx, 66)
        put_text(cv, BRAND["channel"]["handle"], "semibold", 32, SEC, tx, 126)
        put_text(cv, BRAND["channel"]["bio_line"], "regular", 32, TEXT, tx, 176)
        bx, by, bw, bh = 60 + 0, 330, 360, 96
        following = u >= 1.12
        pulse = 1 + (0.03 * math.sin(u * 8) if u < 1.0 else 0)
        if following:
            blend_mask(cv, rr_mask(bw, bh, 48, False, 4), ACC, bx, by)
            put_text(cv, "Following ✓", "headline", 38, ACC, bx + bw / 2 + 4, by + 26, anchor="c")
        else:
            glow = cv2.GaussianBlur(rr_mask(bw, bh, 48), (0, 0), 10) * (0.35 + 0.25 * math.sin(u * 8))
            blend_mask(cv, glow, ACC, bx, by)
            m = scaled(rr_mask(bw, bh, 48), pulse)
            blend_mask(cv, m, ACC, bx - (m.shape[1] - bw) / 2, by - (m.shape[0] - bh) / 2)
            put_text(cv, "Follow", "headline", 40, ONACC, bx + bw / 2 + 4, by + 24, anchor="c")
        mx = bx + bw + 40
        blend_mask(cv, rr_mask(bw, bh, 48, False, 4), SEC, mx, by, 0.8)
        put_text(cv, "Message", "headline", 38, TEXT, mx + bw / 2 + 4, by + 26, anchor="c")
        self.btn_local = (bx + bw / 2 + 4, by + bh / 2 + 4)
        return cv

    @staticmethod
    def _paste(cv, rgba, x, y):
        h, w = rgba.shape[:2]
        reg = cv[y:y + h, x:x + w]
        a = rgba[..., 3:]
        reg[..., :3] = reg[..., :3] * (1 - a) + rgba[..., :3]
        reg[..., 3:] = reg[..., 3:] * (1 - a) + a

    def render(self, img, u):
        # 0.00-0.35 dim the last scene under the background colour (94%)
        d = clamp(u / 0.35) * 0.94
        img[:] = img * (1 - d) + BG * d
        if u < 2.10:
            if u >= 1.75:
                fade = 1 - clamp((u - 1.75) / 0.35)
                cv = self.draw_card(1.75, hide_avatar=True)
                ch, cw = cv.shape[:2]
                bxl, byl = self.btn_local
                bsx, bsy = self.btn_screen
                s = 1.9
                A = np.array([[s, 0, bsx - s * bxl], [0, s, bsy - s * byl]], np.float32)
                out = cv2.warpAffine(cv, A, (W, H), flags=cv2.INTER_LINEAR) * fade
                img[:] = img * (1 - out[..., 3:]) + out[..., :3]
                self._pill(img, u)
                return
            s_card = 0.72 + 0.28 * ease_out_back(u / 0.42, 1.4)
            cv = self.draw_card(u)
            ch, cw = cv.shape[:2]
            cam = 1 + 0.9 * ease_in_out((u - 1.15) / 0.6) if u > 1.15 else 1.0
            bxl, byl = self.btn_local
            # card top-left so that the card is centred at (cx, cy)
            ox, oy = self.cx - cw / 2, self.cy - ch / 2
            bsx, bsy = ox + bxl, oy + byl                          # button centre on screen at scale 1
            s = s_card * cam
            A = np.array([[s, 0, bsx - s * bxl], [0, s, bsy - s * byl]], np.float32)
            if u < 0.42:                                           # card pops about its own centre
                A = np.array([[s, 0, self.cx - s * cw / 2], [0, s, self.cy - s * ch / 2]], np.float32)
            out = cv2.warpAffine(cv, A, (W, H), flags=cv2.INTER_LINEAR)
            a = out[..., 3:]
            img[:] = img * (1 - a) + out[..., :3]
            self.btn_screen = (bsx, bsy)
            axl, ayl = self.av_local
            self.av_screen = (A[0, 0] * axl + A[0, 2], A[1, 1] * ayl + A[1, 2], A[0, 0])
            if 0.95 <= u <= 1.6:                                   # finger dot press + accent ripple
                press = 1 - 0.25 * math.sin(math.pi * clamp((u - 0.95) / 0.2))
                dot = shape_mask(90, 90, lambda m, k: cv2.circle(m, (int(45 * k), int(45 * k)), int(30 * press * k), 255,
                                                                 -1, cv2.LINE_AA))
                blend_mask(img, dot, TEXT, bsx - 45 + 30, bsy - 45 + 26, 0.55 * (1 - clamp((u - 1.3) / 0.3)))
                if u >= 1.0:
                    rp = clamp((u - 1.0) / 0.5)
                    rad = 34 + 160 * ease_out(rp)
                    rm = shape_mask(int(2 * rad + 20), int(2 * rad + 20),
                                    lambda m, k: cv2.circle(m, (int((rad + 10) * k), int((rad + 10) * k)), int(rad * k),
                                                            255, int(6 * k), cv2.LINE_AA))
                    blend_mask(img, rm, ACC, bsx - rad - 10, bsy - rad - 10, 1 - rp)
            return
        self._pill(img, u)

    def _pill(self, img, u):
        # 1.75+: the card dissolves into a pill grown from the button; avatar jumps onto it; pill fills screen
        bsx, bsy = getattr(self, "btn_screen", (self.cx - 160, self.cy + 190))
        p = clamp((u - 1.75) / 0.45)
        pw0, ph0 = 360 * 1.9, 96 * 1.9
        pw = pw0 + (860 - pw0) * ease_in_out(p)
        ph = ph0 + (150 - ph0) * ease_in_out(p)
        pcx = bsx + (CX - bsx) * ease_in_out(p)
        pcy = bsy + (960 - bsy) * ease_in_out(p)
        e = clamp((u - 2.35) / 0.55)
        e2 = ease_in_out(e)
        x0 = (pcx - pw / 2) * (1 - e2)
        y0 = (pcy - ph / 2) * (1 - e2)
        x1 = (pcx + pw / 2) + (W - (pcx + pw / 2)) * e2
        y1 = (pcy + ph / 2) + (H - (pcy + ph / 2)) * e2
        r = (ph / 2) * (1 - e2)
        m = rr_mask(x1 - x0, y1 - y0, max(1, r))
        blend_mask(img, m, ACC, x0 - 4, y0 - 4)
        hs = 44 + (86 - 44) * e2
        hx = (pcx - pw / 2 + 200) * (1 - e2) + CX * e2
        hy = pcy - hs * 0.62
        put_text(img, BRAND["channel"]["handle"], "headline", hs, ONACC, hx, hy, 1.0, anchor="l" if e2 < 0.5 else "c")
        # avatar arc jump (~260 px high) landing on the left end of the pill
        j = clamp((u - 1.75) / 0.45)
        if e2 < 0.6:
            sx, sy, sc0 = getattr(self, "av_screen", (CX - 300, 640, 1.9))
            ex_, ey_ = pcx - pw / 2 + 95, pcy
            ax = sx + (ex_ - sx) * j
            ay = sy + (ey_ - sy) * j - 260 * math.sin(math.pi * j)
            av = self.avatar
            s = sc0 + (0.75 - sc0) * ease_out(j)
            avs = cv2.resize(av, (int(av.shape[1] * s), int(av.shape[0] * s)), interpolation=cv2.INTER_AREA)
            a = avs[..., 3:] * (1 - clamp(e2 / 0.6))
            h_, w_ = avs.shape[:2]
            X, Y = int(ax - w_ / 2), int(ay - h_ / 2)
            x0, y0, x1, y1 = max(0, X), max(0, Y), min(W, X + w_), min(H, Y + h_)
            if x1 > x0 and y1 > y0:                      # clipped at the frame edge, never skipped
                sub = (slice(y0 - Y, y1 - Y), slice(x0 - X, x1 - X))
                reg = img[y0:y1, x0:x1]
                reg[:] = reg * (1 - a[sub]) + avs[sub][..., :3] * (1 - clamp(e2 / 0.6))
        if u >= 2.75 and e >= 0.75:                               # gated on the expansion
            f = clamp((u - 2.75) / 0.65)
            put_text(img, "FOLLOW FOR MORE", "headline", 58, ONACC, CX, 760, ease_out(f), anchor="c", tracking=8)
            for k, rr in enumerate((34, 22)):
                rm = shape_mask(100, 100, lambda m, kk, rr=rr: cv2.circle(m, (int(50 * kk), int(50 * kk)), int(rr * kk),
                                                                          255, int(5 * kk), cv2.LINE_AA))
                blend_mask(img, rm, ONACC, CX - 50 + (k * 2 - 1) * 14 * (1 - ease_out(f)), 1110, ease_out(f))


def avatar_image(px=170):
    import pietro
    im = pietro.render(pietro.State(mouth=0.35, expr="grin"), height=900)
    w, h = im.size
    head = im.crop((int(w * 0.12), int(h * 0.0), int(w * 0.88), int(h * 0.0) + int(w * 0.76)))
    head = head.resize((px, px), Image.LANCZOS)
    circle = Image.new("L", (px, px), 0)
    ImageDraw.Draw(circle).ellipse((0, 0, px - 1, px - 1), fill=255)
    bgc = Image.new("RGBA", (px, px), tuple(int(c) for c in BG) + (255,))
    bgc.alpha_composite(head)
    bgc.putalpha(circle)
    a = np.asarray(bgc, np.float32) / 255.0
    a[..., :3] *= a[..., 3:] * 255
    return a


# ----------------------------------------------------------------------------------------------- render
def render(script_path, clips_dir, out_dir, stills=False):
    script = json.loads(pathlib.Path(script_path).read_text())
    out = pathlib.Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    series = BRAND["series"][script.get("series", "cafe")]
    s_acc = np.array([int(series["accent"].lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)], np.float32)
    with tempfile.TemporaryDirectory() as work:
        tl = build_timeline(script, clips_dir, work)
        total = tl["total"]
        bg = LivingBackground(s_acc)
        outro = Outro(avatar_image())
        safe_log, stills_at = [], {}
        beats = tl["beats"]
        nframes = int(math.ceil(total * FPS))
        if stills:
            chat_b = next((b for b in beats if b["visual"]["type"] == "chat"), None)
            list_b = next((b for b in beats if b["visual"]["type"] == "list"), None)
            zoom_t = next(ph["exit"] + 0.11 for ph in tl["phrases"] if ph["zoom"])
            stills_at = {"1-hook": tl["phrases"][0]["words"][-1]["t"] + 0.35, "4-zoom-through": zoom_t,
                         "5-outro-tap": tl["outro"] + 1.02, "6-outro-1.9": tl["outro"] + 1.9,
                         "7-outro-full": tl["outro"] + 3.0}
            if chat_b:
                stills_at["2-chat-typing"] = chat_b["visual"]["_times"][0]["pop"] - 0.25
            if list_b:
                stills_at["3-list-mid-scroll"] = list_b["start"] + 0.5 + 1.0 * 0.9 + 0.17
            for b in beats:
                if b["visual"]["type"] == "quiz" and "_reveal" in b["visual"]:
                    stills_at.setdefault("8-quiz-reveal", b["start"] + b["visual"]["_reveal"] + 0.6)
                    stills_at.setdefault("8-quiz-countdown", b["start"] + b["visual"]["_reveal"] - 0.5)
                if b["visual"]["type"] == "listen" and "_clip" in b["visual"]:
                    stills_at.setdefault("9-listen", b["start"] + b["visual"]["_clip"][1] + 0.6)
            (out / "stills").mkdir(exist_ok=True)
        enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                                "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                                "-pix_fmt", "yuv420p", str(pathlib.Path(work, "video.mp4"))], stdin=subprocess.PIPE)
        state = {}
        frame_times = [i / FPS for i in range(nframes)]
        still_frames = {int(round(t * FPS)): k for k, t in stills_at.items()}
        for fi, t in enumerate(frame_times):
            img = bg.frame(t)
            # header: series name + episode, fades in over 0.6 s, inside the safe zone
            ha = ease_out(t / 0.6) * (1 - clamp((t - tl["outro"]) / 0.3))
            label = f"{series['name'].upper()} · EP {script.get('episode', 1)}"
            lw = font("semibold", 30).getlength(label) + 44
            blend_mask(img, rr_mask(lw, 58, 29), s_acc, CX - lw / 2 - 4, SY0 + 16, ha)
            put_text(img, label, "semibold", 30, ONACC, CX, SY0 + 26, ha, anchor="c")
            safe_log.append((CX - lw / 2, SY0 + 16, CX + lw / 2, SY0 + 74, "header"))
            # stage: current beat scene, entering (zoom + blur + tilt), pushing in, previous one flying past
            bi = max(i for i, b in enumerate(beats) if b["start"] <= t)
            for j in (bi - 1, bi):
                if j < 0:
                    continue
                b = beats[j]
                v = b["visual"]
                lt = t - b["start"]
                same_prev = j > 0 and beats[j - 1]["visual"]["type"] == v["type"]
                same_next = j + 1 < len(beats) and beats[j + 1]["visual"]["type"] == v["type"]
                if j == bi - 1:
                    if same_next:
                        continue
                    xo = clamp((t - beats[bi]["start"]) / 0.45)
                    if xo >= 1:
                        continue
                    scale, blur, alpha, tilt = 1.045 + 0.095 * ease_in_out(xo), 12 * xo, 1 - ease_out(xo), 0
                else:
                    ent = 1.0 if same_prev else ease_in_out(lt / 0.45)
                    span_start = b["start"]
                    if same_prev:                       # continuation keeps the running camera
                        k = j
                        while k > 0 and beats[k - 1]["visual"]["type"] == v["type"]:
                            k -= 1
                        span_start = beats[k]["start"]
                    push = 1 + 0.045 * smoothstep((t - span_start) / max(0.5, b["end"] - span_start))
                    scale = (0.9 + 0.1 * ent) * push
                    blur, alpha = 10 * (1 - ent), ent
                    tilt = 24 * (1 - ease_out(lt / 0.55)) if v["type"] in ("chat", "list") and not same_prev else 0
                cvs = new_canvas()
                typ = v["type"]
                if typ == "cup":
                    scene_cup(cvs, lt, v, state)
                elif typ == "chat":
                    scene_chat(cvs, lt, v, state, b["start"])
                elif typ == "list":
                    scene_list(cvs, lt, v, state)
                elif typ == "arrows":
                    scene_arrows(cvs, lt, v, state)
                elif typ == "circles":
                    prev = beats[j - 1]["visual"] if same_prev else None
                    scene_circles(cvs, lt, v, {"circles_prev": prev})
                elif typ == "listen":
                    scene_listen(cvs, lt, v, state)
                elif typ == "quiz":
                    scene_quiz(cvs, lt, v, state)
                elif typ == "stamp":
                    k = j
                    while k > 0 and beats[k - 1]["visual"]["type"] == "stamp":
                        k -= 1
                    lock = beats[k]["visual"].get("_lock", beats[k]["start"] + 0.95)
                    scene_stamp(cvs, t - beats[k]["start"], beats[k]["visual"] | v, state, lock - beats[k]["start"])
                place_stage(img, cvs, scale, blur, alpha, tilt)
                if alpha > 0.5 and j == bi:
                    safe_log.append((STAGE[0], STAGE[1], STAGE[2], STAGE[3], "stage"))
            if t < tl["outro"]:
                draw_captions(img, tl, t, safe_log)
            else:
                draw_captions(img, tl, t, []) if t < tl["outro"] + 0.2 else None
                outro.render(img, t - tl["outro"])
            img = np.clip(img + bg.grain, 0, 255).astype(np.uint8)
            enc.stdin.write(img.tobytes())
            if fi in still_frames:
                Image.fromarray(img).save(out / "stills" / f"{still_frames[fi]}.jpg", quality=92)
            if fi == int(round(min(1.2, total / 3) * FPS)):
                cover_src = img.copy()
        enc.stdin.close()
        enc.wait()
        audio_qc = mix_audio(tl, work, script)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(pathlib.Path(work, "video.mp4")), "-i",
                        str(pathlib.Path(work, "final.wav")), "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar",
                        str(SR), "-ac", "2", "-movflags", "+faststart", "-shortest", str(out / "reel.mp4")], check=True)
        write_srt(tl, out / "captions.srt")
        make_cover(script, tl, out / "cover.jpg", s_acc)
        qc = run_qc(out, tl, script, safe_log, audio_qc)
        (out / "qc.json").write_text(json.dumps(qc, indent=1))
        return qc


def mix_audio(tl, work, script):
    import music
    total = tl["total"]
    n = int(total * SR) + SR // 2
    v = np.zeros(n, np.float32)
    v[:min(n, len(tl["voice"]))] = tl["voice"][:n]
    track = pick_track(script)
    bed = render_track(track, total + 1)
    bed = np.asarray(bed if bed.ndim == 1 else bed.mean(axis=1), np.float32)[:n]
    tl["music"] = track
    bed = np.pad(bed, (0, max(0, n - len(bed))))
    act = np.abs(v) > 0.02
    v_rms = np.sqrt(np.mean(v[act] ** 2)) if act.any() else 0.1
    b_rms = np.sqrt(np.mean(bed ** 2)) or 1
    bed *= (v_rms * 10 ** (-12 / 20)) / b_rms                      # music bed 12 dB under the voice
    fx = np.zeros(n, np.float32)
    names = {"tick": sfx.tick(), "reveal": sfx.reveal(), "card_in": sfx.card_in(), "boom": sfx.boom(), "ding": sfx.ding(), "ding_hi": sfx.ding(2093.0, 0.7), "swoop_up": sfx.swoop(True),
             "pen": sfx.pen_tick(), "zip": sfx.zip_(), "swell_up": sfx.swell(True), "swell_down": sfx.swell(False),
             "lock": sfx.lock_click(), "soft_swell": sfx.soft_swell(), "click": sfx.click(), "whoosh": sfx.whoosh(),
             "chime": sfx.chime()}
    for name, at in tl["events"]:
        sfx.place(fx, names[name], at, 1.0)
    fx *= v_rms / (np.sqrt(np.mean(fx[np.abs(fx) > 0.01] ** 2)) or 1) * 10 ** (-6 / 20)   # SFX bus about -6 dB
    for name, arr in (("voice", v), ("bed", bed), ("fx", fx)):
        arr.astype(np.float32).tofile(pathlib.Path(work, f"{name}.f32"))
    base = ["ffmpeg", "-v", "error", "-y"] + sum((["-f", "f32le", "-ar", str(SR), "-ac", "1", "-i",
                                                  str(pathlib.Path(work, f"{x}.f32"))] for x in ("voice", "bed", "fx")), [])
    graph = ("[0:a]asplit=2[v1][v2];[1:a][v2]sidechaincompress=threshold=0.06:ratio=2.5:attack=30:release=400[m];"
             "[v1][m][2:a]amix=inputs=3:normalize=0[mix]")
    pre = pathlib.Path(work, "premix.wav")
    subprocess.run(base + ["-filter_complex", graph, "-map", "[mix]", str(pre)], check=True)
    meas = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(pre), "-af",
                           "loudnorm=I=-14:TP=-1:LRA=7:print_format=json", "-f", "null", "-"],
                          capture_output=True, text=True).stderr
    m = json.loads(meas[meas.rindex("{"):meas.rindex("}") + 1])
    ln = (f"loudnorm=I=-14:TP=-1:LRA=7:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=false")
    norm = pathlib.Path(work, "norm.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(pre), "-af", ln + ",aformat=channel_layouts=stereo",
                    "-ar", str(SR), str(norm)], check=True)
    # correction pass: hit -14 LUFS exactly, true peak held under -1 dBTP by a limiter
    meas = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(norm), "-af",
                           "loudnorm=I=-14:TP=-1:LRA=7:print_format=json", "-f", "null", "-"],
                          capture_output=True, text=True).stderr
    m2 = json.loads(meas[meas.rindex("{"):meas.rindex("}") + 1])
    gain = -14.0 - float(m2["input_i"])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(norm), "-af",
                    f"volume={gain:.2f}dB,alimiter=limit=0.83:attack=3:release=60:level=false", "-ar", str(SR),
                    str(pathlib.Path(work, "final.wav"))], check=True)
    # silence check on the voice track (narration + Pietro), outro excluded
    env = np.convolve(np.abs(v[: int(tl["outro"] * SR)]), np.ones(2400) / 2400, mode="same")
    quiet = env < 0.004
    longest, run_, at = 0, 0, 0
    first = int(tl["phrases"][0]["words"][0]["t"] * SR)
    for i, q in enumerate(quiet[first:]):
        run_ = run_ + 1 if q else 0
        if run_ > longest:
            longest, at = run_, (first + i - run_) / SR
    return {"longest_voice_gap_s": round(longest / SR, 2), "gap_at_s": round(at, 2)}


# ----------------------------------------------------------------------------------------------- music library
# Owner 13 Dec 2026: "vary with the music". Until licensed tracks are added (audio/music/ in the private repo with
# their licence, see LICENSED below), the library is the channel's own composed music in many distinct versions:
# 3 generators x moods x melodic seeds. Never the same track twice in a row, least-used first, and each use starts
# at a fresh section of the piece.
LIB = {"cafe": [("beat", "lofi"), ("beat", "pop"), ("score", "caffe"), ("piano", "piano"), ("piano", "piano2")],
       "travel": [("beat", "pop"), ("beat", "bounce"), ("score", "piazza"), ("piano", "piano2")],
       "quiz": [("beat", "bounce"), ("beat", "pop"), ("score", "lab"), ("beat", "lofi")]}
SEEDS = (1, 2, 3, 4)
STATE = HERE / "music_state.json"


def catalogue(series):
    licensed = []
    lic_dir = pathlib.Path(os.environ.get("IBI_MUSIC_DIR", ""))
    if lic_dir.name and lic_dir.exists():                 # licensed library, if the owner adds one
        meta = json.loads((lic_dir / "library.json").read_text())
        licensed = [f"lic:{t['file']}" for t in meta["tracks"] if series in t.get("series", [series])]
    own = [f"{g}:{m}:{sd}" for g, m in LIB.get(series, LIB["cafe"]) for sd in SEEDS]
    return licensed + own


def pick_track(script):
    series = script.get("series", "cafe")
    st = json.loads(STATE.read_text()) if STATE.exists() else {"last": None, "uses": {}}
    cands = [c for c in catalogue(series) if c != st["last"]]
    if script.get("music"):
        cands = [script["music"]] if script["music"] != st["last"] else cands
    import zlib
    key = lambda c: (st["uses"].get(c, 0), zlib.crc32(f"{c}|{script.get('episode', 1)}".encode()))
    track = min(cands, key=key)
    n = st["uses"].get(track, 0)
    offset = 2.0 + (n * 13.7) % 34                         # a fresh section each time it is used
    st["uses"][track] = n + 1
    st["last"] = track
    if not script.get("_dry"):
        STATE.write_text(json.dumps(st, indent=1))
    return {"id": track, "offset": round(offset, 1)}


def render_track(track, seconds):
    import music
    kind, *rest = track["id"].split(":")
    off = track["offset"]
    if kind == "lic":
        src = pathlib.Path(os.environ["IBI_MUSIC_DIR"], rest[0])
        with tempfile.TemporaryDirectory() as w:
            x = to48k(src, pathlib.Path(w, "m.f32"))
        start = int(min(off, max(0, len(x) / SR - seconds - 1)) * SR)
        return x[start:start + int(seconds * SR)]
    mood, seed = rest[0], int(rest[1])
    if kind == "beat":
        x = music.beat_score(seconds + off, mood=mood, seed=seed)
    elif kind == "score":
        x = music.score(seconds + off, mood=mood, seed=seed)
    else:
        x = music.piano_score(seconds + off, mood=mood, seed=seed)
    x = np.asarray(x if np.ndim(x) == 1 else np.mean(x, axis=1), np.float32)
    return x[int(off * SR):]


def write_srt(tl, path):
    words = [w for ph in tl["phrases"] for w in ph["words"]]
    cues, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) == 6 or w["w"][-1:] in ".?!":
            cues.append(cur)
            cur = []
    if cur:
        cues.append(cur)

    def ts(x):
        h, r = divmod(x, 3600)
        m_, s = divmod(r, 60)
        return f"{int(h):02d}:{int(m_):02d}:{int(s):02d},{int(round((s % 1) * 1000)) % 1000:03d}"
    lines = []
    for i, c in enumerate(cues, 1):
        lines += [str(i), f"{ts(c[0]['t'] - WORD_LEAD)} --> {ts(c[-1]['end'] + 0.25)}", " ".join(w["w"] for w in c), ""]
    path.write_text("\n".join(lines), encoding="utf-8")


def make_cover(script, tl, path, s_acc):
    """Designed cover: channel frame, series + episode, the hook as headline; all inside the 3:4 and 4:5 crops."""
    bg = LivingBackground(s_acc).frame(2.0)
    img = bg
    top, bot = (H - W * 4 / 3) / 2, (H + W * 4 / 3) / 2                 # 3:4 crop (the tighter one)
    series = BRAND["series"][script.get("series", "cafe")]
    label = f"{series['name'].upper()} · EP {script.get('episode', 1)}"
    lw = font("semibold", 40).getlength(label) + 60
    blend_mask(img, rr_mask(lw, 76, 38), s_acc, W / 2 - lw / 2, top + 90)
    put_text(img, label, "semibold", 40, ONACC, W / 2, top + 104, anchor="c")
    ph = {"words": tl["phrases"][0]["words"]}
    x0, maxw, px = 110, W - 220, 118
    lines, cur, cw = [], [], 0
    for w in ph["words"]:
        ww = font("emphasis" if w["emph"] else "headline", px).getlength(w["w"])
        if cur and cw + ww + 28 > maxw:
            lines.append(cur)
            cur, cw = [], 0
        cur.append((w, ww))
        cw += ww + 28
    lines.append(cur)
    y = top + 300
    for ln in lines:
        lwid = sum(ww for _, ww in ln) + 28 * (len(ln) - 1)
        x = W / 2 - lwid / 2
        for w, ww in ln:
            put_text(img, w["w"], "emphasis" if w["emph"] else "headline", px, EMPH if w["emph"] else TEXT, x, y)
            x += ww + 28
        y += px * 1.18
    av = avatar_image(300)
    Outro._paste(img_rgba := np.dstack([img, np.ones(img.shape[:2] + (1,), np.float32)]), av, int(W / 2 - 150), int(bot - 520))
    if script.get("flag"):                         # waving Italian flag beside him (15:10 Reel, owner 28 Nov / 3 Dec)
        sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
        import scenes
        fl = scenes.flag(300).convert("RGBA")
        fa = np.asarray(fl, np.float32) / 255.0
        fa[..., :3] *= fa[..., 3:] * 255                       # premultiplied, like the avatar
        Outro._paste(img_rgba, fa, int(W / 2 + 170), int(bot - 500))
    img = img_rgba[..., :3]
    put_text(img, BRAND["channel"]["handle"], "semibold", 40, SEC, W / 2, bot - 170, anchor="c")
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(path, quality=92)


def run_qc(out, tl, script, safe_log, audio_qc):
    qc = {"render_version": RENDER_VERSION, "checks": {}}
    c = qc["checks"]
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(out / "reel.mp4"), "-af",
                        "loudnorm=I=-14:TP=-1:LRA=7:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    m = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
    c["loudness_lufs"] = {"value": float(m["input_i"]), "ok": abs(float(m["input_i"]) + 14) <= 1}
    c["true_peak_dbtp"] = {"value": float(m["input_tp"]), "ok": float(m["input_tp"]) <= -0.9}
    c["voice_gaps"] = {"value": audio_qc["longest_voice_gap_s"], "at_s": audio_qc["gap_at_s"],
                       "ok": audio_qc["longest_voice_gap_s"] <= 1.2,
                       "note": "narration + Pietro's clips, outro excluded"}
    bad = [b for b in safe_log if b[0] < SX0 - 1 or b[1] < SY0 - 1 or b[2] > SX1 + 1 or b[3] > SY1 + 1]
    c["safe_zone"] = {"ok": not bad, "violations": [list(map(lambda v: round(v) if isinstance(v, float) else v, b))
                                                    for b in bad[:5]]}
    srt = (out / "captions.srt").read_text(encoding="utf-8")
    cue_ok = all(len(line.split()) <= 6 for line in srt.splitlines() if line and not line[0].isdigit())
    srt_words = [w for line in srt.splitlines() if line and not line[0].isdigit() for w in line.split()]
    parts = []
    for i, b in enumerate(script["beats"]):
        parts.append(b["say"] + (" Follow for more." if i == len(script["beats"]) - 1 else ""))
        if b["visual"].get("reveal_say"):
            parts.append(b["visual"]["reveal_say"])
    spoken = " ".join(parts).split()
    c["captions_file"] = {"ok": cue_ok and srt_words == spoken, "cues_max_6_words": cue_ok,
                          "matches_narration": srt_words == spoken}
    shown = [w["w"] for ph in tl["phrases"] for w in ph["words"]]
    c["on_screen_equals_spoken"] = {"ok": shown == spoken}
    pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json",
                                    str(out / "reel.mp4")], capture_output=True, text=True).stdout)
    vs = next(s for s in pr["streams"] if s["codec_type"] == "video")
    au = next(s for s in pr["streams"] if s["codec_type"] == "audio")
    fps = eval(vs["r_frame_rate"])
    size_mb = int(pr["format"]["size"]) / 1e6
    c["format"] = {"ok": vs["codec_name"] == "h264" and vs["width"] == W and vs["height"] == H and abs(fps - 30) < 0.01
                   and au["codec_name"] == "aac" and int(au["sample_rate"]) == SR and au["channels"] == 2
                   and 1 < size_mb < 100,
                   "video": f"{vs['codec_name']} {vs['width']}x{vs['height']} {fps:.0f}fps",
                   "audio": f"{au['codec_name']} {au['sample_rate']} Hz {au['channels']}ch", "size_mb": round(size_mb, 1)}
    c["narrator_locked"] = {"ok": BRAND["narrator"]["voice"] == "af_heart", "voice": "Kokoro af_heart @ 0.9"}
    prev = json.loads(STATE.read_text()).get("prev_video") if STATE.exists() else None
    c["music"] = {"ok": tl["music"]["id"] != prev, "track": tl["music"]["id"], "offset_s": tl["music"]["offset"],
                  "previous_video_track": prev}
    if STATE.exists():
        stt = json.loads(STATE.read_text())
        stt["prev_video"] = tl["music"]["id"]
        STATE.write_text(json.dumps(stt, indent=1))
    qc["passed"] = all(v["ok"] for v in c.values())
    qc["duration_s"] = round(tl["total"], 2)
    return qc


if __name__ == "__main__":
    a = sys.argv[1:]
    res = render(a[0], a[1], a[2], stills="--stills" in a)
    print(json.dumps(res, indent=1))
    sys.exit(0 if res["passed"] else 1)
