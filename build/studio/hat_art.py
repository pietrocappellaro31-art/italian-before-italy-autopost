"""Original illustrated felt hat and a single curly hair (26 Dec 2026), for "capello o cappello?": a navy felt hat with
a pinched crown, a red grosgrain band with a small bow and a curled brim, and one big springy dark hair. Premultiplied
float RGBA sprites, shaded with the studio light like the Peperoni and Natale art."""
import math

import cv2
import numpy as np

from ibi_studio import EMPH, GOLD, noise2, premul, shade
from xmas_art import _bevel

FELT = (38, 54, 108)
HAIR = (64, 42, 30)
HW, HH = 620, 400          # hat sprite
BRIM_Y = 322               # brim centre line in the sprite (its lowest point is about BRIM_Y + 52)


def _mask(draw, h, w, ss=4):
    m = np.zeros((h * ss, w * ss), np.uint8)
    draw(m, ss)
    return cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255


def _felt(h, w, seed, base=FELT):
    col = np.zeros((h, w, 3), np.float32) + np.array(base, np.float32)
    col += noise2((h, w), 1.0, seed)[..., None] * 4 + noise2((h, w), 40, seed + 1)[..., None] * 4
    return col


def hat(seed=8):
    h, w = HH, HW
    cx = w / 2
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    # brim: a wide ellipse with slightly lifted ends
    lift = 16 * ((xx - cx) / 300) ** 4

    def brim_draw(m, ss):
        cv2.ellipse(m, (int(cx * ss), int(BRIM_Y * ss)), (int(298 * ss), int(54 * ss)), 0, 0, 360, 255, -1, cv2.LINE_AA)
    brim = _mask(brim_draw, h, w)
    brim = cv2.remap(brim, xx, yy + lift, cv2.INTER_LINEAR)
    # crown: tapered, rounded top with a centre pinch (dent)
    top = 74 + 20 * np.exp(-((xx[0] - cx) / 54) ** 2)
    half_bottom, half_top = 178, 150
    yrel = np.clip((yy - 74) / (BRIM_Y - 74), 0, 1)
    half = half_top + (half_bottom - half_top) * yrel
    inside = (np.abs(xx - cx) < half) & (yy > top[None, :]) & (yy < BRIM_Y + 6)
    crown = cv2.GaussianBlur(inside.astype(np.float32), (0, 0), 1.0)
    crown = np.clip((cv2.GaussianBlur(crown, (0, 0), 14) - 0.5) * 40 + 0.5, 0, 1) * (yy < BRIM_Y + 6)   # round corners
    crown = np.maximum(crown, inside.astype(np.float32) * (yy > 140))
    # front half of the brim, drawn over the crown's foot
    front = brim * (yy > BRIM_Y - 4 + lift * 0)
    colB = _felt(h, w, seed)
    hb = _bevel(brim, 18) * 0.6 + 0.25 * np.clip(1 - ((xx - cx) / 300) ** 2, 0, 1)
    colB = shade(hb * 10, colB, amb=0.64, dif=0.45, spec=0.18, shin=20)
    colB *= (1 - 0.35 * (yy < BRIM_Y) * brim)[..., None]          # the brim's back half sits in the crown's shade
    colC = _felt(h, w, seed + 4)
    u = np.clip((xx - cx) / half, -1, 1)
    hc = np.sqrt(np.clip(1 - u * u, 0, 1)) * 0.9 + _bevel(crown, 10) * 0.2
    hc -= 0.35 * np.exp(-((xx - cx) / 40) ** 2) * np.exp(-((yy - 120) / 50) ** 2)     # the pinch
    # band (red grosgrain)
    band = ((yy > BRIM_Y - 74) & (yy < BRIM_Y - 18)).astype(np.float32) * crown
    rib = 0.5 + 0.5 * np.sin(yy * 2.2)
    colC = colC * (1 - band[..., None]) + (np.array(EMPH, np.float32) * (0.9 + 0.12 * rib)[..., None]) * band[..., None]
    hc += band * 0.08
    colC = shade(hc * 12, colC, amb=0.66, dif=0.45, spec=0.2, shin=22)
    # small bow on the band, left side
    bx, by = cx - 118, BRIM_Y - 46

    def bow_draw(m, ss):
        for s in (-1, 1):
            p = np.array([[bx, by], [bx + s * 40, by - 26], [bx + s * 46, by + 22]], np.float32)
            cv2.fillPoly(m, [np.round(p * ss).astype(np.int32)], 255, cv2.LINE_AA)
        cv2.circle(m, (int(bx * ss), int(by * ss)), 12 * ss, 255, -1, cv2.LINE_AA)
    bowm = _mask(bow_draw, h, w)
    colW = shade(_bevel(bowm, 6) * 10, np.zeros((h, w, 3), np.float32) + np.array((176, 30, 40), np.float32),
                 amb=0.7, dif=0.4, spec=0.4, shin=30)
    # composite inside the sprite: brim back, crown, front brim, bow
    out = premul(colB, brim)
    for c, a in ((colC, crown), (colB * (1 + 0.0), front), (colW, bowm)):
        p = premul(c, a)
        out = out * (1 - p[..., 3:4]) + p
    return out


def hair(seed=3):
    """One springy curly hair lying on the page; returns (sprite, foot (x, y) where it touches the floor)."""
    w, h = 520, 300
    ctrl = [(30, 262), (96, 236), (160, 250), (222, 214), (226, 140), (176, 104), (128, 132), (146, 200),
            (226, 232), (306, 206), (360, 150), (420, 132), (482, 168)]
    pts = []
    P = [ctrl[0]] + ctrl + [ctrl[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = (np.array(P[j], np.float32) for j in (i - 1, i, i + 1, i + 2))
        for t in np.linspace(0, 1, 24, endpoint=False):
            t2, t3 = t * t, t * t * t
            pts.append(0.5 * (2 * p1 + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    pts.append(np.array(ctrl[-1], np.float32))
    ss = 4
    m = np.zeros((h * ss, w * ss), np.uint8)
    n = len(pts)
    for i, p in enumerate(pts):
        q = i / (n - 1)
        r = 4 + 7 * math.sin(math.pi * min(1.0, q * 1.15)) ** 0.6
        cv2.circle(m, (int(p[0] * ss), int(p[1] * ss)), int(r * ss), 255, -1, cv2.LINE_AA)
    m = cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    col = np.zeros((h, w, 3), np.float32) + np.array(HAIR, np.float32)
    col += noise2((h, w), 3, seed)[..., None] * 3
    col = shade(_bevel(m, 7) * 14, col, amb=0.7, dif=0.45, spec=0.9, shin=40)
    return premul(col, m), (30, 262)
