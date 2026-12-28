"""Original illustrated spaghetti (28 Dec 2026), for "spaghetti ai funghi" and the G / GH pronunciation lab: a top-down
nest of golden spaghetti, strand by strand, each strand shaded and outlined so the tangle reads, a few parsley flecks,
and separate sliced-mushroom sprites that pop onto it. Served on the house navy plate from peperoni_art.
Premultiplied float RGBA sprites, shaded with the studio light like the Peperoni and Natale art."""
import math

import cv2
import numpy as np

from ibi_studio import noise2, premul, shade
from xmas_art import _bevel

PASTA = (240, 200, 112)
EDGE = (176, 126, 52)


def nest(R=270, seed=11, strands=130):
    """A top-down tangle of spaghetti inside radius R (sprite 2R+40 square, centred)."""
    rng = np.random.default_rng(seed)
    n = 2 * R + 120
    c = n / 2
    ss = 2
    yy0, xx0 = np.mgrid[0:n, 0:n].astype(np.float32) - c
    base = np.clip(R * 0.62 - np.hypot(xx0, yy0) + 0.5, 0, 1)        # a bed of pasta under the strands
    col = np.zeros((n, n, 3), np.float32) + np.array(EDGE, np.float32) * 1.05
    hgt = base * 0.3
    alpha = base.copy()
    for i in range(strands):
        # each strand: an arc around a slightly offset centre, radius wandering, like twirled pasta settling
        ox, oy = rng.normal(0, R * 0.12, 2)
        r0 = R * rng.uniform(0.03, 0.92) ** 0.7
        a0 = rng.uniform(0, 2 * math.pi)
        span = rng.uniform(1.2, 3.4) * (1 if rng.random() < 0.75 else -1)
        k = np.linspace(0, 1, 90)
        th = a0 + span * k
        rr = r0 * (1 + 0.18 * np.sin(k * rng.uniform(2, 5) + rng.uniform(0, 6))) + rng.uniform(-14, 14) * k
        rr = np.minimum(rr, R * 0.97)
        xs, ys = c + ox * 0.5 + rr * np.cos(th), c + oy * 0.5 + rr * np.sin(th)
        pts = np.round(np.stack([xs, ys], 1) * ss).astype(np.int32)
        outer = np.zeros((n * ss, n * ss), np.uint8)
        inner = np.zeros_like(outer)
        cv2.polylines(outer, [pts], False, 255, 13 * ss, cv2.LINE_AA)
        cv2.polylines(inner, [pts], False, 255, 9 * ss, cv2.LINE_AA)
        mo = cv2.resize(outer, (n, n), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
        mi = cv2.resize(inner, (n, n), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
        tint = np.array(PASTA, np.float32) * rng.uniform(0.94, 1.04)
        col = col * (1 - mo[..., None]) + np.array(EDGE, np.float32) * mo[..., None]
        col = col * (1 - mi[..., None]) + tint * mi[..., None]
        prof = _bevel(mo, 5)
        hgt = hgt * (1 - mo) + (prof * 0.9 + i / strands * 0.6) * mo
        alpha = np.maximum(alpha, mo)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32) - c
    d = np.hypot(xx, yy) / R
    mound = np.clip(1 - d * d, 0, 1)
    hgt += mound * 2.2
    col *= (0.8 + 0.2 * mound)[..., None]
    # parsley flecks
    for j in range(26):
        a, r = rng.uniform(0, 2 * math.pi), R * math.sqrt(rng.uniform(0, 0.75))
        x, y = int(c + r * math.cos(a)), int(c + r * math.sin(a))
        m = np.zeros((n, n), np.float32)
        cv2.ellipse(m, (x, y), (int(rng.uniform(4, 8)), int(rng.uniform(2, 4))), rng.uniform(0, 180), 0, 360, 1.0, -1,
                    cv2.LINE_AA)
        col = col * (1 - m[..., None]) + np.array((62, 122, 54), np.float32) * m[..., None]
    col += noise2((n, n), 1.0, seed)[..., None] * 3
    col = shade(cv2.GaussianBlur(hgt * 9, (0, 0), 0.7), col, amb=0.74, dif=0.36, spec=0.55, shin=30)
    return premul(col, alpha)


def mushroom(px=150, seed=3):
    """A sliced mushroom (the classic cross-section: dome cap and stem), brown skin, creamy flesh, faint gills."""
    w, h = px, int(px * 0.92)
    ss = 4
    m = np.zeros((h * ss, w * ss), np.uint8)
    cx = w / 2
    cv2.ellipse(m, (int(cx * ss), int(h * 0.52 * ss)), (int(w * 0.47 * ss), int(h * 0.44 * ss)), 0, 180, 360, 255, -1,
                cv2.LINE_AA)
    cv2.ellipse(m, (int(cx * ss), int(h * 0.52 * ss)), (int(w * 0.47 * ss), int(h * 0.08 * ss)), 0, 0, 180, 255, -1,
                cv2.LINE_AA)
    stem = np.array([[cx - w * 0.16, h * 0.55], [cx + w * 0.16, h * 0.55], [cx + w * 0.19, h * 0.96],
                     [cx - w * 0.19, h * 0.96]], np.float32)
    cv2.fillPoly(m, [np.round(stem * ss).astype(np.int32)], 255, cv2.LINE_AA)
    m = cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    inner = cv2.erode(m, np.ones((9, 9), np.uint8))
    inner = cv2.GaussianBlur(inner, (0, 0), 1.2)
    col = np.zeros((h, w, 3), np.float32) + np.array((128, 84, 50), np.float32)
    flesh = np.array((238, 222, 192), np.float32)
    col = col * (1 - inner[..., None]) + flesh * inner[..., None]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    gills = (np.abs(yy - h * 0.53) < h * 0.05) * inner * (0.5 + 0.5 * np.sin(xx * 0.9))
    col = col * (1 - 0.25 * gills[..., None])
    col += noise2((h, w), 1.0, seed)[..., None] * 3
    col = shade(_bevel(m, 10) * 10, col, amb=0.76, dif=0.34, spec=0.4, shin=26)
    return premul(col, m)


def steam(t, w=420, h=360, seed=0):
    """Three soft wisps rising, as a premultiplied sprite for time t (seconds)."""
    m = np.zeros((h, w), np.float32)
    for i in range(3):
        x0 = w * (0.3 + 0.2 * i)
        ph = t * 1.6 + i * 2.1
        ys = np.linspace(h - 10, 20, 40)
        xs = x0 + 22 * np.sin(ys / 46 + ph) + 8 * np.sin(ys / 17 - ph * 1.3)
        pts = np.round(np.stack([xs, ys], 1) * 2).astype(np.int32)
        layer = np.zeros((h * 2, w * 2), np.uint8)
        cv2.polylines(layer, [pts], False, 255, 22, cv2.LINE_AA)
        layer = cv2.resize(layer, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
        fade = np.clip((np.arange(h)[:, None] - 20) / (h - 30), 0, 1)
        m = np.maximum(m, cv2.GaussianBlur(layer, (0, 0), 6) * (fade * (1 - fade) * 4) ** 0.8)
    a = np.clip(m * 0.55, 0, 1)
    return premul(np.zeros((h, w, 3), np.float32) + 255, a)
