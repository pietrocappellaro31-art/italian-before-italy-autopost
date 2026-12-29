"""Original illustrated bus-stop sign and bus ticket (29 Dec 2026), for "Dov'è la fermata?" / "Dove si compra il
biglietto?": a blue enamel FERMATA panel with a white bus pictogram on a grey metal pole, and a paper BIGLIETTO with a
red band, perforated edge and barcode. The panel's back face is the ticket, so the sign can flip into it.
Premultiplied float RGBA sprites, shaded with the studio light like the Peperoni and Natale art."""
import cv2
import numpy as np

from ibi_studio import EMPH, NAVY, noise2, premul, shade, text_mask
from xmas_art import _bevel, _rrect

BLUE = (34, 78, 156)
METAL = (150, 152, 160)
PAPER = (246, 236, 210)


def _stamp(dst, s, kind, px, col, cx, cy, wght=None):
    m, pad, _ = text_mask(s, kind, px, wght)
    h, w = m.shape
    x0, y0 = int(cx - w / 2), int(cy - h / 2)
    H, W = dst.shape[:2]
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    mm = m[ya - y0:yb - y0, xa - x0:xb - x0][..., None]
    dst[ya:yb, xa:xb] = dst[ya:yb, xa:xb] * (1 - mm) + np.array(col, np.float32) * mm
    out = np.zeros(dst.shape[:2], np.float32)
    out[ya:yb, xa:xb] = mm[..., 0]
    return out


def pole(h=620, w=40, seed=2):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    u = (xx - w / 2) / (w / 2)
    m = np.clip(w / 2 - np.abs(xx - w / 2 + 0.5) + 0.5, 0, 1)
    col = np.zeros((h, w, 3), np.float32) + np.array(METAL, np.float32)
    col += noise2((h, w), 1.0, seed)[..., None] * 3
    col = shade(np.sqrt(np.clip(1 - u * u, 0, 1)) * 18, col, amb=0.62, dif=0.45, spec=0.9, shin=50)
    return premul(col, m)


def bus_icon(h, w):
    """White bus pictogram mask (front three-quarter, simple): body, windows, wheels."""
    ss = 4
    m = np.zeros((h * ss, w * ss), np.uint8)
    cv2.rectangle(m, (int(w * 0.08 * ss), int(h * 0.08 * ss)), (int(w * 0.92 * ss), int(h * 0.8 * ss)), 255, -1)
    m = cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    body = np.maximum(m, 0)
    body = cv2.GaussianBlur(body, (0, 0), 3)
    body = np.clip((body - 0.5) * 6 + 0.5, 0, 1)
    win = np.zeros((h * ss, w * ss), np.uint8)
    for i in range(3):
        x0 = w * (0.15 + i * 0.25)
        cv2.rectangle(win, (int(x0 * ss), int(h * 0.18 * ss)), (int((x0 + w * 0.2) * ss), int(h * 0.46 * ss)), 255, -1)
    win = cv2.resize(win, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    wh = np.zeros((h * ss, w * ss), np.uint8)
    for x in (0.27, 0.73):
        cv2.circle(wh, (int(w * x * ss), int(h * 0.82 * ss)), int(h * 0.13 * ss), 255, -1, cv2.LINE_AA)
    wh = cv2.resize(wh, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    return np.clip(body - win * 0.95, 0, 1), wh


def sign(w=560, h=400, seed=4):
    """Blue enamel panel: white border, bus pictogram and FERMATA."""
    m = _rrect(h, w, 38)
    col = np.zeros((h, w, 3), np.float32) + np.array(BLUE, np.float32)
    col += noise2((h, w), 60, seed)[..., None] * 4
    inner = _rrect(h - 36, w - 36, 26)
    ring = m.copy()
    ring[18:h - 18, 18:w - 18] -= inner
    ring = np.clip(ring, 0, 1)
    col = col * (1 - ring[..., None]) + 250 * ring[..., None]
    ih, iw = 150, 250
    body, wh = bus_icon(ih, iw)
    y0, x0 = 62, (w - iw) // 2
    for mm, c in ((body, 250), (wh, 250)):
        reg = col[y0:y0 + ih, x0:x0 + iw]
        reg[:] = reg * (1 - mm[..., None]) + c * mm[..., None]
    _stamp(col, "FERMATA", "black", 96, (250, 250, 250), w / 2, 300)
    hgt = _bevel(m, 24) * 0.8 + 0.12 * ring
    col = shade(hgt * 9, col, amb=0.7, dif=0.38, spec=0.7, shin=40)
    return premul(col, m)


def ticket(w=560, h=400, seed=6):
    """Paper ticket, same size as the panel so the flip swaps them: red band with BUS, BIGLIETTO, barcode, perforation."""
    m = _rrect(h, w, 24)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    # perforation notches along the right edge of the stub
    sx = w - 130
    for y in np.arange(20, h, 34):
        m *= np.clip(np.hypot(xx - sx, yy - y) - 6, 0, 1)
    col = np.zeros((h, w, 3), np.float32) + np.array(PAPER, np.float32)
    col += noise2((h, w), 1.0, seed)[..., None] * 4 + noise2((h, w), 80, seed + 1)[..., None] * 4
    band = (yy < 110).astype(np.float32)
    col = col * (1 - band[..., None]) + np.array(EMPH, np.float32) * band[..., None]
    _stamp(col, "BUS", "black", 72, (250, 244, 230), (sx) / 2, 58)
    _stamp(col, "BIGLIETTO", "black", 64, NAVY, sx / 2, 200)
    # barcode
    rng = np.random.default_rng(seed)
    x = 70
    while x < sx - 70:
        bw = int(rng.integers(2, 7))
        col[262:340, x:x + bw] = np.array(NAVY, np.float32) * 0.9
        x += bw + int(rng.integers(3, 8))
    # stub: a dashed line and a gold validation square
    dash = ((np.abs(xx - sx) < 1.5) & ((yy // 12) % 2 == 0)).astype(np.float32)
    col *= (1 - 0.5 * dash)[..., None]
    sq = ((np.abs(xx - (sx + 65)) < 40) & (np.abs(yy - 250) < 40)).astype(np.float32)
    sq = cv2.GaussianBlur(sq, (0, 0), 1.0)
    rim = sq - cv2.erode(sq, np.ones((9, 9), np.uint8))
    col = col * (1 - 0.8 * rim[..., None]) + np.array((196, 160, 84), np.float32) * 0.8 * rim[..., None]
    curl = 0.25 * np.clip((xx - w * 0.6) / (w * 0.4), 0, 1) ** 2
    col = shade((_bevel(m, 10) * 0.4 + curl) * 9, col, amb=0.76, dif=0.32, spec=0.25, shin=20)
    return premul(col, m)
