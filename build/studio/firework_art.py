"""Original illustrated firework rocket and bursts (30 Dec 2026), for "Where, or what time?" (New Year's Eve plans):
a red rocket with ivory candy stripes, a green band with a gold star, a gold nose cone, a wooden guide stick and a curly
fuse; spark sprites; and an inked starburst (red strokes, gold tips) drawn per frame. Premultiplied float RGBA
sprites, shaded with the studio light like the Peperoni and Natale art."""
import math

import cv2
import numpy as np

from ibi_studio import EMPH, GOLD, GREEN, NAVY, comp, noise2, premul, shade
from xmas_art import _bevel

RW, RH = 320, 1000           # rocket sprite
TUBE = (85, 190, 235, 610)   # x0, y0, x1, y1 of the tube in the sprite
FUSE_TIP = (262, 700)        # where the fuse ends (sparks come from here)
STRIPE = (250, 240, 222)
WOOD = (176, 128, 78)


def _m(draw, h, w, ss=4):
    m = np.zeros((h * ss, w * ss), np.uint8)
    draw(m, ss)
    return cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255


def rocket(seed=31):
    h, w = RH, RW
    x0, y0, x1, y1 = TUBE
    cx = (x0 + x1) / 2
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    tube = _m(lambda m, s: cv2.rectangle(m, (x0 * s, y0 * s), (x1 * s, y1 * s), 255, -1), h, w)
    cone = _m(lambda m, s: cv2.fillPoly(m, [np.int32([[x0 * s - 8 * s, y0 * s + 6 * s], [x1 * s + 8 * s, y0 * s + 6 * s],
                                                       [cx * s, 24 * s]])], 255, cv2.LINE_AA), h, w)
    stick = _m(lambda m, s: cv2.rectangle(m, (int((cx - 11) * s), (y1 - 20) * s), (int((cx + 11) * s), 820 * s), 255, -1),
               h, w)

    def fuse_draw(m, s):
        pts = []
        for i in range(40):
            q = i / 39
            pts.append(((x1 - 20 + 50 * q + 14 * math.sin(q * 7)) * s, (y1 - 10 + 90 * q) * s))
        cv2.polylines(m, [np.int32(pts)], False, 255, 7 * s, cv2.LINE_AA)
    fuse = _m(fuse_draw, h, w) * (1 - tube)
    # tube colours: red with diagonal ivory stripes, a navy band and a gold star
    col = np.zeros((h, w, 3), np.float32) + np.array(EMPH, np.float32)
    stripes = (np.sin((xx * 0.9 + yy * 0.55) / 13) > 0.35).astype(np.float32)
    stripes = cv2.GaussianBlur(stripes, (0, 0), 0.8)
    col = col * (1 - stripes[..., None]) + np.array(STRIPE, np.float32) * stripes[..., None]
    band = ((yy > y0 + 40) & (yy < y0 + 150)).astype(np.float32)
    col = col * (1 - band[..., None]) + np.array(GREEN, np.float32) * band[..., None]
    star = np.zeros((h * 4, w * 4), np.uint8)
    pts = []
    for i in range(10):
        r = 40 if i % 2 == 0 else 17
        a = math.radians(-90 + i * 36)
        pts.append(((cx + r * math.cos(a)) * 4, (y0 + 95 + r * math.sin(a)) * 4))
    cv2.fillPoly(star, [np.int32(pts)], 255, cv2.LINE_AA)
    star = cv2.resize(star, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    col = col * (1 - star[..., None]) + np.array(GOLD, np.float32) * star[..., None]
    col += noise2((h, w), 1.0, seed)[..., None] * 3
    u = np.clip((xx - cx) / ((x1 - x0) / 2), -1, 1)
    ht = np.sqrt(np.clip(1 - u * u, 0, 1)) * tube
    colT = shade(ht * 9 + star * 0.5, col, amb=0.68, dif=0.42, spec=0.45, shin=30)
    colC = np.zeros((h, w, 3), np.float32) + np.array((214, 172, 82), np.float32)
    uc = np.clip((xx - cx) / np.maximum(1, (yy - 24) * (x1 - x0 + 16) / 2 / (y0 - 18)), -1, 1)
    colC = shade(np.sqrt(np.clip(1 - uc * uc, 0, 1)) * cone * 8, colC, amb=0.64, dif=0.46, spec=0.9, shin=46)
    colS = np.zeros((h, w, 3), np.float32) + np.array(WOOD, np.float32)
    colS += noise2((h, w), 2, seed + 3)[..., None] * 6
    colS = shade(_bevel(stick, 8) * 8, colS, amb=0.7, dif=0.4, spec=0.2, shin=20)
    colF = shade(_bevel(fuse, 3) * 6, np.zeros((h, w, 3), np.float32) + np.array((70, 60, 54), np.float32), amb=0.8,
                 dif=0.3, spec=0.3, shin=20)
    out = premul(colS, stick)
    for c, a in ((colF, fuse), (colT, tube), (colC, cone * (1 - tube))):
        p = premul(c, a)
        out = out * (1 - p[..., 3:4]) + p
    return out


def spark(px=28, colr=(255, 206, 96)):
    yy, xx = np.mgrid[0:px, 0:px].astype(np.float32)
    d = np.hypot(xx - px / 2, yy - px / 2) / (px / 2)
    a = np.clip(1 - d, 0, 1) ** 1.5
    core = np.clip(1 - d * 2.2, 0, 1)
    col = np.zeros((px, px, 3), np.float32) + np.array(colr, np.float32)
    col = col * (1 - core[..., None]) + np.array((255, 250, 230), np.float32) * core[..., None]
    return premul(col, a)


class Burst:
    """An inked starburst: rays shoot out, droop a little and leave gold tips that twinkle."""

    def __init__(self, n=36, R=380, seed=4, cols=(EMPH, (214, 160, 50))):
        rng = np.random.default_rng(seed)
        self.rays = [(math.radians(i * 360 / n + rng.uniform(-3, 3)), R * rng.uniform(0.82, 1.05), i % 2)
                     for i in range(n)]
        self.cols = cols
        self.tw = rng.uniform(0, 6.28, n)

    def draw(self, img, cx, cy, p, a=1.0):
        """p = seconds since the burst."""
        if p <= 0 or a <= 0:
            return
        grow = 1 - math.exp(-p * 6.5)
        droop = 60 * min(p, 1.2) ** 2
        pad = 520
        x0, y0 = int(cx - pad), int(cy - pad)
        size = 2 * pad
        masks = [np.zeros((size * 2, size * 2), np.uint8) for _ in range(2)]
        tips = np.zeros((size * 2, size * 2), np.uint8)
        for k, (ang, R, c) in enumerate(self.rays):
            r1 = R * grow
            r0 = r1 * (0.35 + 0.3 * min(1.0, p * 1.6))
            ex, ey = r1 * math.cos(ang), r1 * math.sin(ang) + droop
            sx, sy = r0 * math.cos(ang), r0 * math.sin(ang) + droop * 0.4
            wd = 10 if c == 0 else 7
            cv2.line(masks[c], (int((pad + sx) * 2), int((pad + sy) * 2)), (int((pad + ex) * 2), int((pad + ey) * 2)), 255,
                     wd * 2, cv2.LINE_AA)
            tw = 0.6 + 0.4 * math.sin(p * 9 + self.tw[k])
            cv2.circle(tips, (int((pad + ex) * 2), int((pad + ey) * 2)), int((9 + 5 * tw) * 2), 255, -1, cv2.LINE_AA)
        for c in range(2):
            m = cv2.resize(masks[c], (size, size), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
            comp(img, m, self.cols[c], x0, y0, a)
        m = cv2.resize(tips, (size, size), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
        comp(img, m, (222, 176, 70), x0, y0, a)
