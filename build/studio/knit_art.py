"""Original illustrated knitted Christmas sweater (26 Dec 2026): a navy jumper knitted stitch by stitch (every stitch a
shaded V in the height map), cream fair-isle bands, ribbed collar, cuffs and hem, a chest motif that can be a cream
snowflake or a red heart, a wooden hanger on a brass peg, and small shaded hearts. Premultiplied float RGBA sprites,
lit with the studio light like the Peperoni and Natale art."""
import math

import cv2
import numpy as np

from ibi_studio import EMPH, GOLD, noise2, premul, shade
from xmas_art import _bevel

CW, CH = 22, 20                     # one stitch cell, px
SW, SH = 35 * CW, 35 * CH           # sprite 770 x 700
NAVYK = (34, 50, 104)
CREAM = (240, 230, 206)
REDK = (200, 38, 48)

SNOW = [".....X.....",
        "...X.X.X...",
        "....XXX....",
        ".X...X...X.",
        "..X..X..X..",
        "XXXXXXXXXXX",
        "..X..X..X..",
        ".X...X...X.",
        "....XXX....",
        "...X.X.X...",
        ".....X....."]
HEART = ["...........",
         "..XXX.XXX..",
         ".XXXXXXXXX.",
         "XXXXXXXXXXX",
         "XXXXXXXXXXX",
         "XXXXXXXXXXX",
         ".XXXXXXXXX.",
         "..XXXXXXX..",
         "...XXXXX...",
         "....XXX....",
         ".....X....."]
MOTIF_ROW, MOTIF_COL = 10, 12       # top-left stitch of the 11 x 11 chest motif
MOTIF_BOX = (MOTIF_COL * CW, MOTIF_ROW * CH, (MOTIF_COL + 11) * CW, (MOTIF_ROW + 11) * CH)   # x0, y0, x1, y1


def _poly_mask(pts, h, w, ss=4):
    m = np.zeros((h * ss, w * ss), np.uint8)
    cv2.fillPoly(m, [np.round(np.array(pts, np.float32) * ss).astype(np.int32)], 255, cv2.LINE_AA)
    return cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255


