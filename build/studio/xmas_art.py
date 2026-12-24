"""Original illustrated Christmas artwork (24 Dec 2026): a wrapped gift (body, lid with bow), tissue paper, a gift
tag and confetti. All sprites are premultiplied float RGBA, shaded with the studio light like the Peperoni art."""
import math

import cv2
import numpy as np

from ibi_studio import EMPH, GOLD, NAVY, halftone, noise2, paper, premul, shade

WRAP = (172, 30, 40)
RIBBON = (214, 170, 66)


def _rrect(h, w, r, ss=4):
    m = np.zeros((h * ss, w * ss), np.uint8)
    R = r * ss
    cv2.rectangle(m, (R, 0), (w * ss - R, h * ss), 255, -1)
    cv2.rectangle(m, (0, R), (w * ss, h * ss - R), 255, -1)
    for cx, cy in [(R, R), (w * ss - R, R), (R, h * ss - R), (w * ss - R, h * ss - R)]:
        cv2.circle(m, (cx, cy), R, 255, -1, cv2.LINE_AA)
    return cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255


def _bevel(m, px):
    d = cv2.distanceTransform((m > 0.5).astype(np.uint8), cv2.DIST_L2, 5)
    return np.sqrt(np.clip(d / px, 0, 1))


def _wrap_paper(h, w, seed):
    """Red wrapping paper with a printed pattern of small gold stars and cream dots."""
    col = np.zeros((h, w, 3), np.float32) + np.array(WRAP, np.float32)
    col *= (1.04 - 0.1 * np.linspace(0, 1, h, dtype=np.float32))[:, None, None]
    col += noise2((h, w), 1.0, seed)[..., None] * 3 + noise2((h, w), 60, seed + 1)[..., None] * 4
    cell = 74
    for j, y in enumerate(range(-cell, h + cell, cell)):
        for i, x in enumerate(range(-cell, w + cell, cell)):
            ox = x + (cell / 2 if j % 2 else 0)
            if (i + j) % 2 == 0:
                pts = []
                for k in range(10):
                    a = -math.pi / 2 + k * math.pi / 5
                    r = 15 if k % 2 == 0 else 6.5
                    pts.append((ox + r * math.cos(a), y + r * math.sin(a)))
                cv2.fillPoly(col, [np.round(np.array(pts) * 8).astype(np.int32)], (226, 190, 98), cv2.LINE_AA, 3)
            else:
                cv2.circle(col, (int(ox * 8), int(y * 8)), 5 * 8, (244, 226, 204), -1, cv2.LINE_AA, 3)
    return col


def _ribbon(col, height, m, x0, x1, base=0.10):
    """Vertical satin ribbon between x0 and x1 (in place)."""
    h, w = m.shape
    xx = np.arange(w, dtype=np.float32)
    u = np.clip((xx - x0) / (x1 - x0), 0, 1)
    band = ((xx >= x0) & (xx <= x1)).astype(np.float32)
    band = cv2.GaussianBlur(band[None], (0, 0), 0.8)[0]
    sat = 0.82 + 0.3 * np.exp(-((u - 0.38) / 0.12) ** 2) - 0.12 * np.abs(u - 0.5) * 2
    rc = np.array(RIBBON, np.float32)[None, None] * sat[None, :, None]
    edge = np.exp(-((u - 0.06) / 0.025) ** 2) + np.exp(-((u - 0.94) / 0.025) ** 2)
    rc = rc * (1 - 0.25 * edge[None, :, None])
    B = (band[None, :] * m)[..., None]
    col[:] = col * (1 - B) + rc * B
    height[:] = height + B[..., 0] * (base + 0.03 * np.sin(u * math.pi))[None, :]


def gift_body(w=600, h=430, seed=3):
    m = _rrect(h, w, 10)
    col = _wrap_paper(h, w, seed)
    height = _bevel(m, 14) * 0.5
    rw = 96
    _ribbon(col, height, m, w / 2 - rw / 2, w / 2 + rw / 2)
    col = shade(height * 12, col, amb=0.72, dif=0.36, spec=0.22, shin=30)
    top = np.exp(-np.arange(h, dtype=np.float32) / 26)[:, None, None]           # the lid's shadow on the body
    col *= 1 - 0.35 * top
    return premul(col, m)


