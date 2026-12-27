"""Original illustrated taxi timer (27 Dec 2026), for "Quanto ci vuole?": a big navy kitchen-style timer whose crown is
a taxi roof light (TAXI), an ivory face marked in minutes (0, 15, 30, 45), a red needle and a separate layer for the
red half-hour wedge that fills as the needle sweeps. Premultiplied float RGBA sprites, shaded with the studio light
like the Peperoni and Natale art."""
import math

import cv2
import numpy as np

from ibi_studio import EMPH, NAVY, font, halftone, noise2, premul, shade
from PIL import Image, ImageDraw
from xmas_art import _bevel

BW, BH = 760, 900            # body sprite
CX, CY = 380, 520            # dial centre in the body sprite
R_OUT, R_FACE = 330, 290     # rim and face radii
RIM = (30, 46, 100)
FACE = (252, 247, 236)
SIGN = (244, 198, 66)


def _disc(h, w, cx, cy, r, ss=4):
    m = np.zeros((h * ss, w * ss), np.uint8)
    cv2.circle(m, (int(cx * ss), int(cy * ss)), int(r * ss), 255, -1, cv2.LINE_AA)
    return cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255


def _rr(h, w, x0, y0, x1, y1, r, ss=4):
    m = np.zeros((h * ss, w * ss), np.uint8)
    cv2.rectangle(m, (int((x0 + r) * ss), int(y0 * ss)), (int((x1 - r) * ss), int(y1 * ss)), 255, -1)
    cv2.rectangle(m, (int(x0 * ss), int((y0 + r) * ss)), (int(x1 * ss), int((y1 - r) * ss)), 255, -1)
    for x, y in [(x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)]:
        cv2.circle(m, (int(x * ss), int(y * ss)), int(r * ss), 255, -1, cv2.LINE_AA)
    return cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255


