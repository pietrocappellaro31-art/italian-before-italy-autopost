"""Original illustrated gift bag (25 Dec 2026): a green paper gift bag with cream dots and gold stars, folded rim,
gold grommets, twisted red rope handles, a hanging gift tag and tissue paper. Premultiplied float RGBA sprites,
shaded with the studio light like the Peperoni and Natale art."""
import math

import cv2
import numpy as np

from ibi_studio import EMPH, GOLD, noise2, paper, premul, shade
from xmas_art import _bevel, _rrect

BAG = (34, 104, 74)
ROPE = (184, 36, 44)


def _pattern(h, w, seed, base=BAG):
    col = np.zeros((h, w, 3), np.float32) + np.array(base, np.float32)
    col += noise2((h, w), 1.0, seed)[..., None] * 3 + noise2((h, w), 70, seed + 1)[..., None] * 5
    cell = 70
    for j, y in enumerate(range(-cell, h + cell, cell)):
        for i, x in enumerate(range(-cell, w + cell, cell)):
            ox = x + (cell / 2 if j % 2 else 0)
            if (i + j) % 2 == 0:
                pts = []
                for k in range(10):
                    a = -math.pi / 2 + k * math.pi / 5
                    r = 14 if k % 2 == 0 else 6
                    pts.append((ox + r * math.cos(a), y + r * math.sin(a)))
                cv2.fillPoly(col, [np.round(np.array(pts) * 8).astype(np.int32)], (230, 194, 102), cv2.LINE_AA, 3)
            else:
                cv2.circle(col, (int(ox * 8), int(y * 8)), 6 * 8, (246, 234, 212), -1, cv2.LINE_AA, 3)
    return col


def bag_body(w=520, h=560, seed=11):
    """Front of the bag; returns the sprite and the x positions of the two grommets (handle feet)."""
    m = _rrect(h, w, 6)
    col = _pattern(h, w, seed)
    xx = np.arange(w, dtype=np.float32)
    yy = np.arange(h, dtype=np.float32)
    rim = 54
    band = (yy < rim).astype(np.float32)[:, None] * np.ones((1, w), np.float32)
    col = col * (1 - band[..., None]) + np.array((28, 88, 62), np.float32) * band[..., None] + \
        noise2((h, w), 1.0, seed + 5)[..., None] * 2 * band[..., None]
    height = _bevel(m, 10) * 0.35 + band * 0.12
    # side gusset folds and the bottom fold, as soft creases in the height map
    height -= 0.10 * (np.exp(-((xx - 34) / 10) ** 2) + np.exp(-((xx - (w - 34)) / 10) ** 2))[None, :]
    height -= 0.06 * np.exp(-((yy - (h - 70)) / 8) ** 2)[:, None]
    height += 0.04 * np.sin(yy / 90)[:, None] * np.ones((1, w))
    gx = [int(w * 0.31), int(w * 0.69)]
    gm = np.zeros((h, w), np.float32)
    for x in gx:
        cv2.circle(gm, (x, 30), 13, 1, -1, cv2.LINE_AA)
    hole = np.zeros((h, w), np.float32)
    for x in gx:
        cv2.circle(hole, (x, 30), 6, 1, -1, cv2.LINE_AA)
    col = col * (1 - gm[..., None]) + np.array(GOLD, np.float32) * gm[..., None]
    col = col * (1 - hole[..., None]) + np.array((30, 22, 18), np.float32) * hole[..., None]
    height += _bevel(gm, 5) * 0.25 - hole * 0.2
    col = shade(cv2.GaussianBlur(height, (0, 0), 1.2) * 14, col, amb=0.72, dif=0.38, spec=0.22, shin=30)
    col *= (1 - 0.18 * (np.abs(xx - w / 2) / (w / 2)) ** 3)[None, :, None]     # gentle roll-off at the sides
    return premul(col, m), gx


def bag_inside(w=500, h=60):
    """Dark inner back wall seen just above the rim."""
    m = _rrect(h, w, 4)
    col = np.zeros((h, w, 3), np.float32) + np.array((20, 64, 46), np.float32)
    col *= np.linspace(0.75, 1.0, h, dtype=np.float32)[:, None, None]
    return premul(col, m)


def rope(span=200, rise=190, seed=2, dark=1.0):
    """An inverted-U twisted cord whose feet sit at the bottom corners of the sprite (feet `span` apart)."""
    pad = 20
    w, h = span + 2 * pad, rise + 2 * pad
    ss = 4
    m = np.zeros((h * ss, w * ss), np.uint8)
    pts = []
    for u in np.linspace(0, 1, 60):
        x = pad + span * u
        y = h - pad - rise * math.sin(u * math.pi) ** 0.8
        pts.append((x, y))
    cv2.polylines(m, [np.round(np.array(pts) * ss).astype(np.int32)], False, 255, 13 * ss, cv2.LINE_AA)
    m = cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    twist = 0.5 + 0.5 * np.sin((xx + yy) * 0.55)
    col = np.zeros((h, w, 3), np.float32) + np.array(ROPE, np.float32)
    col *= (0.78 + 0.3 * twist)[..., None] * dark
    height = _bevel(m, 6) * 0.6 + twist * 0.08 * m
    col = shade(height * 10, col, amb=0.7, dif=0.4, spec=0.4, shin=30)
    return premul(col, m), pad


def small_tag(w=300, h=150, seed=21):
    """A cream gift tag, notched on the left with a gold-ringed hole and a thin red border."""
    ss = 4
    notch = 54
    mm = np.zeros((h * ss, w * ss), np.uint8)
    pts = np.array([[notch, 0], [w - 14, 0], [w, 14], [w, h - 14], [w - 14, h], [notch, h], [0, h / 2]], np.float32)
    cv2.fillPoly(mm, [np.round(pts * ss).astype(np.int32)], 255, cv2.LINE_AA)
    cv2.circle(mm, (int(30 * ss), int(h / 2 * ss)), 9 * ss, 0, -1, cv2.LINE_AA)
    m = cv2.resize(mm, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    col = paper(h, w, seed, (252, 247, 234), 4)
    ring = np.zeros((h, w), np.float32)
    cv2.circle(ring, (30, h // 2), 13, 1, 4, cv2.LINE_AA)
    col = col * (1 - ring[..., None]) + np.array(GOLD, np.float32) * ring[..., None]
    bd = np.zeros((h * ss, w * ss), np.uint8)
    ip = np.array([[notch + 8, 10], [w - 20, 10], [w - 10, 20], [w - 10, h - 20], [w - 20, h - 10],
                   [notch + 8, h - 10], [14, h / 2]], np.float32)
    cv2.polylines(bd, [np.round(ip * ss).astype(np.int32)], True, 255, 2 * ss, cv2.LINE_AA)
    bd = cv2.resize(bd, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    col = col * (1 - bd[..., None] * 0.85) + np.array(EMPH, np.float32) * bd[..., None] * 0.85
    col = shade((_bevel(m, 6) * 0.3 + ring * 0.2) * 8, col, amb=0.82, dif=0.24, spec=0.1, shin=20)
    out = premul(col, m)
    sh = cv2.warpAffine(cv2.GaussianBlur(m, (0, 0), 8), np.float32([[1, 0, 6], [0, 1, 10]]), (w, h)) * 0.3
    return out, premul(np.zeros((h, w, 3), np.float32) + np.array((40, 30, 24), np.float32), sh)
