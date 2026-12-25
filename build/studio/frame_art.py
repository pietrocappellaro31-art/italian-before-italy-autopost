"""Original illustrated oval picture frame (25 Dec 2026): a gilded oval frame with a beaded moulding, a cream mat
with a thin red line, a word lettered on the mat with a small heart, two screw eyes, a hanging wire and a brass
nail. Premultiplied float RGBA sprites shaded with the studio light."""
import math

import cv2
import numpy as np

from ibi_studio import EMPH, GOLD, NAVY, noise2, paper, premul, shade, text_mask
from xmas_art import _bevel

LEAF = (70, 120, 70)


def _ellipse_mask(h, w, cx, cy, ax, ay, ss=4):
    m = np.zeros((h * ss, w * ss), np.uint8)
    cv2.ellipse(m, (int(cx * ss), int(cy * ss)), (int(ax * ss), int(ay * ss)), 0, 0, 360, 255, -1, cv2.LINE_AA)
    return cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255


def _stamp(col, word, kind, px, colour, cx, cy, wght=None):
    t, pad, _ = text_mask(word, kind, px, wght)
    th, tw = t.shape
    y0, x0 = int(cy - th / 2), int(cx - tw / 2)
    h, w = col.shape[:2]
    ys, xs = max(0, -y0), max(0, -x0)
    sub = t[ys:min(th, h - y0), xs:min(tw, w - x0)]
    reg = col[max(0, y0):max(0, y0) + sub.shape[0], max(0, x0):max(0, x0) + sub.shape[1]]
    reg[:] = reg * (1 - sub[..., None]) + np.array(colour, np.float32) * sub[..., None]


def oval_frame(word, red_from, w=560, h=700, seed=3):
    """The frame with `word` lettered on the mat; the letters at the indices in `red_from` are red, the rest navy."""
    cx, cy = w / 2, h / 2
    outer = _ellipse_mask(h, w, cx, cy, w / 2 - 2, h / 2 - 2)
    inner = _ellipse_mask(h, w, cx, cy, w / 2 - 74, h / 2 - 74)
    ring = np.clip(outer - inner, 0, 1)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    # normalised elliptical radius: 0 at the inner edge of the frame, 1 at the outer edge
    r_o = np.sqrt(((xx - cx) / (w / 2)) ** 2 + ((yy - cy) / (h / 2)) ** 2)
    r_i = np.sqrt(((xx - cx) / (w / 2 - 74)) ** 2 + ((yy - cy) / (h / 2 - 74)) ** 2)
    u = np.clip((r_i - 1) / np.maximum(1e-3, (r_i - r_o)), 0, 1)
    prof = np.clip(np.sin(u * math.pi), 0, 1) ** 0.7 * 0.7 + np.exp(-((u - 0.5) / 0.08) ** 2) * 0.25      # rounded moulding + bead line
    ang = np.arctan2((yy - cy) / (h / 2), (xx - cx) / (w / 2))
    beads = (0.5 + 0.5 * np.cos(ang * 56)) ** 3 * np.exp(-((u - 0.5) / 0.1) ** 2) * 0.35
    leaves = (0.5 + 0.5 * np.cos(ang * 28 + u * 6)) * np.exp(-((u - 0.18) / 0.08) ** 2) * 0.18
    height = (prof + beads + leaves) * ring + noise2((h, w), 2.0, seed)[..., :] * 0.01
    col = np.zeros((h, w, 3), np.float32) + np.array((206, 162, 74), np.float32)
    col *= (0.9 + 0.12 * np.cos(ang * 2 + 0.8))[..., None]
    col = shade(cv2.GaussianBlur(height, (0, 0), 1.0) * 30, col, amb=0.6, dif=0.5, spec=0.75, shin=34)
    # mat
    mat = paper(h, w, seed + 4, (250, 244, 230), 3)
    line = np.clip(_ellipse_mask(h, w, cx, cy, w / 2 - 100, h / 2 - 100) - _ellipse_mask(h, w, cx, cy, w / 2 - 104,
                                                                                         h / 2 - 104), 0, 1)
    mat = mat * (1 - line[..., None] * 0.8) + np.array(EMPH, np.float32) * line[..., None] * 0.8
    mat *= (1 - 0.22 * np.clip(1 - (1 - r_i) / 0.12, 0, 1) * inner)[..., None]          # inner shadow at the rim
    # the word, letter by letter so chosen letters can be red
    f_px = 118
    from ibi_studio import font
    f = font("serif_it", f_px, 600)
    x = cx - f.getlength(word) / 2
    for i, ch in enumerate(word):
        wch = f.getlength(word[:i + 1]) - f.getlength(word[:i])
        _stamp(mat, ch, "serif_it", f_px, EMPH if i in red_from else NAVY, x + wch / 2, cy - 18, 600)
        x += wch
    # a small red heart under the word
    pts = []
    for k in range(80):
        q = k / 80 * 2 * math.pi
        hx = 16 * math.sin(q) ** 3
        hy = -(13 * math.cos(q) - 5 * math.cos(2 * q) - 2 * math.cos(3 * q) - math.cos(4 * q))
        pts.append((cx + hx * 1.6, cy + 92 + hy * 1.6))
    cv2.fillPoly(mat, [np.round(np.array(pts) * 8).astype(np.int32)], EMPH, cv2.LINE_AA, 3)
    col = col * ring[..., None] + mat * inner[..., None]
    return premul(np.nan_to_num(col), outer)


def screw_eye():
    n = 34
    m = np.zeros((n * 4, n * 4), np.uint8)
    cv2.circle(m, (n * 2, n * 2), 11 * 4, 255, 6 * 4, cv2.LINE_AA)
    m = cv2.resize(m, (n, n), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    col = shade(_bevel(m, 3) * 8, np.zeros((n, n, 3), np.float32) + np.array((176, 150, 96), np.float32), amb=0.6,
                dif=0.45, spec=0.8, shin=30)
    return premul(col, m)


def nail():
    n = 40
    m = np.zeros((n, n), np.float32)
    cv2.circle(m, (n // 2, n // 2), 13, 1, -1, cv2.LINE_AA)
    col = shade(_bevel(m, 8) * 10, np.zeros((n, n, 3), np.float32) + np.array((150, 128, 96), np.float32), amb=0.6,
                dif=0.45, spec=0.8, shin=30)
    return premul(col, m)


def frame_shadow(w=560, h=700, cell=14):
    """House halftone shadow cast on the wall behind the frame (red dots), offset down-right."""
    from ibi_studio import halftone
    W2, H2 = w + 80, h + 80
    yy, xx = np.mgrid[0:H2, 0:W2].astype(np.float32)
    d = ((xx - W2 / 2) / (w / 2)) ** 2 + ((yy - H2 / 2) / (h / 2)) ** 2
    amt = np.clip(1.25 - d, 0, 1) ** 0.9 * 0.5
    return premul(np.zeros((H2, W2, 3), np.float32) + np.array(EMPH, np.float32), halftone(H2, W2, cell, amt) * 0.75)