def body(seed=27):
    """Rim, face, neck and the side button (no ticks, no needle)."""
    h, w = BH, BW
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    rim = _disc(h, w, CX, CY, R_OUT)
    face = _disc(h, w, CX, CY, R_FACE)
    neck = _rr(h, w, CX - 46, CY - R_OUT - 58, CX + 46, CY - R_OUT + 20, 10)
    # little side button at 1:30
    a = math.radians(-50)
    bx, by = CX + (R_OUT + 14) * math.cos(a), CY + (R_OUT + 14) * math.sin(a)
    btn = np.zeros((h * 4, w * 4), np.uint8)
    box = cv2.boxPoints(((bx * 4, by * 4), (44 * 4, 70 * 4), 40))
    cv2.fillPoly(btn, [np.round(box).astype(np.int32)], 255, cv2.LINE_AA)
    btn = cv2.resize(btn, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    metal = np.clip(neck + btn, 0, 1)
    m = np.clip(rim + metal, 0, 1)
    col = np.zeros((h, w, 3), np.float32) + np.array(RIM, np.float32)
    col += noise2((h, w), 1.0, seed)[..., None] * 3
    chrome = np.array((188, 190, 198), np.float32) * (0.85 + 0.2 * np.sin(xx / 9))[..., None]
    col = col * (1 - metal[..., None]) + chrome * metal[..., None]
    col = col * (1 - face[..., None]) + np.array(FACE, np.float32) * face[..., None]
    col += noise2((h, w), 70, seed + 2)[..., None] * 2 * face[..., None]
    height = _bevel(rim, 34) * 1.0 + _bevel(metal, 10) * 0.6
    d = np.hypot(xx - CX, yy - CY)
    height -= 0.35 * face * (1 - np.clip((R_FACE - d) / 30, 0, 1))      # the face sits a little below the rim
    height += 0.06 * face
    col = shade(cv2.GaussianBlur(height * 12, (0, 0), 0.8), col, amb=0.7, dif=0.38, spec=0.55, shin=36)
    # soft inner shadow on the face from the rim (upper left light)
    inner = np.clip(1 - (R_FACE - np.hypot(xx - CX + 10, yy - CY + 14)) / 26, 0, 1) * face
    col *= (1 - 0.22 * inner)[..., None]
    return premul(col, m)


def dial(seed=1, numbers=False):
    """Ticks (numbers=False) or the minute numbers with an ivory halo (numbers=True), transparent overlays for the
    face: ticks go above the wedge, numbers above the needle so they always stay readable."""
    h, w = BH, BW
    im = Image.new("L", (w * 2, h * 2), 0)
    d = ImageDraw.Draw(im)
    for i in range(60 if not numbers else 0):
        a = math.radians(i * 6 - 90)
        r0 = R_FACE - (44 if i % 5 == 0 else 26)
        r1 = R_FACE - 12
        wd = 10 if i % 5 == 0 else 4
        d.line([(2 * (CX + r0 * math.cos(a)), 2 * (CY + r0 * math.sin(a))),
                (2 * (CX + r1 * math.cos(a)), 2 * (CY + r1 * math.sin(a)))], fill=255, width=wd)
    f = font("black", 120)
    for n, i in ([("0", 0), ("15", 15), ("30", 30), ("45", 45)] if numbers else []):
        a = math.radians(i * 6 - 90)
        r = R_FACE - 108
        x, y = 2 * (CX + r * math.cos(a)), 2 * (CY + r * math.sin(a))
        d.text((x, y), n, font=f, fill=255, anchor="mm")
    fs = font("bold", 40)
    if numbers:
        d.text((2 * CX - 80, 2 * (CY + 84)), "min", font=fs, fill=255, anchor="mm")
    m = cv2.resize(np.asarray(im, np.float32) / 255, (w, h), interpolation=cv2.INTER_AREA)
    col = np.zeros((h, w, 3), np.float32) + np.array(NAVY, np.float32)
    if not numbers:
        return premul(col, m)
    halo = np.clip(cv2.GaussianBlur(cv2.dilate(m, np.ones((9, 9), np.uint8)), (0, 0), 2.0) * 1.6, 0, 1)
    col = col * m[..., None] + np.array(FACE, np.float32) * (1 - m[..., None])
    return premul(col, np.maximum(m, halo * 0.92))


def wedge(minutes, alpha=0.9):
    """Red half-tone wedge from 0 to `minutes` (0..60) on the face, in body-sprite coordinates."""
    h, w = BH, BW
    if minutes <= 0.05:
        return None
    ss = 2
    m = np.zeros((h * ss, w * ss), np.uint8)
    cv2.ellipse(m, (CX * ss, CY * ss), ((R_FACE - 8) * ss, (R_FACE - 8) * ss), 0, -90, -90 + 6 * minutes, 255, -1,
                cv2.LINE_AA)
    m = cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    if not _HT:
        _HT.append(np.clip(halftone(h, w, 14, np.full((h, w), 0.55, np.float32)), 0, 1))
    ht = _HT[0]
    a = m * (0.30 + 0.62 * ht) * alpha
    col = np.zeros((h, w, 3), np.float32) + np.array(EMPH, np.float32)
    return premul(col, a)


_HT = []


def needle(L=250, tail=70):
    """Red needle pointing up, with its pivot at the sprite centre (so blit rotates it about the pivot)."""
    n = 2 * L + 20
    ss = 4
    m = np.zeros((n * ss, n * ss), np.uint8)
    c = n / 2
    pts = [(c - 11, c + tail), (c + 11, c + tail), (c + 5, c - L + 30), (c, c - L), (c - 5, c - L + 30)]
    cv2.fillPoly(m, [np.round(np.array(pts) * ss).astype(np.int32)], 255, cv2.LINE_AA)
    cv2.circle(m, (int(c * ss), int((c + tail) * ss)), int(20 * ss), 255, -1, cv2.LINE_AA)
    m = cv2.resize(m, (n, n), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    col = np.zeros((n, n, 3), np.float32) + np.array(EMPH, np.float32)
    col = shade(_bevel(m, 8) * 10, col, amb=0.72, dif=0.38, spec=0.5, shin=30)
    return premul(col, m)


def cap(r=34):
    n = 2 * r + 8
    m = _disc(n, n, n / 2, n / 2, r)
    col = np.zeros((n, n, 3), np.float32) + np.array((196, 160, 84), np.float32)
    col = shade(_bevel(m, r * 0.9) * 14, col, amb=0.66, dif=0.45, spec=0.8, shin=40)
    return premul(col, m)


def taxi_sign(lit=0.0, seed=3):
    """The taxi roof light that crowns the timer: a rounded box with TAXI in black; `lit` 0..1 makes it glow."""
    w, h = 300, 130
    m = _rr(h, w, 6, 10, w - 6, h - 6, 30)
    base = np.array(SIGN, np.float32) * (0.92 + 0.12 * lit)
    col = np.zeros((h, w, 3), np.float32) + base
    col += noise2((h, w), 1.0, seed)[..., None] * 3
    im = Image.new("L", (w * 2, h * 2), 0)
    ImageDraw.Draw(im).text((w, h + 6), "TAXI", font=font("black", 132), fill=255, anchor="mm")
    tm = cv2.resize(np.asarray(im, np.float32) / 255, (w, h), interpolation=cv2.INTER_AREA)
    col = col * (1 - tm[..., None]) + np.array((28, 26, 30), np.float32) * tm[..., None]
    height = _bevel(m, 22) * 1.0 + 0.0 * tm
    col = shade(height * 12, col, amb=0.74 + 0.12 * lit, dif=0.36, spec=0.6, shin=30)
    return premul(np.clip(col, 0, 255), m)


def glow(w=520, h=300, colr=SIGN):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = ((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2
    a = np.clip(1 - d, 0, 1) ** 2 * 0.55
    return premul(np.zeros((h, w, 3), np.float32) + np.array(colr, np.float32), a)
