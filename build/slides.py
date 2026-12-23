"""
Carousel (1080x1350 JPEG slides) and Story (1080x1920 JPEG) renderer, same visual system as the
Reels: blue cover, cream lesson slides, Lora for Italian, Inter for English, gold stickers.

    python3 build/slides.py carousel SPEC.json OUT_DIR PREFIX     -> PREFIX-01.jpg ... PREFIX-NN.jpg
    python3 build/slides.py story    SPEC.json OUT_DIR NAME       -> NAME.jpg

Carousel SPEC: {"series": "...", "slides": [ ...slide... ]}, 4 to 8 slides. Slide kinds:
  cover   {"title", "sub"?}
  phrase  {"it", "en", "note"?, "label"?}
  compare {"label"?, "left": {"tag","it","en"}, "right": {"tag","it","en"}}
  list    {"label", "items": [{"it","en"}, ...]}        (2 to 5 items)
  quiz    {"q", "options": [...], "label"?}              (answer on the next slide)
  answer  {"text", "explain"?}
  cta     {"text"}
Story SPEC: {"q", "options": [...], "prev": {"q","answer","why"}?}   (no stickers: API Stories have none)
            self-contained (constitution 23 Dec 2026): {"q", "options", "answer": index, "why", "self_contained": true}
Every slide is checked for size, and text that would overflow raises an error instead of clipping.
"""

import json
import pathlib
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from reel_anim import (BLUE, CREAM, GOLD, HANDLE, M, NAVY, PURE, RULE, SANS, SANS_SB, SERIF, THEMES, WHITE,  # noqa: E402
                       arch, bg_motion, font, sticker, wrap)
import icons  # noqa: E402
import pietro as PIE  # noqa: E402
import scenes  # noqa: E402

SCENE = "piazza"      # illustrated backdrop for this carousel/Story (spec "backdrop", else picked from the theme)


def put_scene(img, top, height=700, fade=160):
    """Illustrated scene across the bottom of the slide, its top edge fading into the background."""
    bd = scenes.backdrop(SCENE, img.width, height, fade)
    img.paste(bd, (0, int(top)), bd)


def put_pietro(img, cx, bottom, height, expr="grin", gesture="wave", phase=0.25):
    im = PIE.render(PIE.State(expr=expr, gesture=gesture, phase=phase), height)
    img.paste(im, (int(cx - im.width / 2), int(bottom - im.height)), im)

THEME = "blue"
PROMOS = [  # booking Stories (owner decision 26 Nov 2026). No prices, no "free", no promises.
    {"title": "Learning Italian before a trip?",
     "body": "Book an intro session with me, Pietro. We talk about your goals and build a plan together.",
     "pics": ["calendar", "bubble", "star"]},
    {"title": "Want a plan, not just phrases?",
     "body": "In a short intro session we look at where you are and where you want to go. Then we build your plan.",
     "pics": ["pin", "arrows", "calendar"]},
    {"title": "Practice with a native speaker",
     "body": "Book an intro session with Pietro. Your level, your goals, your plan.",
     "pics": ["bubble", "heart", "star"]},
]

GIFT_PROMOS = [  # Christmas gift Stories (owner 4 Dec 2026), Mon/Wed/Fri from 5 to 24 Dec. No prices, no "free".
    {"title": "Give the gift of Italian",
     "body": "Lessons with Pietro, a native speaker, for someone planning a trip to Italy. Printable gift card right away.",
     "pics": ["gift", "tree", "star"]},
    {"title": "Still looking for a gift?",
     "body": "Italian lessons with Pietro: for travellers, Italian families and curious beginners.",
     "pics": ["gift", "heart", "star"]},
    {"title": "Un regalo per te",
     "body": "A gift for you: Italian lessons with Pietro, a native speaker. Printable gift card right away.",
     "pics": ["gift", "tree", "heart"]},
]
GIFT_URL = "italianbeforeitaly.github.io/gift"


