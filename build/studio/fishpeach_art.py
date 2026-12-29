"""Original illustrated fish and peaches (29 Dec 2026), for "pesce o pesche?" (SC = sh, SCH = sk): a plump silver-blue
fish in side view (scales, gill line, fins, a round eye) and a ripe peach with its crease, red blush and a green leaf.
Premultiplied float RGBA sprites, shaded with the studio light like the Peperoni and Natale art."""
import math

import cv2
import numpy as np

from ibi_studio import noise2, premul, shade
from xmas_art import _bevel

SILVER = (196, 210, 222)
BACK = (60, 98, 140)
FIN = (90, 120, 160)


def _mask(draw, h, w, ss=4):
    m = np.zeros((h * ss, w * ss), np.uint8)
    draw(m, ss)
    return cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255


def _poly(m, pts, ss):
    cv2.fillPoly(m, [np.round(np.array(pts, np.float32) * ss).astype(np.int32)], 255, cv2.LINE_AA)


def fish(seed=5):
    """Side view, head to the left. Sprite 640 x 340."""
    w, h = 640, 340
    cx, cy = 290, 172
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    # body: a lens shape (two arcs) from the snout (x 40) to the tail root (x 500)
    def body_draw(m, ss):
        top = [(x, cy - 118 * math.sin(math.pi * ((x - 40) / 460)) ** 0.8) for x in np.linspace(40, 500, 60)]
        bot = [(x, cy + 104 * math.sin(math.pi * ((x - 40) / 460)) ** 0.8) for x in np.linspace(500, 40, 60)]
        _poly(m, top + bot, ss)
        cv2.ellipse(m, (int(70 * ss), int(cy * ss)), (int(40 * ss), int(36 * ss)), 0, 0, 360, 255, -1, cv2.LINE_AA)
    body = _mask(body_draw, h, w)

    def tail_draw(m, ss):
        _poly(m, [(480, cy - 14), (612, cy - 118), (590, cy), (612, cy + 112), (480, cy + 16)], ss)
    tail = _mask(tail_draw, h, w)

    def dorsal_draw(m, ss):
        _poly(m, [(210, cy - 106), (260, cy - 158), (380, cy - 140), (400, cy - 86)], ss)
    dorsal = _mask(dorsal_draw, h, w)

    def belly_draw(m, ss):
        _poly(m, [(300, cy + 90), (350, cy + 140), (410, cy + 128), (400, cy + 72)], ss)
        _poly(m, [(160, cy + 84), (190, cy + 128), (236, cy + 112), (220, cy + 70)], ss)
    belly = _mask(belly_draw, h, w)

    def pect_draw(m, ss):
        _poly(m, [(168, cy + 12), (236, cy + 4), (250, cy + 50), (196, cy + 46)], ss)
    pect = _mask(pect_draw, h, w)

    # fins: soft blue with rays
    rays = 0.5 + 0.5 * np.sin((xx * 0.8 + yy * 0.6) * 0.5)
    colF = np.zeros((h, w, 3), np.float32) + np.array(FIN, np.float32)
    colF *= (0.88 + 0.16 * rays)[..., None]
    fins = np.clip(tail + dorsal + belly, 0, 1)
    colF = shade(_bevel(fins, 10) * 8, colF, amb=0.7, dif=0.4, spec=0.3, shin=20)
    # body: dark blue back fading to silver belly, scale pattern, gill line, side stripe
    v = np.clip((yy - (cy - 110)) / 220, 0, 1)
    col = np.array(BACK, np.float32) * (1 - v[..., None]) ** 1.2 + np.array(SILVER, np.float32) * (1 - (1 - v[..., None]) ** 1.2)
    col += 30 * np.exp(-((yy - (cy + 40)) / 40) ** 2)[..., None]                 # pale belly
    sc = 18
    sx_ = xx - (yy // (sc * 0.8) % 2) * sc / 2
    du = ((sx_ % sc) - sc / 2) / (sc / 2)
    dv = ((yy % (sc * 0.8)) - sc * 0.4) / (sc * 0.4)
    arc = np.clip(1 - np.abs(np.sqrt(du * du + dv * dv) - 0.9) * 4, 0, 1) * (dv > -0.2)
    scl = arc * (xx > 130) * (xx < 480)
    col *= (1 - 0.07 * scl)[..., None]
    stripe = np.exp(-((yy - (cy - 8 + 0.04 * (xx - cx))) / 5) ** 2) * (xx > 140) * (xx < 480)
    col = col * (1 - 0.35 * stripe[..., None]) + np.array((220, 200, 120), np.float32) * 0.35 * stripe[..., None]
    gill = np.clip(1 - np.abs(np.hypot(xx - 70, (yy - cy) * 0.9) - 92) / 3, 0, 1) * (xx > 120) * (np.abs(yy - cy) < 70)
    col *= (1 - 0.45 * gill)[..., None]
    col += noise2((h, w), 1.0, seed)[..., None] * 3
    hb = _bevel(body, 70) * 1.0 + 0.06 * scl - 0.2 * gill
    col = shade(hb * 9, col, amb=0.68, dif=0.42, spec=0.85, shin=36)
    # eye: white ring, dark pupil, catchlight (a fish eye, round and friendly)
    ex, ey = 96, cy - 22
    ew = np.clip(26 - np.hypot(xx - ex, yy - ey) + 0.5, 0, 1)
    ep = np.clip(15 - np.hypot(xx - ex - 3, yy - ey) + 0.5, 0, 1)
    eh = np.clip(5 - np.hypot(xx - ex + 3, yy - ey - 6) + 0.5, 0, 1)
    col = col * (1 - ew[..., None]) + np.array((246, 242, 232), np.float32) * ew[..., None]
    col = col * (1 - ep[..., None]) + np.array((22, 24, 40), np.float32) * ep[..., None]
    col = col * (1 - eh[..., None]) + 255 * eh[..., None]
    # mouth
    mouth = np.exp(-((yy - cy - 8 + 0.25 * (xx - 34)) / 2.2) ** 2) * (xx > 34) * (xx < 62)
    col *= (1 - 0.6 * mouth)[..., None]
    out = premul(colF, fins)
    p = premul(col, body)
    out = out * (1 - p[..., 3:4]) + p
    colP = shade(_bevel(pect, 6) * 8, np.zeros((h, w, 3), np.float32) + np.array((120, 150, 186), np.float32),
                 amb=0.72, dif=0.4, spec=0.4, shin=24)
    p = premul(colP, pect * 0.9)
    out = out * (1 - p[..., 3:4]) + p
    return out


def peach(px=260, seed=7, flip=False):
    """A ripe peach, front three-quarter: round, a crease down one side, red blush, a small leaf. Sprite px x 1.15px."""
    w, h = px, int(px * 1.15)
    R = px * 0.44
    cx, cy = w / 2, h - R - 6
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dx, dy = (xx - cx) / R, (yy - cy) / (R * 0.96)
    d = np.sqrt(dx * dx + dy * dy)
    m = np.clip((1 - d) * R + 0.5, 0, 1)
    # dimple at the top
    m *= 1 - np.clip(1 - np.hypot(xx - cx, yy - (cy - R * 0.98)) / (R * 0.16), 0, 1) ** 2 * 0.9
    crease_x = cx + R * 0.18 * np.sin((yy - cy) / R * 1.2)
    crease = np.exp(-((xx - crease_x) / (R * 0.05)) ** 2) * np.clip(1 - np.abs(dy), 0, 1)
    # colour: warm yellow-orange base, red blush on the light side, speckles
    base = np.array((246, 178, 92), np.float32)
    blush = np.array((206, 58, 54), np.float32)
    bk = np.clip(0.9 - np.hypot(dx + 0.35, dy + 0.15) * 0.75 + noise2((h, w), 30, seed) * 0.12, 0, 1) ** 1.2
    col = base * (1 - bk[..., None]) + blush * bk[..., None]
    col *= (1 - 0.22 * crease)[..., None]
    col += noise2((h, w), 1.2, seed + 1)[..., None] * 4
    hgt = np.sqrt(np.clip(1 - d * d, 0, 1)) - 0.12 * crease
    col = shade(hgt * 60, col, amb=0.7, dif=0.42, spec=0.12, shin=10)        # velvety: low gloss
    # fuzz rim light
    rim = np.clip(1 - np.abs(d - 0.95) * 14, 0, 1)
    col = col + (255 - col) * 0.12 * rim[..., None]
    out = premul(col, m)
    # leaf and stem
    sx, sy = cx + 2, cy - R * 0.98

    def leaf_draw(mm, ss):
        a = np.linspace(0, math.pi, 30)
        L, Wd = R * 0.95, R * 0.34
        pts = [(sx + L * t / math.pi, sy - L * 0.42 * t / math.pi - Wd * math.sin(t)) for t in a]
        pts += [(sx + L * t / math.pi, sy - L * 0.42 * t / math.pi + Wd * 0.45 * math.sin(t)) for t in a[::-1]]
        _poly(mm, pts, ss)
    lm = _mask(leaf_draw, h, w)
    vein = np.exp(-(((yy - sy) + 0.42 * (xx - sx)) / 2.0) ** 2) * (xx > sx) * lm
    colL = np.zeros((h, w, 3), np.float32) + np.array((70, 136, 62), np.float32)
    colL *= (1 - 0.3 * vein)[..., None]
    colL = shade(_bevel(lm, 8) * 8, colL, amb=0.7, dif=0.4, spec=0.5, shin=30)
    p = premul(colL, lm)
    out = out * (1 - p[..., 3:4]) + p
    stem = _mask(lambda mm, ss: cv2.line(mm, (int(sx * ss), int((sy + 6) * ss)), (int((sx - 4) * ss), int((sy - 16) * ss)),
                                          255, int(7 * ss), cv2.LINE_AA), h, w)
    p = premul(np.zeros((h, w, 3), np.float32) + np.array((96, 66, 40), np.float32), stem)
    out = out * (1 - p[..., 3:4]) + p
    if flip:
        out = out[:, ::-1].copy()
    return out


def poof(t01, R=260, seed=2):
    """A white cartoon puff (ring of soft circles) for the swap; t01 in 0..1 grows and fades."""
    n = int(2 * R + 40)
    c = n / 2
    rng = np.random.default_rng(seed)
    m = np.zeros((n, n), np.float32)
    k = min(1.0, max(0.0, t01))
    rr = R * (0.35 + 0.65 * k)
    for i in range(11):
        a = i / 11 * 2 * math.pi + rng.uniform(-0.2, 0.2)
        r = R * rng.uniform(0.2, 0.3) * (1 - 0.5 * k)
        x, y = c + rr * math.cos(a) * 0.9, c + rr * math.sin(a) * 0.75
        cv2.circle(m, (int(x), int(y)), int(max(1, r)), 1.0, -1, cv2.LINE_AA)
    a = m * (1 - k) ** 1.3 * 0.95
    return premul(np.zeros((n, n, 3), np.float32) + 255, a)