def gift_open_top(w=600, seed=5):
    """The open box seen from the front: dark inner back wall and crumpled cream tissue paper above the rim."""
    h = 190
    a = np.zeros((h, w), np.float32)
    col = np.zeros((h, w, 3), np.float32)
    height = np.zeros((h, w), np.float32)
    rng = np.random.default_rng(seed)
    pts = [(0, h)]
    x = 0
    while x < w:
        x += rng.uniform(50, 90)
        pts.append((min(x, w), h - rng.uniform(80, 140)))
        x += rng.uniform(40, 70)
        pts.append((min(x, w), h - rng.uniform(45, 75)))
    pts.append((w, h))
    poly = np.round(np.array(pts) * 4).astype(np.int32)
    cv2.fillPoly(a, [poly], 1, cv2.LINE_AA, 2)
    a = np.clip(cv2.GaussianBlur(a, (0, 0), 9) * 2.2 - 0.6, 0, 1) * (np.arange(h)[:, None] < h - 2)
    tissue = paper(h, w, seed, (250, 244, 232), 3)
    crease = np.abs(noise2((h, w), 9, seed + 2)) * 0.6 + np.abs(noise2((h, w), 22, seed + 3)) * 0.4
    height = a * (0.3 + 0.25 * crease) * (np.linspace(0.4, 1, h, dtype=np.float32)[:, None])
    col = shade(height * 14, tissue, amb=0.86, dif=0.2, spec=0.08, shin=20)
    col *= (1 - 0.28 * np.clip((np.arange(h)[:, None] - (h - 30)) / 30, 0, 1))[..., None]
    return premul(col, a)


def gift_lid(w=660, h=118, seed=4):
    m = _rrect(h, w, 12)
    col = _wrap_paper(h, w, seed) * 1.04
    height = _bevel(m, 12) * 0.5
    rw = 102
    _ribbon(col, height, m, w / 2 - rw / 2, w / 2 + rw / 2, 0.12)
    col = shade(height * 12, col, amb=0.74, dif=0.36, spec=0.25, shin=30)
    col *= (1 - 0.16 * np.linspace(0, 1, h, dtype=np.float32) ** 2)[:, None, None]
    return premul(col, m)


