"""Original illustrated city bus, front view (28 Dec 2026), for "Questo autobus va in centro?": a red bus with an
ivory lower band, a big glass windshield, round headlights, a dark bumper, two wheels peeking out, side mirrors, a
wiper on its own sprite and an amber dot-matrix destination display that can roll from one text to another, row by
row, like the real flip displays. Premultiplied float RGBA sprites, shaded with the studio light like the other art."""
import math

import cv2
import numpy as np
from PIL import Image, ImageDraw

from ibi_studio import font, noise2, premul, shade
from xmas_art import _bevel

BW, BH = 820, 940            # body sprite
X0, X1 = 70, 750             # body sides
RED = (206, 52, 50)
BAND = (246, 238, 222)
GLASS = (150, 186, 206)
AMBER = (255, 178, 54)
DISP = (100, 158, 690, 268)  # destination window in the body sprite (x0, y0, x1, y1)
WIND = (110, 300, 710, 640)  # windshield
PIVOT = (250, 628)           # wiper pivot in the body sprite


def _rr(h, w, x0, y0, x1, y1, r, ss=4):
    m = np.zeros((h * ss, w * ss), np.uint8)
    cv2.rectangle(m, (int((x0 + r) * ss), int(y0 * ss)), (int((x1 - r) * ss), int(y1 * ss)), 255, -1)
    cv2.rectangle(m, (int(x0 * ss), int((y0 + r) * ss)), (int(x1 * ss), int((y1 - r) * ss)), 255, -1)
    for x, y in [(x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)]:
        cv2.circle(m, (int(x * ss), int(y * ss)), int(r * ss), 255, -1, cv2.LINE_AA)
    return cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255


def _disc(h, w, cx, cy, r, ss=4):
    m = np.zeros((h * ss, w * ss), np.uint8)
    cv2.circle(m, (int(cx * ss), int(cy * ss)), int(r * ss), 255, -1, cv2.LINE_AA)
    return cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255


def _ell(h, w, cx, cy, rx, ry, ss=4):
    m = np.zeros((h * ss, w * ss), np.uint8)
    cv2.ellipse(m, (int(cx * ss), int(cy * ss)), (int(rx * ss), int(ry * ss)), 0, 0, 360, 255, -1, cv2.LINE_AA)
    return cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255