def colors(kind):
    hero = kind in ("cover", "cta")
    bg = THEMES[THEME]["hero" if hero else "body"]
    dark = bg == BLUE
    return bg, dark, (CREAM if dark else BLUE)


def pics(img, names, cx, cy, size):
    gap = size + 30
    x0 = cx - gap * (len(names) - 1) / 2
    for k, nm in enumerate(names[:3]):
        icons.paste_icon(img, nm, x0 + k * gap, cy, size, 1.0, 0.0, bob=0)

CW, CH = 1080, 1350
SW, SH = 1080, 1920


class Overflow(Exception):
    pass


def block(d, text, f, x, y, width, color, gap=1.22, center=False, limit=None):
    lines = wrap(d, text, f, width)
    for line in lines:
        s = " ".join(line)
        lx = x + (width - d.textlength(s, font=f)) / 2 if center else x
        d.text((lx, y), s, font=f, fill=color)
        y += int(f.size * gap)
    if limit and y > limit:
        raise Overflow(f"text overflows: {text[:40]}...")
    return y


def frame(d, idx, total, dark, w, h):
    """Handle and page number on small white pills, so they stay readable over scenes and Pietro."""
    f = font(SANS_SB, 28)
    for text, right in ((HANDLE, False),) + (((f"{idx}/{total}", True),) if total else ()):
        tw = d.textlength(text, font=f)
        x = w - M - tw if right else M
        d.rounded_rectangle([x - 14, h - 98, x + tw + 14, h - 50], radius=24, fill=(255, 255, 255))
        d.text((x, h - 92), text, font=f, fill=NAVY)


def tag(d, text, x, y, bg, fg):
    f = font(SANS_SB, 30)
    w = d.textlength(text.upper(), font=f) + 36
    d.rounded_rectangle([x, y, x + w, y + 52], radius=10, fill=bg)
    d.text((x + 18, y + 9), text.upper(), font=f, fill=fg)


