"""Original illustrated alarm clock (30 Dec 2026), for "Buon anno: one N or two?": a round red twin-bell alarm clock
with gold bells, a gold hammer, little navy feet, an ivory face with 60 ticks and big 12 / 3 / 6 / 9, and separate
hour, minute and second hands that pivot at the sprite centre. Premultiplied float RGBA sprites, shaded with the
studio light like the Peperoni and Natale art. Reuses the timer's helpers (taxi timer, 27 Dec)."""
import math

import cv2
import numpy as np
from PIL import Image, ImageDraw

from ibi_studio import EMPH, GOLD, NAVY, font, noise2, premul, shade
from timer_art import _disc
from xmas_art import _bevel

BW, BH = 820, 860            # body sprite
CX, CY = 410, 450            # dial centre in the body sprite
R_OUT, R_FACE = 330, 288
FACE = (252, 247, 236)
RED = (196, 38, 46)


def body(seed=30):
    """Red case, ivory face, two feet (bells and hammer are separate sprites so they can ring)."""
    h, w = BH, BW
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    rim = _disc(h, w, CX, CY, R_OUT)
    face = _disc(h, w, CX, CY, R_FACE)
    feet = np.zeros((h * 4, w * 4), np.uint8)
    for s in (-1, 1):
        a = math.radians(90 + s * 42)
        fx, fy = CX + (R_OUT - 10) * math.cos(a), CY + (R_OUT - 10) * math.sin(a)
        box = cv2.boxPoints(((fx * 4, (fy + 40) * 4), (46 * 4, 110 * 4), -s * 30))
        cv2.fillPoly(feet, [np.round(box).astype(np.int32)], 255, cv2.LINE_AA)
        cv2.circle(feet, (int((fx - s * 30) * 4), int((fy + 88) * 4)), 30 * 4, 255, -1, cv2.LINE_AA)
    feet = cv2.resize(feet, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    feet *= (1 - rim)
    m = np.clip(rim + feet, 0, 1)
    col = np.zeros((h, w, 3), np.float32) + np.array(RED, np.float32)
    col += noise2((h, w), 1.0, seed)[..., None] * 3
    col = col * (1 - feet[..., None]) + np.array(NAVY, np.float32) * feet[..., None]
    col = col * (1 - face[..., None]) + np.array(FACE, np.float32) * face[..., None]
    col += noise2((h, w), 70, seed + 2)[..., None] * 2 * face[..., None]
    height = _bevel(rim, 40) * 1.0 + _bevel(feet, 12) * 0.6
    d = np.hypot(xx - CX, yy - CY)
    height -= 0.35 * face * (1 - np.clip((R_FACE - d) / 30, 0, 1))
    height += 0.06 * face
    col = shade(cv2.GaussianBlur(height * 12, (0, 0), 0.8), col, amb=0.7, dif=0.38, spec=0.6, shin=36)
    inner = np.clip(1 - (R_FACE - np.hypot(xx - CX + 10, yy - CY + 14)) / 26, 0, 1) * face
    col *= (1 - 0.22 * inner)[..., None]
    return premul(col, m)


def dial():
    """Ticks and the numbers 12, 3, 6, 9 in navy (transparent overlay for the face)."""
    h, w = BH, BW
    im = Image.new("L", (w * 2, h * 2), 0)
    d = ImageDraw.Draw(im)
    for i in range(60):
        a = math.radians(i * 6 - 90)
        r0 = R_FACE - (42 if i % 5 == 0 else 24)
        r1 = R_FACE - 12
        wd = 10 if i % 5 == 0 else 4
        d.line([(2 * (CX + r0 * math.cos(a)), 2 * (CY + r0 * math.sin(a))),
                (2 * (CX + r1 * math.cos(a)), 2 * (CY + r1 * math.sin(a)))], fill=255, width=wd)
    f = font("black", 132)
    for n, i in [("12", 0), ("3", 15), ("6", 30), ("9", 45)]:
        a = math.radians(i * 6 - 90)
        r = R_FACE - 102
        d.text((2 * (CX + r * math.cos(a)), 2 * (CY + r * math.sin(a))), n, font=f, fill=255, anchor="mm")
    m = cv2.resize(np.asarray(im, np.float32) / 255, (w, h), interpolation=cv2.INTER_AREA)
    return premul(np.zeros((h, w, 3), np.float32) + np.array(NAVY, np.float32), m)


def hand(L, wd, tail=0, colour=NAVY, tip=False):
    """A hand pointing up with its pivot at the sprite centre."""
    n = 2 * L + 20
    ss = 4
    m = np.zeros((n * ss, n * ss), np.uint8)
    c = n / 2
    if tip:
        pts = [(c - wd / 2, c + tail), (c + wd / 2, c + tail), (c + wd / 2, c - L + 20), (c, c - L), (c - wd / 2, c - L + 20)]
    else:
        pts = [(c - wd / 2, c + tail), (c + wd / 2, c + tail), (c + wd * 0.3, c - L + wd * 0.3), (c, c - L),
               (c - wd * 0.3, c - L + wd * 0.3)]
    cv2.fillPoly(m, [np.round(np.array(pts) * ss).astype(np.int32)], 255, cv2.LINE_AA)
    if tail:
        cv2.circle(m, (int(c * ss), int((c + tail) * ss)), int(wd * 1.3 * ss), 255, -1, cv2.LINE_AA)
    m = cv2.resize(m, (n, n), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    col = np.zeros((n, n, 3), np.float32) + np.array(colour, np.float32)
    col = shade(_bevel(m, 6) * 10, col, amb=0.74, dif=0.38, spec=0.5, shin=30)
    return premul(col, m)


def cap(r=30):
    n = 2 * r + 8
    m = _disc(n, n, n / 2, n / 2, r)
    col = np.zeros((n, n, 3), np.float32) + np.array(GOLD, np.float32)
    col = shade(_bevel(m, r * 0.9) * 14, col, amb=0.66, dif=0.45, spec=0.8, shin=40)
    return premul(col, m)


def bell(seed=5):
    """One gold dome bell (pointing up) with a small knob; the sprite centre is the dome's base centre."""
    w, h = 260, 260
    ss = 4
    m = np.zeros((h * ss, w * ss), np.uint8)
    cv2.ellipse(m, (int(w / 2 * ss), int(170 * ss)), (int(108 * ss), int(118 * ss)), 0, 180, 360, 255, -1, cv2.LINE_AA)
    cv2.ellipse(m, (int(w / 2 * ss), int(170 * ss)), (int(118 * ss), int(16 * ss)), 0, 0, 360, 255, -1, cv2.LINE_AA)
    cv2.circle(m, (int(w / 2 * ss), int(42 * ss)), int(20 * ss), 255, -1, cv2.LINE_AA)
    cv2.rectangle(m, (int((w / 2 - 12) * ss), int(170 * ss)), (int((w / 2 + 12) * ss), int(226 * ss)), 255, -1)
    m = cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    col = np.zeros((h, w, 3), np.float32) + np.array((214, 172, 82), np.float32)
    col += noise2((h, w), 1.0, seed)[..., None] * 3
    col = shade(_bevel(m, 40) * 14, col, amb=0.64, dif=0.46, spec=0.9, shin=46)
    return premul(col, m)


def hammer():
    """The gold striker between the bells: a short rod with a ball, pivot at the sprite centre (pointing up)."""
    n = 220
    ss = 4
    m = np.zeros((n * ss, n * ss), np.uint8)
    c = n / 2
    cv2.rectangle(m, (int((c - 7) * ss), int((c - 82) * ss)), (int((c + 7) * ss), int(c * ss)), 255, -1)
    cv2.circle(m, (int(c * ss), int((c - 90) * ss)), int(20 * ss), 255, -1, cv2.LINE_AA)
    m = cv2.resize(m, (n, n), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    col = np.zeros((n, n, 3), np.float32) + np.array((200, 160, 78), np.float32)
    col = shade(_bevel(m, 10) * 12, col, amb=0.66, dif=0.45, spec=0.8, shin=40)
    return premul(col, m)


def ring_lines(px=300):
    """Little 'ringing' strokes (three short arcs), red, drawn beside a bell while it rings."""
    n = px
    m = np.zeros((n * 4, n * 4), np.uint8)
    for i, r in enumerate((60, 100, 140)):
        cv2.ellipse(m, (int(n / 2 * 4), int(n / 2 * 4)), (r * 4, r * 4), 0, -35, 35, 255, 9 * 4 // 2, cv2.LINE_AA)
    m = cv2.resize(m, (n, n), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    return premul(np.zeros((n, n, 3), np.float32) + np.array(EMPH, np.float32), m)


def glow(r=520, colr=(255, 214, 120)):
    yy, xx = np.mgrid[0:r, 0:r].astype(np.float32)
    d = ((xx - r / 2) / (r / 2)) ** 2 + ((yy - r / 2) / (r / 2)) ** 2
    a = np.clip(1 - d, 0, 1) ** 2 * 0.5
    return premul(np.zeros((r, r, 3), np.float32) + np.array(colr, np.float32), a)