def body(seed=28):
    """Everything but the display contents and the wiper."""
    h, w = BH, BW
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    shell = _rr(h, w, X0, 110, X1, 840, 70)
    roof = _rr(h, w, X0 + 30, 96, X1 - 30, 140, 20)
    shell = np.clip(shell + roof, 0, 1)
    band = shell * (yy > 668).astype(np.float32)
    band *= (yy < 800).astype(np.float32)
    wheels = np.clip(_rr(h, w, 130, 800, 260, 925, 26) + _rr(h, w, 560, 800, 690, 925, 26), 0, 1)
    bumper = _rr(h, w, X0 - 12, 790, X1 + 12, 860, 26)
    arms = np.zeros((h * 4, w * 4), np.uint8)
    for sgn in (-1, 1):
        cx = 410 + sgn * 345
        pts = np.array([[cx, 220], [cx + sgn * 34, 214], [cx + sgn * 46, 260]], np.float32) * 4
        cv2.polylines(arms, [np.round(pts).astype(np.int32)], False, 255, 7 * 4, cv2.LINE_AA)
    arms = cv2.resize(arms, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    mirrors = np.clip(_rr(h, w, 18, 238, 58, 352, 18) + _rr(h, w, w - 58, 238, w - 18, 352, 18), 0, 1)
    disp = _rr(h, w, DISP[0] - 14, DISP[1] - 14, DISP[2] + 14, DISP[3] + 14, 22)
    win = _rr(h, w, *WIND, 40)
    lights = [(170, 730, 40), (262, 730, 30), (650, 730, 40), (558, 730, 30)]
    lamp = np.zeros((h, w), np.float32)
    rings = np.zeros((h, w), np.float32)
    for x, y, r in lights:
        lamp = np.maximum(lamp, _disc(h, w, x, y, r))
        rings = np.maximum(rings, _disc(h, w, x, y, r + 9))
    grille = np.zeros((h, w), np.float32)
    for i in range(4):
        grille = np.maximum(grille, _rr(h, w, 350, 694 + i * 15, 470, 701 + i * 15, 4))
    m = np.clip(shell + wheels + bumper + arms + mirrors, 0, 1)

    col = np.zeros((h, w, 3), np.float32) + np.array(RED, np.float32)
    col += noise2((h, w), 1.0, seed)[..., None] * 3
    col = col * (1 - band[..., None]) + np.array(BAND, np.float32) * band[..., None]
    dark = np.array((40, 40, 48), np.float32)
    for part in (wheels, arms, mirrors):
        col = col * (1 - part[..., None]) + dark * part[..., None]
    col = col * (1 - bumper[..., None]) + np.array((58, 58, 66), np.float32) * bumper[..., None]
    col = col * (1 - disp[..., None]) + np.array((26, 24, 28), np.float32) * disp[..., None]
    # glass: a cool vertical gradient with two diagonal reflections
    g = np.array(GLASS, np.float32) * (1.08 - 0.22 * ((yy - WIND[1]) / (WIND[3] - WIND[1])))[..., None]
    streak = ((np.abs(((xx + yy * 0.7) % 520) - 150) < 34) | (np.abs(((xx + yy * 0.7) % 520) - 230) < 12))
    g = g + streak[..., None].astype(np.float32) * 38
    col = col * (1 - win[..., None]) + g * win[..., None]
    col = col * (1 - rings[..., None]) + np.array((150, 150, 160), np.float32) * rings[..., None]
    col = col * (1 - lamp[..., None]) + np.array((250, 246, 228), np.float32) * lamp[..., None]
    col = col * (1 - grille[..., None]) + np.array((70, 66, 74), np.float32) * grille[..., None]

    height = (_bevel(m, 40) * 1.0 + _bevel(wheels, 14) * 0.3 + _bevel(rings, 8) * 0.4 + _bevel(lamp, 20) * 0.5
              - 0.25 * _bevel(win, 10) - 0.25 * _bevel(disp, 8) + _bevel(bumper, 14) * 0.4)
    col = shade(cv2.GaussianBlur(height * 12, (0, 0), 0.8), col, amb=0.72, dif=0.36, spec=0.5, shin=34)
    # route plate on the band: a small navy "IBI" badge (house mark)
    im = Image.new("L", (w * 2, h * 2), 0)
    ImageDraw.Draw(im).text((2 * 410, 2 * 776), "IBI", font=font("black", 44), fill=255, anchor="mm")
    tm = cv2.resize(np.asarray(im, np.float32) / 255, (w, h), interpolation=cv2.INTER_AREA)
    col = col * (1 - tm[..., None]) + np.array((24, 36, 82), np.float32) * tm[..., None]
    return premul(col, m)


DOT = 9                      # dot pitch in sprite px
DW = (DISP[2] - DISP[0]) // DOT
DH = (DISP[3] - DISP[1]) // DOT


def _dots(s):
    """Binary dot grid (DH x DW) of a display text, rendered at dot resolution and centred."""
    im = Image.new("L", (DW * 8, DH * 8), 0)
    ImageDraw.Draw(im).text((DW * 4, DH * 4 + 4), s, font=font("black", int(DH * 8 * 0.92)), fill=255, anchor="mm")
    g = cv2.resize(np.asarray(im, np.float32) / 255, (DW, DH), interpolation=cv2.INTER_AREA)
    return (g > 0.42).astype(np.float32)


_DC = {}


def display(a, b, k, bright=1.0):
    """Display contents rolling from text a (k = 0) to text b (k = 1), whole dot rows at a time.
    Returns a sprite the size of the window (blit it at the window centre)."""
    gap = 3
    n = DH + gap
    off = int(round(k * n))
    key = (a, b, off, round(bright, 2))
    if key in _DC:
        return _DC[key]
    tall = np.vstack([_dots(a), np.zeros((gap, DW), np.float32), _dots(b)])
    g = tall[off:off + DH]
    w, h = DISP[2] - DISP[0], DISP[3] - DISP[1]
    mask = np.zeros((h * 2, w * 2), np.uint8)
    off_ = np.zeros_like(mask)
    for r in range(DH):
        for c in range(DW):
            cx, cy = 2 * (c * DOT + DOT / 2 + (w - DW * DOT) / 2), 2 * (r * DOT + DOT / 2 + (h - DH * DOT) / 2)
            cv2.circle(mask if g[r, c] > 0 else off_, (int(cx), int(cy)), int(DOT * 0.82), 255, -1, cv2.LINE_AA)
    on = cv2.resize(mask, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    of = cv2.resize(off_, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    halo = cv2.GaussianBlur(on, (0, 0), 4) * 0.6 * bright
    col = (np.array(AMBER, np.float32) * on[..., None] * bright + np.array((60, 46, 30), np.float32) * of[..., None]
           + np.array(AMBER, np.float32) * (halo * (1 - on))[..., None])
    a_ = np.clip(on * bright + of * 0.9 + halo, 0, 1)
    spr = np.dstack([np.clip(col, 0, 255), a_]).astype(np.float32)
    if len(_DC) > 400:
        _DC.clear()
    _DC[key] = spr
    return spr


def wiper(L=330):
    """A wiper blade on its arm, pointing up, pivot at the sprite centre."""
    n = 2 * L + 20
    ss = 4
    m = np.zeros((n * ss, n * ss), np.uint8)
    c = n / 2
    cv2.line(m, (int(c * ss), int(c * ss)), (int(c * ss), int((c - L + 20) * ss)), 255, 9 * ss, cv2.LINE_AA)
    cv2.line(m, (int((c - 6) * ss), int((c - L * 0.35) * ss)), (int((c - 6) * ss), int((c - L) * ss)), 255, 14 * ss,
             cv2.LINE_AA)
    cv2.circle(m, (int(c * ss), int(c * ss)), 16 * ss, 255, -1, cv2.LINE_AA)
    m = cv2.resize(m, (n, n), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    col = np.zeros((n, n, 3), np.float32) + np.array((34, 34, 40), np.float32)
    col = shade(_bevel(m, 6) * 8, col, amb=0.8, dif=0.3, spec=0.5, shin=30)
    return premul(col, m)


def glow(w=300, h=300, colr=(255, 236, 170)):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = ((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2
    a = np.clip(1 - d, 0, 1) ** 2 * 0.7
    return premul(np.zeros((h, w, 3), np.float32) + np.array(colr, np.float32), a)


LIGHTS = [(170, 730), (262, 730), (650, 730), (558, 730)]