def carousel_slide(s, idx, total, series):
    kind = s["kind"]
    bg, dark, hfg = colors(kind)
    img = Image.new("RGB", (CW, CH), bg)
    d = ImageDraw.Draw(img)
    bg_motion(d, idx * 7.3, bg)
    if kind not in ("cover", "cta"):                   # owner 28 Nov: an illustration on every slide
        put_scene(img, CH - 560, 700, 300)
    width, limit = CW - 2 * M, CH - 130
    if kind == "cover" and s.get("pietro", True):          # scene cover (owner 28 Nov: more visual)
        tag(d, series, M, 110, CREAM if dark else BLUE, BLUE if dark else CREAM)
        tsize = 100 if len(s["title"]) <= 40 else 88
        y = block(d, s["title"], font(SERIF, tsize, 600), M, 250, width, hfg, limit=700)
        if s.get("sub"):
            y = block(d, s["sub"], font(SANS, 44), M, y + 24, width, hfg, limit=760)
        put_scene(img, max(640, y + 10))
        put_pietro(img, CW - 250, CH + 30, 500)
        sticker(img, "swipe", 200, CH - 150, 1.0, angle=-6)
    elif kind == "cover":
        tag(d, series, M, 110, CREAM if dark else BLUE, BLUE if dark else CREAM)
        has = bool(s.get("pics"))
        arch(d, M + 60, 330 if has else 420, 60, 1.0, hfg, 8)
        y = block(d, s["title"], font(SERIF, 100, 600), M, 430 if has else 520, width, hfg,
                  limit=900 if has else limit)
        if s.get("sub"):
            y = block(d, s["sub"], font(SANS, 44), M, y + 30, width, hfg, limit=950 if has else limit)
        if s.get("pietro", True):
            put_pietro(img, CW - 250, CH + 20, 470)
            if has:
                pics(img, s["pics"][:2], 250, 1090, 170)
            sticker(img, "swipe", 230, CH - 150, 1.0, angle=-6)
        else:
            if has:
                pics(img, s["pics"], 400, 1110, 190)
            sticker(img, "swipe", CW - 190, CH - 220, 1.0, angle=-6)
    elif kind == "phrase":
        tag(d, s.get("label", "Say it like this"), M, 110, BLUE, CREAM)
        y = block(d, s["it"], font(SERIF, 88, 600), M, 300, width, BLUE, limit=limit)
        d.line([M, y + 30, M + 160, y + 30], fill=GOLD, width=6)
        y = block(d, s["en"], font(SANS_SB, 52), M, y + 70, width, NAVY, limit=limit)
        if s.get("note"):
            y = block(d, s["note"], font(SANS, 40), M, y + 50, width, NAVY, gap=1.35, limit=limit)
        if s.get("pics") and y < CH - 480:            # room left: one big illustration as well
            icons.paste_icon(img, s["pics"][0], CW - M - 150, CH - 330, 280, 1.0, 0.0, bob=0)
        if s.get("pietro", True) and y < CH - 470:    # Pietro saying it
            put_pietro(img, 260, CH + 30, min(470, CH - y - 40), "talk", "none")
    elif kind == "compare":
        tag(d, s.get("label", "Compare"), M, 110, BLUE, CREAM)
        y = 250
        for side in ("left", "right"):                 # cards sized to their text, leaving room for a scene
            c = s[side]
            fi, fe = font(SERIF, 66, 600), font(SANS, 38)
            h = 100 + len(wrap(d, c["it"], fi, width - 60)) * 80 + len(wrap(d, c["en"], fe, width - 60)) * 48 + 30
            h = max(250, min(h, 400))
            d.rounded_rectangle([M, y, CW - M, y + h], radius=28, fill=WHITE, outline=RULE, width=3)
            tag(d, c["tag"], M + 30, y + 28, GOLD, NAVY)
            yy = block(d, c["it"], fi, M + 30, y + 100, width - 60, BLUE, limit=y + h - 10)
            block(d, c["en"], fe, M + 30, yy + 6, width - 60, NAVY, limit=y + h - 10)
            y += h + 30
    elif kind == "list":
        tag(d, s["label"], M, 110, BLUE, CREAM)
        y = 230
        for item in s["items"]:
            y = block(d, item["it"], font(SERIF, 64, 600), M, y, width, BLUE, limit=limit)
            y = block(d, item["en"], font(SANS, 40), M, y + 2, width, NAVY, limit=limit) + 34
    elif kind == "quiz":
        tag(d, s.get("label", "Quick quiz"), M, 110, GOLD, NAVY)
        y = block(d, s["q"], font(SERIF, 72, 600), M, 260, width, BLUE, limit=limit) + 40
        for k, opt in enumerate(s["options"]):
            d.rounded_rectangle([M, y, CW - M, y + 130], radius=24, fill=WHITE, outline=BLUE, width=3)
            d.text((M + 36, y + 34), f"{'ABCD'[k]}", font=font(SANS_SB, 50), fill=GOLD)
            d.text((M + 110, y + 32), opt, font=font(SERIF, 56, 600), fill=BLUE)
            y += 160
        if y > limit:
            raise Overflow("quiz options overflow")
        y = block(d, "Answer on the next slide", font(SANS, 36), M, y + 10, width, NAVY)
        if s.get("pietro", True) and y < CH - 430:
            put_pietro(img, CW - 240, CH + 30, min(440, CH - y - 30), "think", "think")
    elif kind == "answer":
        tag(d, "Answer", M, 110, GOLD, NAVY)
        y = block(d, s["text"], font(SERIF, 84, 600), M, 300, width, BLUE, limit=limit)
        if s.get("explain"):
            y = block(d, s["explain"], font(SANS, 44), M, y + 40, width, NAVY, gap=1.35, limit=limit)
        if s.get("pietro", True) and y < CH - 430:
            from reel_anim import confetti
            confetti(d, CW // 2, CH - 300, 0.55)
            put_pietro(img, CW // 2, CH + 30, min(460, CH - y - 30), "grin", "celebrate")
    elif kind == "cta" and s.get("pietro", True):          # scene + Pietro, like the cover
        arch(d, CW // 2, 250, 80, 1.0, hfg, 9)
        y = block(d, s["text"], font(SERIF, 80, 600), M, 360, width, hfg, center=True, limit=720)
        y = block(d, "New lessons every day · Pietro's native audio in the Reels", font(SANS, 34), M, y + 30,
                  width, hfg, center=True, limit=800)
        put_scene(img, max(660, y + 10))
        put_pietro(img, CW // 2, CH + 30, 500, "grin", "thumbs")
    elif kind == "cta":
        arch(d, CW // 2, 470, 90, 1.0, hfg, 9)
        y = block(d, s["text"], font(SERIF, 84, 600), M, 600, width, hfg, center=True, limit=limit)
        y = block(d, "New lesson every day · Pietro's native audio in the Reels", font(SANS, 34), M, y + 40, width,
                  hfg, center=True)
        if s.get("pietro", True) and y < CH - 420:
            put_pietro(img, CW // 2, CH + 20, min(440, CH - y - 40), "grin", "thumbs")
    else:
        raise ValueError(f"unknown slide kind {kind}")
    if s.get("pics") and kind != "cover":            # small pictures in the top-right corner, clear of the text
        names = s["pics"][:2]
        for k, nm in enumerate(reversed(names)):
            icons.paste_icon(img, nm, CW - M - 60 - k * 140, 136, 120, 1.0, 0.0, bob=0)
    frame(d, idx, total if not (kind == "cover" and s.get("pietro", True)) else 0, dark, CW, CH)
    return img


def story(spec):
    bg = THEMES[THEME]["body"]
    img = Image.new("RGB", (SW, SH), bg)
    d = ImageDraw.Draw(img)
    bg_motion(d, 3.0, bg)
    width = SW - 2 * M
    top, limit = 250, 1650                      # keep clear of the Story header and reply bar
    d.rectangle([0, 0, SW, 210], fill=BLUE)
    d.text((M, 120), "Daily Italian challenge", font=font(SANS_SB, 40), fill=CREAM)
    if spec.get("pic"):
        icons.paste_icon(img, spec["pic"], SW - M - 70, 112, 140, 1.0, 0.0, bob=0)
    y = top
    if spec.get("prev"):
        p = spec["prev"]
        tag(d, "Yesterday's answer", M, y, GOLD, NAVY)
        y = block(d, f"{p['q']} Answer: {p['answer']}", font(SERIF, 52, 600), M, y + 80, width, BLUE, limit=limit)
        if p.get("why"):
            y = block(d, p["why"], font(SANS, 38), M, y + 10, width, NAVY, limit=limit)
        d.line([M, y + 40, SW - M, y + 40], fill=RULE, width=3)
        y += 90
    tag(d, "Today's question", M, y, BLUE, CREAM)
    y = block(d, spec["q"], font(SERIF, 76, 600), M, y + 90, width, BLUE, limit=limit) + 40
    for k, opt in enumerate(spec["options"]):
        d.rounded_rectangle([M, y, SW - M, y + 140], radius=26, fill=WHITE, outline=BLUE, width=3)
        d.text((M + 40, y + 38), "ABCD"[k], font=font(SANS_SB, 54), fill=GOLD)
        d.text((M + 120, y + 36), opt, font=font(SERIF, 60, 600), fill=BLUE)
        y += 170
    if y > limit:
        raise Overflow("story overflows")
    if spec.get("self_contained"):              # constitution 23 Dec 2026: the answer is in the same Story
        y = block(d, "Guess first, then read on.", font(SANS, 38), M, y + 10, width, NAVY)
        d.line([M, y + 30, SW - M, y + 30], fill=RULE, width=3)
        tag(d, "Answer", M, y + 60, GOLD, NAVY)
        y = block(d, f"{'ABCD'[spec['answer']]}: {spec['options'][spec['answer']]}", font(SERIF, 58, 600), M, y + 140,
                  width, BLUE, limit=limit)
        if spec.get("why"):
            y = block(d, spec["why"], font(SANS, 38), M, y + 10, width, NAVY, limit=limit)
    else:
        y = block(d, "Answer tomorrow. Follow so you don't miss it.", font(SANS, 38), M, y + 20, width, NAVY)
    if y > limit:
        raise Overflow("story overflows")
    if y < SH - 560:                                   # illustrated scene along the bottom
        put_scene(img, max(y + 20, SH - 700))
        hf = font(SANS_SB, 34)
        hw = d.textlength(HANDLE, font=hf)
        d.rounded_rectangle([M - 14, SH - 212, M + hw + 14, SH - 156], radius=28, fill=(255, 255, 255))
        d.text((M, SH - 204), HANDLE, font=hf, fill=NAVY)
    else:
        d.text((M, SH - 200), HANDLE, font=font(SANS, 34), fill=NAVY)
    return img


def promo_story(spec):
    """Booking Story: blue, bold, one action (link in bio)."""
    gift = spec.get("gift", False)
    v = (GIFT_PROMOS if gift else PROMOS)[spec.get("variant", 0) % 3]
    img = Image.new("RGB", (SW, SH), BLUE)
    d = ImageDraw.Draw(img)
    bg_motion(d, 5.0 + spec.get("variant", 0), BLUE)
    width = SW - 2 * M
    tag(d, "Christmas gift" if gift else "1:1 with Pietro", M, 260, GOLD, NAVY)
    y = block(d, v["title"], font(SERIF, 104, 600), M, 360, width, CREAM, limit=900)
    y = block(d, v["body"], font(SANS, 50), M, y + 40, width, CREAM, gap=1.35, limit=1150)
    if spec.get("pietro", True):
        put_pietro(img, SW // 2 + 150, 1510, 560, "grin", "point_up", 0.1)
        pics(img, v["pics"][:2], 260, 1300, 170)
    else:
        pics(img, v["pics"], SW // 2, 1300, 200)
    d.rounded_rectangle([SW / 2 - 300, 1520, SW / 2 + 300, 1650], radius=65, fill=GOLD, outline=NAVY, width=4)
    f = font(SANS_SB, 58)
    d.text((SW / 2 - d.textlength("Link in bio", font=f) / 2, 1552), "Link in bio", font=f, fill=NAVY)
    if gift:
        fu = font(SANS_SB, 42)
        d.text((SW / 2 - d.textlength(GIFT_URL, font=fu) / 2, 1700), GIFT_URL, font=fu, fill=CREAM)
        d.text((M, SH - 150), HANDLE, font=font(SANS, 34), fill=CREAM)
    else:
        d.text((M, SH - 200), HANDLE, font=font(SANS, 34), fill=CREAM)
    return img


def main(argv):
    mode, spec, out, name = argv[1], json.loads(pathlib.Path(argv[2]).read_text()), pathlib.Path(argv[3]), argv[4]
    out.mkdir(parents=True, exist_ok=True)
    global THEME, SCENE
    THEME = spec.get("theme", "blue")
    first = (spec.get("slides") or [{}])[0]
    SCENE = spec.get("backdrop") or scenes.pick(" ".join(str(x) for x in (
        spec.get("series", ""), first.get("title", ""), first.get("sub", ""), spec.get("q", ""))))
    if mode == "carousel":
        slides = spec["slides"]
        if not 4 <= len(slides) <= 8:
            raise SystemExit("carousel needs 4 to 8 slides")
        files = []
        for i, s in enumerate(slides, 1):
            img = carousel_slide(s, i, len(slides), spec["series"])
            assert img.size == (CW, CH)
            path = out / f"{name}-{i:02d}.jpg"
            img.save(path, quality=90)
            files.append(path.name)
        print(" ".join(files))
    elif mode in ("story", "promo"):
        img = story(spec) if mode == "story" else promo_story(spec)
        assert img.size == (SW, SH)
        img.save(out / f"{name}.jpg", quality=90)
        print(f"{name}.jpg")


if __name__ == "__main__":
    main(sys.argv)