def bow(px=300):
    """Two satin loops, a knot and two tails with V-cut ends, drawn as shaded height maps."""
    n = px
    ss = 4
    c = n / 2
    a = np.zeros((n * ss, n * ss), np.uint8)
    inner = np.zeros_like(a)
    for side in (-1, 1):
        cx, cy = c + side * n * 0.22, c - n * 0.05
        ang = -side * 22
        cv2.ellipse(a, (int(cx * ss), int(cy * ss)), (int(n * 0.24 * ss), int(n * 0.15 * ss)), ang, 0, 360, 255, -1,
                    cv2.LINE_AA)
        cv2.ellipse(inner, (int((cx + side * n * 0.03) * ss), int(cy * ss)), (int(n * 0.14 * ss), int(n * 0.06 * ss)),
                    ang, 0, 360, 255, -1, cv2.LINE_AA)
        tail = np.array([[c + side * n * 0.03, c + n * 0.04], [c + side * n * 0.12, c + n * 0.06],
                         [c + side * n * 0.30, c + n * 0.42], [c + side * n * 0.22, c + n * 0.36],
                         [c + side * n * 0.17, c + n * 0.45]], np.float32)
        cv2.fillPoly(a, [np.round(tail * ss).astype(np.int32)], 255, cv2.LINE_AA)
    cv2.ellipse(a, (int(c * ss), int((c - n * 0.02) * ss)), (int(n * 0.085 * ss), int(n * 0.1 * ss)), 0, 0, 360, 255,
                -1, cv2.LINE_AA)
    a = cv2.resize(a, (n, n), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    inner = cv2.resize(inner, (n, n), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    height = _bevel(a, n * 0.05) * 0.6 - cv2.GaussianBlur(inner, (0, 0), n * 0.02) * 0.35
    col = np.zeros((n, n, 3), np.float32) + np.array(RIBBON, np.float32)
    deep = np.array((150, 96, 30), np.float32)
    col = col * (1 - 0.55 * inner[..., None]) + deep * (0.55 * inner[..., None])
    col += noise2((n, n), 0.9, 7)[..., None] * 2
    col = shade(cv2.GaussianBlur(height, (0, 0), 2) * 16, col, amb=0.7, dif=0.42, spec=0.55, shin=36)
    return premul(col, a)


def lid_with_bow(bpx=350):
    lid = gift_lid()
    b = bow(bpx)
    top = int(bpx * 0.72)
    h, w = lid.shape[0] + top, lid.shape[1]
    out = np.zeros((h, w, 4), np.float32)
    out[top:] = lid
    y0, x0 = top - int(bpx * 0.78), w // 2 - bpx // 2
    sub = b[max(0, -y0):]
    yy0 = max(0, y0)
    reg = out[yy0:yy0 + sub.shape[0], x0:x0 + bpx]
    sub = sub[:reg.shape[0]]
    reg[:] = reg * (1 - sub[..., 3:4]) + sub
    return out, top


def tag(w=820, h=430, seed=12):
    """A cream gift tag: notched left end with a punched, gold-ringed hole and a thin red border."""
    ss = 4
    m = np.zeros((h * ss, w * ss), np.uint8)
    notch = 120
    pts = np.array([[notch, 0], [w - 24, 0], [w, 24], [w, h - 24], [w - 24, h], [notch, h], [0, h / 2]], np.float32)
    cv2.fillPoly(m, [np.round(pts * ss).astype(np.int32)], 255, cv2.LINE_AA)
    hole = (int(64 * ss), int(h / 2 * ss))
    cv2.circle(m, hole, 17 * ss, 0, -1, cv2.LINE_AA)
    m = cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    col = paper(h, w, seed, (252, 247, 234), 4)
    ring = np.zeros((h, w), np.float32)
    cv2.circle(ring, (64, h // 2), 23, 1, 6, cv2.LINE_AA)
    col = col * (1 - ring[..., None]) + np.array(GOLD, np.float32) * ring[..., None]
    border = np.zeros((h * ss, w * ss), np.uint8)
    ip = np.array([[notch + 16, 18], [w - 34, 18], [w - 18, 34], [w - 18, h - 34], [w - 34, h - 18],
                   [notch + 16, h - 18], [30, h / 2]], np.float32)
    cv2.polylines(border, [np.round(ip * ss).astype(np.int32)], True, 255, 3 * ss, cv2.LINE_AA)
    border = cv2.resize(border, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    col = col * (1 - border[..., None] * 0.85) + np.array(EMPH, np.float32) * border[..., None] * 0.85
    height = _bevel(m, 8) * 0.3 + ring * 0.2
    col = shade(height * 8, col, amb=0.8, dif=0.25, spec=0.1, shin=20)
    out = premul(col, m)
    sh = cv2.warpAffine(cv2.GaussianBlur(m, (0, 0), 14), np.float32([[1, 0, 10], [0, 1, 18]]), (w, h)) * 0.3
    shadow = premul(np.zeros((h, w, 3), np.float32) + np.array((60, 40, 30), np.float32), sh)
    return out, shadow


def halftone_shadow(w, h, cell=16):
    """The house halftone shadow (red dots, as under the Peperoni plate), an ellipse under an object."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = ((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2
    amt = np.clip(1 - d, 0, 1) ** 0.8 * 0.6
    ht = halftone(h, w, cell, amt)
    return premul(np.zeros((h, w, 3), np.float32) + np.array(EMPH, np.float32), ht * 0.85)


def confetti_sprites():
    out = []
    for k, c in enumerate([(200, 36, 44), (222, 182, 80), (60, 132, 66), (248, 238, 220), (24, 36, 82)]):
        m = _rrect(30, 16, 3)
        col = np.zeros((30, 16, 3), np.float32) + np.array(c, np.float32)
        col *= (0.9 + 0.2 * np.linspace(0, 1, 16, dtype=np.float32))[None, :, None]
        out.append(premul(col, m))
    return out
