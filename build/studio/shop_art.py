"""Original illustrated Italian shopfront (24 Dec 2026): stucco wall, striped awning with a string of lights,
a green panelled door with a glass pane, brass handle, stone step, and the APERTO / CHIUSO sign (both faces).
Premultiplied float RGBA sprites, shaded with the studio light."""
import math
import sys

import cv2
import numpy as np

sys.path.insert(0, "/home/claude/xmas")
from ibi_studio import EMPH, GOLD, NAVY, comp, noise2, paper, premul, shade, text_mask
from xmas_art import _bevel, _rrect

DOOR = (38, 86, 66)
GREENS = (40, 120, 70)


def shopfront(w=760, h=860):
    """Wall with the door inset; the door itself is a separate sprite so it can open."""
    col = paper(h, w, 41, (230, 198, 146), 3)
    col += noise2((h, w), 60, 42)[..., None] * 3
    a = np.ones((h, w), np.float32)
    dw, dh = 440, 700
    x0, y0 = (w - dw) // 2, h - dh - 40
    frame = np.zeros((h, w), np.float32)
    cv2.rectangle(frame, (x0 - 30, y0 - 30), (x0 + dw + 30, y0 + dh), 1, -1)
    col = col * (1 - frame[..., None]) + np.array((214, 202, 184), np.float32) * frame[..., None]
    hole = np.zeros((h, w), np.float32)
    cv2.rectangle(hole, (x0, y0), (x0 + dw, y0 + dh), 1, -1)
    col = col * (1 - hole[..., None]) + np.array((40, 30, 30), np.float32) * hole[..., None]   # dark interior
    step = np.zeros((h, w), np.float32)
    cv2.rectangle(step, (x0 - 60, h - 40), (x0 + dw + 60, h), 1, -1)
    col = col * (1 - step[..., None]) + np.array((176, 170, 160), np.float32) * step[..., None]
    height = frame * 0.25 + step * 0.3 - hole * 0.2 + _bevel(np.ones((h, w), np.float32) - hole, 6) * 0.05
    col = shade(cv2.GaussianBlur(height, (0, 0), 2) * 20, col, amb=0.78, dif=0.3, spec=0.08, shin=20)
    col *= (1 - 0.35 * np.exp(-((np.arange(h, dtype=np.float32) - 0) / 70)))[:, None, None]  # awning shadow
    return premul(col, a), (x0, y0, dw, dh)


def door(dw=440, dh=700):
    col = np.zeros((dh, dw, 3), np.float32) + np.array(DOOR, np.float32)
    col += noise2((dh, dw), 0.9, 3)[..., None] * 3 + cv2.blur(noise2((dh, dw), 1.0, 4), (1, 25))[..., None] * 6
    height = np.zeros((dh, dw), np.float32)
    gx0, gy0, gx1, gy1 = 50, 50, dw - 50, 380                    # glass pane
    glass = np.zeros((dh, dw), np.float32)
    cv2.rectangle(glass, (gx0, gy0), (gx1, gy1), 1, -1)
    g = np.zeros((dh, dw, 3), np.float32) + np.array((150, 178, 186), np.float32)
    yy, xx = np.mgrid[0:dh, 0:dw].astype(np.float32)
    refl = np.clip(1 - np.abs((xx - gx0) * 0.6 - (yy - gy0) - 40) / 30, 0, 1) * 0.5 + \
        np.clip(1 - np.abs((xx - gx0) * 0.6 - (yy - gy0) - 110) / 12, 0, 1) * 0.35
    g = g * (1 - refl[..., None]) + 245 * refl[..., None]
    col = col * (1 - glass[..., None]) + g * glass[..., None]
    pan = np.zeros((dh, dw), np.float32)
    cv2.rectangle(pan, (50, 430), (dw - 50, dh - 50), 1, -1)
    inner = np.zeros((dh, dw), np.float32)
    cv2.rectangle(inner, (72, 452), (dw - 72, dh - 72), 1, -1)
    height += (1 - glass) * 0.3 - glass * 0.15 + (pan - inner) * -0.12 + inner * 0.08
    col = shade(cv2.GaussianBlur(height, (0, 0), 2.5) * 22, col, amb=0.72, dif=0.4, spec=0.25, shin=30)
    hm = np.zeros((dh, dw), np.float32)                         # brass handle
    cv2.circle(hm, (dw - 70, 420), 18, 1, -1, cv2.LINE_AA)
    cv2.rectangle(hm, (dw - 78, 420), (dw - 62, 500), 1, -1)
    hcol = shade(_bevel(hm, 8) * 10, np.zeros((dh, dw, 3), np.float32) + np.array(GOLD, np.float32),
                 amb=0.7, dif=0.4, spec=0.7, shin=40)
    col = col * (1 - hm[..., None]) + hcol * hm[..., None]
    return premul(col, np.ones((dh, dw), np.float32)), (gx0, gy0, gx1, gy1)


