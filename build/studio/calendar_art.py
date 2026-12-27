"""Original illustrated tear-off desk calendar (27 Dec 2026), for "Quest'anno imparo l'italiano!": a navy backing
board with a red header and two brass rings, a stack of paper pages, and day pages (31 DICEMBRE 2026, giovedi /
1 GENNAIO 2027, venerdi) with a perforated top edge, plus a small gold star sticker. Premultiplied float RGBA
sprites, shaded with the studio light like the Peperoni and Natale art."""
import math

import cv2
import numpy as np
from PIL import Image, ImageDraw

from ibi_studio import GOLD, NAVY, font, noise2, premul, shade
from xmas_art import _bevel, _rrect

BW, BH = 680, 840          # board sprite
PW, PH = 600, 640          # day page sprite
PX, PY = 340, 480          # page centre in the board sprite
PAPER = (253, 250, 243)


def board(seed=29):
    h, w = BH, BW
    m = _rrect(h, w, 30)
    col = np.zeros((h, w, 3), np.float32) + np.array((30, 46, 100), np.float32)
    col += noise2((h, w), 1.0, seed)[..., None] * 3
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    hdr = (yy < 130).astype(np.float32) * m
    col = col * (1 - hdr[..., None]) + np.array((196, 38, 46), np.float32) * hdr[..., None]
    # the paper stack under the day page: thin page edges
    stack = np.zeros((h, w), np.float32)
    y0 = PY + PH / 2 - 4
    stack[int(y0):int(y0) + 34, int(PX - PW / 2 + 6):int(PX + PW / 2 - 6)] = 1
    lines = (0.9 + 0.1 * np.sin((yy - y0) * 2 * math.pi / 4.5)) * stack
    col = col * (1 - stack[..., None]) + (np.array((236, 230, 216), np.float32) * lines[..., None]) * stack[..., None]
    height = _bevel(m, 24) * 0.9 + _bevel(hdr, 6) * 0.2 + stack * 0.15
    col = shade(height * 10, col, amb=0.7, dif=0.38, spec=0.35, shin=24)
    # brass rings over the header
    rings = np.zeros((h, w, 4), np.float32)
    for rx in (200, 480):
        r = np.zeros((h * 4, w * 4), np.uint8)
        cv2.ellipse(r, (rx * 4, 132 * 4), (34 * 4, 58 * 4), 0, 180, 360, 255, 12 * 4, cv2.LINE_AA)
        r = cv2.resize(r, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
        rc = shade(_bevel(r, 5) * 10, np.zeros((h, w, 3), np.float32) + np.array(GOLD, np.float32), amb=0.7,
                   dif=0.4, spec=0.9, shin=40)
        hole = np.zeros((h * 4, w * 4), np.uint8)
        cv2.circle(hole, (rx * 4, 98 * 4), 13 * 4, 255, -1, cv2.LINE_AA)
        hole = cv2.resize(hole, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
        col = col * (1 - 0.8 * hole[..., None]) + np.array((40, 10, 14), np.float32) * 0.8 * hole[..., None]
        col = col * (1 - r[..., None]) + rc * r[..., None]
    return premul(col, m)


def page(day, month, weekday, seed=1):
    """A day page: red month strip, the big day number, the weekday; perforated top edge."""
    h, w = PH, PW
    m = np.ones((h, w), np.float32)
    xx = np.arange(w, dtype=np.float32)
    for x in range(8, w, 16):                                   # perforation notches along the top
        cv2.circle(m, (x, 0), 5, 0, -1, cv2.LINE_AA)
    m[:, :2] = 0.5
    m[:, -2:] = 0.5
    col = np.zeros((h, w, 3), np.float32) + np.array(PAPER, np.float32)
    col += noise2((h, w), 1.0, seed)[..., None] * 2.5 + noise2((h, w), 60, seed + 1)[..., None] * 2
    im = Image.new("RGB", (w * 2, h * 2), (0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 40, w * 2, 190], fill=(255, 0, 0))
    d.text((w, 117), month, font=font("black", 74), fill=(0, 255, 0), anchor="mm")
    d.text((w, 640), day, font=font("black", 600), fill=(0, 0, 255), anchor="mm")
    d.text((w, 1080), weekday, font=font("serif_it", 104, 560), fill=(255, 255, 0), anchor="mm")
    a = cv2.resize(np.asarray(im, np.float32) / 255, (w, h), interpolation=cv2.INTER_AREA)
    num, wk = a[..., 2], np.minimum(a[..., 0], a[..., 1])          # channels: R strip, G month, B day, R+G weekday
    strip = np.clip(a[..., 0] - wk, 0, 1)
    mon = np.clip(a[..., 1] - wk, 0, 1)
    col = col * (1 - strip[..., None]) + np.array((200, 38, 46), np.float32) * strip[..., None]
    col = col * (1 - mon[..., None]) + np.array(PAPER, np.float32) * mon[..., None]
    col = col * (1 - num[..., None]) + np.array(NAVY, np.float32) * num[..., None]
    col = col * (1 - wk[..., None]) + np.array((110, 100, 110), np.float32) * wk[..., None]
    col *= (1 - 0.05 * np.linspace(0, 1, h, dtype=np.float32))[:, None, None]
    return premul(col, m)


def star(px=110):
    n = px
    ss = 4
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        r = n * 0.47 if k % 2 == 0 else n * 0.2
        pts.append((n / 2 + r * math.cos(a), n / 2 + r * math.sin(a) + n * 0.03))
    m = np.zeros((n * ss, n * ss), np.uint8)
    cv2.fillPoly(m, [np.round(np.array(pts) * ss).astype(np.int32)], 255, cv2.LINE_AA)
    m = cv2.resize(m, (n, n), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    col = np.zeros((n, n, 3), np.float32) + np.array((222, 178, 72), np.float32)
    col = shade(_bevel(m, n * 0.12) * 12, col, amb=0.7, dif=0.4, spec=0.8, shin=30)
    return premul(col, m)


def page_shadow(w=PW, h=PH):
    a = np.zeros((h + 60, w + 60), np.float32)
    a[30:-30, 30:-30] = 1
    a = cv2.GaussianBlur(a, (0, 0), 14) * 0.35
    return premul(np.zeros(a.shape + (3,), np.float32) + np.array((20, 14, 10), np.float32), a)

