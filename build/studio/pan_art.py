"""Original illustrated panettone artwork (24 Dec 2026): a whole panettone in its fluted paper case, a cut slice
(golden crumb, raisins, candied peel) and a white plate with a navy rim. Premultiplied float RGBA sprites, shaded
with the studio light like the Peperoni art."""
import math
import sys

import cv2
import numpy as np

sys.path.insert(0, "/home/claude/xmas")
from ibi_studio import GOLD, NAVY, noise2, paper, premul, shade
from xmas_art import _bevel

CRUMB = (244, 206, 118)
CRUST = (150, 86, 34)


def _fill(n_h, n_w, pts, ss=4):
    m = np.zeros((n_h * ss, n_w * ss), np.uint8)
    cv2.fillPoly(m, [np.round(np.array(pts) * ss).astype(np.int32)], 255, cv2.LINE_AA)
    return cv2.resize(m, (n_w, n_h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255


def _raisins(col, height, mask, rng, n, rmin, rmax):
    h, w = mask.shape
    for _ in range(n):
        x, y = rng.uniform(0, w), rng.uniform(0, h)
        if mask[int(min(h - 1, y)), int(min(w - 1, x))] < 0.9:
            continue
        r = rng.uniform(rmin, rmax)
        kind = rng.random()
        c = (88, 40, 52) if kind < 0.6 else ((236, 132, 40) if kind < 0.85 else (120, 160, 60))
        if kind < 0.6:
            cv2.ellipse(col, (int(x * 4), int(y * 4)), (int(r * 4), int(r * 0.75 * 4)), rng.uniform(0, 180), 0, 360, c, -1,
                        cv2.LINE_AA, 2)
        else:
            s = r * 0.9
            cv2.rectangle(col, (int((x - s) * 4), int((y - s) * 4)), (int((x + s) * 4), int((y + s) * 4)), c, -1, cv2.LINE_AA, 2)
        cv2.circle(height, (int(x), int(y)), int(r), -0.05, -1, cv2.LINE_AA)


def panettone(w=520):
    """Front view: dome above a fluted brown paper case. Returns premultiplied RGBA."""
    hc, hd = int(w * 0.50), int(w * 0.50)                    # case height, dome height
    H = hc + hd + 20
    W = w + 40
    rng = np.random.default_rng(5)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    cx = W / 2
    # dome: half ellipse that overhangs the case a little, with a cross cut and a darker baked top
    dome = np.clip((1 - ((xx - cx) / (w * 0.53)) ** 2 - ((yy - (hd + 14)) / hd) ** 2) * 40, 0, 1) * (yy < hd + 34)
    case_pts = [(20, hd + 14), (W - 20, hd + 14), (W - 34, H - 6), (34, H - 6)]
    case = _fill(H, W, case_pts)
    a = np.maximum(dome, case)
    col = np.zeros((H, W, 3), np.float32) + np.array(CRUST, np.float32)
    nz = noise2((H, W), 14, 3)
    top = np.clip(1 - (yy / (hd + 14)), 0, 1)
    col = col * (1 - 0.35 * top[..., None]) + np.array((92, 48, 20), np.float32) * (0.35 * top[..., None])
    col += nz[..., None] * 6
    hgt = np.sqrt(np.clip(1 - ((xx - cx) / (w * 0.53)) ** 2 - ((yy - (hd + 14)) / hd) ** 2, 0, 1)) * dome
    # the cross cut on top: two shallow grooves, the opened crust a little lighter
    for ang in (-0.35, 0.35):
        groove = np.exp(-((((xx - cx) * math.cos(ang) + (yy - hd * 0.4) * math.sin(ang)) / 7) ** 2)) * \
            (np.abs((xx - cx)) < w * 0.33) * (yy < hd * 0.75) * dome
        hgt -= groove * 0.12
        col = col * (1 - groove[..., None] * 0.3) + np.array((196, 140, 66), np.float32) * groove[..., None] * 0.3
    sugar = (rng.random((H, W)) > 0.996).astype(np.float32) * dome * top
    col = col * (1 - sugar[..., None]) + 245 * sugar[..., None]
    # paper case: brown-gold flutes
    flute = 0.5 + 0.5 * np.cos((xx - cx) / 13.0)
    pc = np.array((196, 150, 72), np.float32) * (0.82 + 0.25 * flute[..., None])
    col = col * (1 - case[..., None]) + pc * case[..., None]
    band = case * (np.abs(yy - (hd + 14 + hc * 0.42)) < 16)
    col = col * (1 - band[..., None]) + np.array((178, 36, 46), np.float32) * band[..., None]          # red ribbon band
    gl = case * (np.abs(yy - (hd + 14 + hc * 0.42)) < 3)
    col = col * (1 - gl[..., None]) + np.array(GOLD, np.float32) * gl[..., None]
    hgt += case * (0.25 + 0.04 * flute) + band * 0.05
    col = shade(cv2.GaussianBlur(hgt, (0, 0), 1.5) * 30, col, amb=0.7, dif=0.42, spec=0.25, shin=30)
    return premul(col, a)


def slice_(w=300, seed=2):
    """A wedge-shaped slice seen side-on: domed crust on top, crumb with fruit, a strip of paper at the bottom."""
    h = int(w * 0.95)
    pts = [(10, h - 10)]
    for u in np.linspace(0, 1, 30):
        x = 10 + u * (w - 20)
        y = h * 0.18 + (1 - math.sin(u * math.pi)) * h * 0.22
        pts.append((x, y))
    pts.append((w - 10, h - 10))
    m = _fill(h, w, pts)
    rng = np.random.default_rng(seed)
    col = np.zeros((h, w, 3), np.float32) + np.array(CRUMB, np.float32)
    col += noise2((h, w), 3, seed)[..., None] * 8
    height = _bevel(m, 10) * 0.25
    holes = np.clip(noise2((h, w), 2.2, seed + 1) - 1.6, 0, 1)
    col = col * (1 - holes[..., None] * 0.35) + np.array((200, 150, 70), np.float32) * holes[..., None] * 0.35
    height -= holes * 0.06
    _raisins(col, height, m, rng, 26, 6, 11)
    edge = m - cv2.erode((m > 0.5).astype(np.uint8), np.ones((15, 15), np.uint8)).astype(np.float32)
    ys = np.arange(h, dtype=np.float32)[:, None]
    crust = np.clip(edge * (ys < h * 0.62), 0, 1)
    col = col * (1 - crust[..., None]) + np.array(CRUST, np.float32) * crust[..., None]
    paperb = m * (ys > h - 34)
    col = col * (1 - paperb[..., None]) + np.array((196, 150, 72), np.float32) * paperb[..., None]
    col = shade(cv2.GaussianBlur(height, (0, 0), 1.2) * 24, col, amb=0.76, dif=0.34, spec=0.12, shin=20)
    return premul(col, m)


def plate(w=560):
    h = int(w * 0.32)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = ((xx - w / 2) / (w / 2 - 4)) ** 2 + ((yy - h / 2) / (h / 2 - 4)) ** 2
    a = np.clip((1 - d) * 60, 0, 1)
    inner = np.clip((1 - (((xx - w / 2) / (w * 0.33)) ** 2 + ((yy - h / 2) / (h * 0.30)) ** 2)) * 30, 0, 1)
    col = np.zeros((h, w, 3), np.float32) + np.array((250, 248, 242), np.float32)
    rim = np.clip(1 - np.abs(np.sqrt(d) - 0.9) / 0.025, 0, 1)
    col = col * (1 - rim[..., None]) + np.array(NAVY, np.float32) * rim[..., None]
    height = (1 - inner) * 0.3 * a + _bevel(a, 6) * 0.1
    col = shade(cv2.GaussianBlur(height, (0, 0), 2) * 20, col, amb=0.82, dif=0.22, spec=0.4, shin=40)
    col *= (1 - 0.06 * inner[..., None])
    return premul(col, a)