def awning(w=860, h=170):
    col = np.zeros((h, w, 3), np.float32)
    xx = np.arange(w, dtype=np.float32)
    stripe = ((xx // 62) % 2).astype(np.float32)
    col[:] = (np.array((196, 40, 46), np.float32) * (1 - stripe[:, None]) + np.array((246, 236, 216), np.float32)
              * stripe[:, None])[None]
    a = np.zeros((h * 4, w * 4), np.uint8)
    pts = [(0, 0), (w, 0), (w, h - 40)]
    for i in range(int(w / 62), -1, -1):
        cx = i * 62 + 31
        for u in np.linspace(0, math.pi, 10)[::-1]:
            pts.append((cx + 31 * math.cos(u), h - 40 + 30 * math.sin(u)))
    pts.append((0, h - 40))
    cv2.fillPoly(a, [np.round(np.array(pts) * 4).astype(np.int32)], 255, cv2.LINE_AA)
    a = cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    yy = np.arange(h, dtype=np.float32)[:, None]
    height = np.sin(np.clip(yy / (h - 30), 0, 1) * math.pi * 0.5) * 0.6 + 0.05 * np.cos(xx / 62 * math.pi * 2)[None]
    col = shade(height * 26, col, amb=0.74, dif=0.36, spec=0.12, shin=20)
    col *= (0.82 + 0.18 * np.clip(yy / h, 0, 1))[..., None]
    return premul(col, a)


def sign(word, colour, w=330, h=130):
    m = _rrect(h, w, 18)
    col = paper(h, w, 9, (250, 244, 228), 3)
    bm = np.zeros((h, w), np.float32)
    cv2.rectangle(bm, (10, 10), (w - 10, h - 10), 1, 4)
    col = col * (1 - bm[..., None]) + np.array(colour, np.float32) * bm[..., None]
    t, pad, _ = text_mask(word, "black", 60)
    th, tw = t.shape
    y0, x0 = int(h / 2 - th / 2 + 2), int(w / 2 - tw / 2)
    ys, xs = max(0, -y0), max(0, -x0)
    sub = t[ys:ys + h - max(0, y0), xs:xs + w - max(0, x0)]
    reg = col[max(0, y0):max(0, y0) + sub.shape[0], max(0, x0):max(0, x0) + sub.shape[1]]
    reg[:] = reg * (1 - sub[..., None]) + np.array(colour, np.float32) * sub[..., None]
    col = shade(_bevel(m, 6) * 6, col, amb=0.85, dif=0.2, spec=0.1, shin=20)
    for hx in (60, w - 60):                                       # string holes
        cv2.circle(col, (hx, 16), 6, (90, 80, 70), -1, cv2.LINE_AA)
    return premul(col, m)


def bulb():
    n = 40
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32) - n / 2
    r = np.sqrt(xx * xx + yy * yy * 1.4)
    core = np.clip(9 - r, 0, 1)
    glow = np.exp(-(r / 9) ** 2) * 0.9
    a = np.clip(core + glow, 0, 1)
    col = np.zeros((n, n, 3), np.float32) + np.array((255, 214, 120), np.float32)
    return premul(col, a)