def _stitches(h, w):
    """Height of a knitted V in every cell (stockinette)."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    u = (xx % CW) / CW * 2 - 1
    v = (yy % CH) / CH
    k = CH / CW * 2

    def leg(sign):
        ax, ay, bx, by = sign * 0.92, -0.12, sign * 0.04, 1.08
        px, py = u - ax, (v - ay) * k
        dx, dy = bx - ax, (by - ay) * k
        t = np.clip((px * dx + py * dy) / (dx * dx + dy * dy), 0, 1)
        d = np.hypot(px - t * dx, py - t * dy)
        return np.clip(1 - (d / 0.5) ** 2, 0, 1)
    return np.maximum(leg(-1), leg(1))


def _rib(h, w):
    xx = np.arange(w, dtype=np.float32)
    return np.ones((h, 1), np.float32) * (0.5 + 0.5 * np.cos(xx * 2 * math.pi / 12))[None, :]


def _outline():
    L = [(318, 40), (196, 62), (120, 108), (40, 520), (160, 548), (190, 270), (184, 690)]
    R = [(SW - x, y) for x, y in reversed(L)]
    return L + R


def sweater(motif="snow", seed=26):
    """The whole jumper; returns the sprite. `motif`: "snow" (cream snowflake) or "heart" (red heart)."""
    h, w = SH, SW
    m = _poly_mask(_outline(), h, w)
    neck = np.zeros((h * 4, w * 4), np.uint8)
    cv2.ellipse(neck, (int(w / 2 * 4), int(30 * 4)), (int(70 * 4), int(52 * 4)), 0, 0, 360, 255, -1, cv2.LINE_AA)
    neck = cv2.resize(neck, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    m = np.clip(m - neck, 0, 1)
    collar = np.zeros((h * 4, w * 4), np.uint8)
    cv2.ellipse(collar, (int(w / 2 * 4), int(30 * 4)), (int(92 * 4), int(74 * 4)), 0, 0, 180, 255, -1, cv2.LINE_AA)
    collar = cv2.resize(collar, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    collar = np.clip(collar - neck, 0, 1) * m
    # stitch colours on the stitch grid
    rows, cols = h // CH, w // CW
    grid = np.zeros((rows, cols, 3), np.float32) + np.array(NAVYK, np.float32)
    body = range(9, 26)                                     # lower bands on the body only
    grid[5] = CREAM
    grid[7] = CREAM
    for c in body:
        grid[24, c] = CREAM
        grid[26, c] = CREAM
    for c in range(cols):
        if c % 4 in (1, 2):
            grid[6, c] = REDK
            if c in body:
                grid[25, c] = REDK
        if c % 4 == 0:
            grid[6, c] = CREAM
            if c in body:
                grid[25, c] = CREAM
    for c in body:                                          # little cream crosses between the bands
        if c % 6 == 3:
            grid[22, c] = CREAM
            grid[28, c] = CREAM
    pat, colr = (SNOW, CREAM) if motif == "snow" else (HEART, REDK)
    for i, line in enumerate(pat):
        for j, ch in enumerate(line):
            if ch == "X":
                grid[MOTIF_ROW + i, MOTIF_COL + j] = colr
    rng = np.random.default_rng(seed)
    grid *= rng.uniform(0.94, 1.05, (rows, cols, 1)).astype(np.float32)
    col = np.repeat(np.repeat(grid, CH, 0), CW, 1)[:h, :w]
    st = _stitches(h, w)
    # ribbed hem, cuffs and collar (navy)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    hem = (yy > 628).astype(np.float32)
    cuffL = _poly_mask([(50, 466), (30, 530), (166, 556), (168, 493)], h, w)
    cuffR = _poly_mask([(SW - 50, 466), (SW - 30, 530), (SW - 166, 556), (SW - 168, 493)], h, w)
    ribm = np.clip(hem + cuffL + cuffR + collar, 0, 1) * m
    col = col * (1 - ribm[..., None]) + np.array((30, 44, 92), np.float32) * ribm[..., None]
    knit = st * (1 - ribm) + _rib(h, w) * ribm
    col *= (0.86 + 0.2 * knit)[..., None]                   # the darker gaps between stitches
    # garment form: bevel, gentle drape folds, sleeve seams, a softly rounded chest
    height = _bevel(m, 26) * 0.9
    height += 0.05 * noise2((h, w), 90, seed + 3) * m
    height -= 0.18 * np.exp(-((xx - 188) / 7) ** 2) * (yy > 260) + 0.18 * np.exp(-((xx - (SW - 188)) / 7) ** 2) * (yy > 260)
    height += 0.25 * np.clip(1 - ((xx - w / 2) / 190) ** 2, 0, 1) * (yy > 90) * (yy < 640)
    height = height * 10 + knit * 2.6 * m
    col = shade(cv2.GaussianBlur(height, (0, 0), 0.8), col, amb=0.68, dif=0.42, spec=0.12, shin=18)
    col *= (1 - 0.15 * np.abs((xx - w / 2) / (w / 2)) ** 3)[..., None]
    fuzz = np.clip(noise2((h, w), 1.0, seed + 9) * 0.5, -1, 1)
    edge = np.clip(m + fuzz * 0.25 * (m > 0.02) * (m < 0.98), 0, 1)     # a slightly woolly silhouette
    return premul(col, edge)


def hanger(seed=4):
    """Wooden hanger with a brass hook; returns (sprite, (peg_x, peg_y) in sprite px, bar_y)."""
    w, h = 600, 230
    ss = 4
    bar = np.zeros((h * ss, w * ss), np.uint8)
    pts = [(24, 210), (150, 172), (300, 140), (450, 172), (576, 210)]
    cv2.polylines(bar, [np.round(np.array(pts) * ss).astype(np.int32)], False, 255, 26 * ss, cv2.LINE_AA)
    bar = cv2.resize(bar, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    hook = np.zeros((h * ss, w * ss), np.uint8)
    hp = [(300, 140), (300, 82)] + [(326 + 26 * math.cos(a), 82 - 26 * math.sin(a))
                                    for a in np.linspace(math.pi, -0.55, 40)]
    cv2.polylines(hook, [np.round(np.array(hp) * ss).astype(np.int32)], False, 255, 9 * ss, cv2.LINE_AA)
    hook = cv2.resize(hook, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    wood = np.zeros((h, w, 3), np.float32) + np.array((156, 104, 62), np.float32)
    grain = np.sin(xx / 7 + noise2((h, w), 30, seed) * 2.2) * 0.5 + 0.5
    wood *= (0.86 + 0.16 * grain)[..., None]
    brass = np.zeros((h, w, 3), np.float32) + np.array(GOLD, np.float32)
    col = wood * (1 - hook[..., None]) + brass * hook[..., None]
    a = np.clip(bar + hook, 0, 1)
    height = _bevel(bar, 10) * 0.8 + _bevel(hook, 4) * 0.8
    col = shade(height * 10, col, amb=0.7, dif=0.4, spec=0.5, shin=30)
    return premul(col, a), (326, 58)


def peg(r=22):
    n = 2 * r + 8
    m = np.zeros((n * 4, n * 4), np.uint8)
    cv2.circle(m, (n * 2, n * 2), r * 4, 255, -1, cv2.LINE_AA)
    m = cv2.resize(m, (n, n), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    col = np.zeros((n, n, 3), np.float32) + np.array((170, 132, 70), np.float32)
    col = shade(_bevel(m, r * 0.9) * 14, col, amb=0.66, dif=0.45, spec=0.7, shin=40)
    return premul(col, m)


def heart(px=90, colr=EMPH):
    n = px
    ss = 4
    m = np.zeros((n * ss, n * ss), np.uint8)
    pts = []
    for a in np.linspace(0, 2 * math.pi, 200):
        x = 16 * math.sin(a) ** 3
        y = -(13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))
        pts.append((n / 2 + x * n / 36, n / 2 + y * n / 36 - n * 0.02))
    cv2.fillPoly(m, [np.round(np.array(pts) * ss).astype(np.int32)], 255, cv2.LINE_AA)
    m = cv2.resize(m, (n, n), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    col = np.zeros((n, n, 3), np.float32) + np.array(colr, np.float32)
    col = shade(_bevel(m, n * 0.22) * 16, col, amb=0.7, dif=0.4, spec=0.6, shin=30)
    return premul(col, m)
