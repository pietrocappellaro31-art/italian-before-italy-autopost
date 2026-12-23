"""Original illustrated food artwork for the Peperoni Reel (rebuilt 22 Dec 2026): Neapolitan pizza base,
spicy salami slices, roasted bell-pepper strips, the salami-textured letter P, the navy plate and the comanda."""
import math

import cv2
import numpy as np

from ibi_studio import (EMPH, GOLD, GREY, INK, NAVY, comp, font, noise2, paper, premul, shade, text_mask,
                        halftone)

PEPC = [(204, 36, 24), (242, 184, 30), (64, 140, 52)]
SECOND = {0: (232, 96, 26), 1: (200, 170, 44), 2: (112, 152, 42)}


def basil_leaf(n, x, y, L, ang, col, alpha, height):
    """A veined basil leaf, widest near the stalk, pointed tip, slight curl."""
    pts_l, pts_r = [], []
    for u in np.linspace(0, 1, 40):
        w = (math.sin(math.pi * u ** 0.75) ** 0.9) * (1 - 0.35 * u * u) * L * 0.42
        pts_l.append((u * L - L / 2, -w * 1.06))
        pts_r.append((u * L - L / 2 + 0.03 * L * math.sin(u * math.pi), w * 0.94))
    pts = np.array(pts_l + pts_r[::-1], np.float32)
    c, s = math.cos(ang), math.sin(ang)
    R = np.array([[c, -s], [s, c]], np.float32)
    P = pts @ R.T + np.array([x, y], np.float32)
    m = np.zeros((n, n), np.float32)
    cv2.fillPoly(m, [np.round(P * 4).astype(np.int32)], 1, cv2.LINE_AA, shift=2)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    lu = ((xx - x) * c + (yy - y) * s) / L + 0.5
    lv = (-(xx - x) * s + (yy - y) * c) / L
    vein = np.exp(-(lv / 0.012) ** 2) * (lu > 0.02) * (lu < 0.95)
    side = np.exp(-((np.abs(lv) - (lu % 0.16) * 1.4) / 0.01) ** 2) * (lu < 0.85) * (np.abs(lv) < 0.3)
    g = np.array((58, 128, 52), np.float32) * (0.85 + 0.25 * np.clip(0.5 - lu, -0.5, 0.5))[..., None]
    g = g * (1 - (vein * 0.35 + side * 0.15)[..., None]) + np.array((150, 200, 120)) * (vein * 0.35)[..., None]
    col[:] = col * (1 - m[..., None]) + g * m[..., None]
    alpha[:] = np.maximum(alpha, m)
    height[:] = height * (1 - m) + m * (0.06 + 0.04 * np.cos(lv * 9)) - vein * 0.01 * m


def pizza(R, seed=21):
    """Returns premultiplied RGBA (2R+pad square)."""
    rng = np.random.default_rng(seed)
    pad = int(R * 0.14)
    n = int(2 * R + 2 * pad)
    c = n / 2
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32) - c
    rr = np.sqrt(xx * xx + yy * yy)
    th = np.arctan2(yy, xx)
    nz = noise2((n, n), R * 0.22, seed + 1)
    Rc = R * (0.905 + 0.012 * nz)
    wv = R * (0.074 + 0.01 * noise2((n, n), R * 0.18, seed + 2))
    lobes = 0.85 + 0.18 * np.sin(th * 9 + 2 * nz) + 0.1 * np.sin(th * 23 + seed)
    h = np.exp(-((rr - Rc) / wv) ** 2) * lobes
    blisters = np.zeros((n, n), np.float32)
    for _ in range(18):
        a = rng.uniform(0, 2 * math.pi)
        br = R * rng.uniform(0.022, 0.05)
        rad = R * rng.uniform(0.87, 0.95)
        d = np.sqrt((xx - rad * math.cos(a)) ** 2 + (yy - rad * math.sin(a)) ** 2) / br
        b = np.clip(1 - d * d, 0, 1) ** 0.6
        h += b * 0.14
        blisters = np.maximum(blisters, b)
    edge_r = R * (0.985 + 0.006 * noise2((n, n), R * 0.12, seed + 3) + 0.006 * np.sin(th * 11))
    alpha = np.clip(edge_r - rr + 0.5, 0, 1).astype(np.float32)
    dough, gold = np.array((238, 208, 152), np.float32), np.array((208, 138, 66), np.float32)
    k = np.clip((h - 0.1) / 0.75, 0, 1)[..., None] ** 0.8
    col = dough * (1 - k) + gold * k
    brown = np.clip(noise2((n, n), R * 0.05, seed + 14) * 0.5 + 0.5, 0, 1)[..., None] * k
    col = col * (1 - brown * 0.35) + np.array((176, 104, 50), np.float32) * brown * 0.35
    spots = np.zeros((n, n), np.float32)
    for _ in range(int(R * 0.35)):
        a0 = rng.uniform(0, 2 * math.pi)
        for _k in range(int(rng.integers(1, 5))):
            a = a0 + rng.normal(0, 0.04)
            rad = R * rng.uniform(0.86, 0.97)
            r_ = R * rng.uniform(0.004, 0.012)
            cv2.ellipse(spots, (int(c + rad * math.cos(a)), int(c + rad * math.sin(a))),
                        (max(1, int(r_ * rng.uniform(0.8, 1.6))), max(1, int(r_))), rng.uniform(0, 180), 0, 360, 1, -1,
                        cv2.LINE_AA)
    rough = np.clip(noise2((n, n), 3, seed + 4) * 0.5 + 0.7, 0, 1)
    leop = np.clip(cv2.GaussianBlur(spots, (0, 0), 1.2) * rough + blisters * rough * 0.9, 0, 1)
    col = col * (1 - leop[..., None] * 0.85) + np.array((46, 28, 20), np.float32) * leop[..., None] * 0.85
    soot = cv2.GaussianBlur(leop, (0, 0), R * 0.01) * 0.35
    col = col * (1 - soot[..., None]) + np.array((120, 70, 40), np.float32) * soot[..., None]
    # sauce: thick in the middle, a translucent wash at the rim, crushed tomato, darker reduction, lighter pulp
    s_edge = R * 0.80 + R * 0.013 * noise2((n, n), R * 0.1, seed + 7) + R * 0.012 * np.sin(th * 6 + 1)
    cover = np.clip((s_edge - rr) / (R * 0.012), 0, 1)
    thick = np.clip((s_edge - rr) / (R * 0.09), 0, 1)
    var = noise2((n, n), R * 0.07, seed + 8)
    chunk = np.clip((noise2((n, n), R * 0.022, seed + 17) - 0.8) * 1.2, 0, 1)
    sc = np.array((168, 30, 20), np.float32) + (np.array((222, 66, 36), np.float32) - (168, 30, 20)) * \
        np.clip(0.42 + 0.3 * var, 0, 1)[..., None]
    red_ = np.clip((noise2((n, n), R * 0.035, seed + 19) - 0.2) * 0.9, 0, 1)
    sc = sc * (1 - red_[..., None] * 0.42) + np.array((124, 24, 16), np.float32) * red_[..., None] * 0.42
    sc = sc * (1 - chunk[..., None] * 0.4) + np.array((232, 86, 48), np.float32) * chunk[..., None] * 0.4
    swirl = np.clip(np.sin(th * 3 + rr / (R * 0.06) + 1.5 * noise2((n, n), R * 0.08, seed + 23)) * 0.5 + 0.5, 0, 1) ** 4
    sc = sc * (1 - swirl[..., None] * 0.22) + np.array((238, 110, 60), np.float32) * swirl[..., None] * 0.22
    thin = np.array((214, 112, 64), np.float32)
    sc = sc * thick[..., None] + (thin * 0.55 + sc * 0.45) * (1 - thick[..., None])
    col = col * (1 - cover[..., None]) + sc * cover[..., None]
    oreg = (noise2((n, n), 1.2, seed + 9) > 1.9).astype(np.float32) * cover
    col = col * (1 - oreg[..., None] * 0.7) + np.array((62, 66, 28)) * oreg[..., None] * 0.7
    h = h * (1 - cover) + cover * (0.03 + 0.03 * thick + 0.015 * chunk + 0.006 * var)
    # fior di latte: pools joined by a thin melted film, translucent rims, golden blisters
    wx = xx + R * 0.035 * noise2((n, n), R * 0.05, seed + 30)
    wy = yy + R * 0.035 * noise2((n, n), R * 0.05, seed + 31)
    field = np.zeros((n, n), np.float32)
    for i in range(14):
        a = i / 14 * 2 * math.pi * 2.3 + 0.3 + rng.uniform(-0.2, 0.2)
        rad = R * rng.uniform(0.08, 0.66)
        s_ = R * (rng.uniform(0.09, 0.13) if i % 3 == 0 else rng.uniform(0.035, 0.07))
        px, py = rad * math.cos(a), rad * math.sin(a)
        an = rng.uniform(0, math.pi)
        u_ = (wx - px) * math.cos(an) + (wy - py) * math.sin(an)
        v_ = -(wx - px) * math.sin(an) + (wy - py) * math.cos(an)
        field += np.exp(-(u_ ** 2 / (1.6 * s_ * s_) + v_ ** 2 / (0.7 * s_ * s_)) / 2)
    sheet = noise2((n, n), R * 0.06, seed + 50) * 0.6 + noise2((n, n), R * 0.026, seed + 51) * 0.4
    field = field + 0.1 * np.clip(sheet, -2, 2) * np.clip(field * 2.5, 0, 1)
    film = np.clip((field - 0.24) / 0.12, 0, 1) * cover * np.clip(1 - (field - 0.33) / 0.04, 0, 1)
    col = col * (1 - film[..., None] * 0.28) + np.array((246, 206, 170), np.float32) * film[..., None] * 0.28
    moz = np.clip((field - 0.31) / 0.03, 0, 1) * cover
    body = np.clip((field - 0.36) / 0.45, 0, 1) * moz
    rim = np.clip(1 - (field - 0.32) / 0.1, 0, 1) * moz
    blis = np.zeros((n, n), np.float32)
    ring = np.zeros((n, n), np.float32)
    for _ in range(int(R * 0.12)):
        a = rng.uniform(0, 2 * math.pi)
        rad = rng.uniform(0, R * 0.75)
        x_, y_ = int(c + rad * math.cos(a)), int(c + rad * math.sin(a))
        if body[y_, x_] < 0.15:
            continue
        r_ = int(R * rng.uniform(0.008, 0.022))
        cv2.circle(blis, (x_, y_), r_, 1, -1, cv2.LINE_AA)
        cv2.circle(ring, (x_, y_), r_, 1, max(1, r_ // 3), cv2.LINE_AA)
    blis = cv2.GaussianBlur(blis, (0, 0), 1.5) * moz
    ring = cv2.GaussianBlur(ring, (0, 0), 1.2) * moz
    mc = np.array((252, 247, 232), np.float32) - np.array((10, 16, 30), np.float32) * (1 - body[..., None])
    mc = mc * (1 - rim[..., None] * 0.4) + np.array((238, 160, 118), np.float32) * rim[..., None] * 0.4
    mc = mc * (1 - blis[..., None] * 0.35) + np.array((236, 200, 130), np.float32) * blis[..., None] * 0.35
    mc = mc * (1 - ring[..., None] * 0.55) + np.array((196, 128, 58), np.float32) * ring[..., None] * 0.55
    col = col * (1 - moz[..., None]) + mc * moz[..., None]
    h = h + (0.05 + 0.18 * np.sqrt(body)) * moz + blis * 0.05
    oil = np.clip((noise2((n, n), R * 0.02, seed + 40) - 0.9) * 1.5, 0, 1) * cover * (1 - body)
    oil = np.maximum(oil, cv2.GaussianBlur(moz, (0, 0), R * 0.012) * (1 - moz) * cover * 0.8)
    col = col * (1 - oil[..., None] * 0.3) + np.array((236, 110, 30), np.float32) * oil[..., None] * 0.3
    ba = np.zeros((n, n), np.float32)
    for (a, rad) in [(0.55, 0.40), (2.3, 0.62), (3.6, 0.36), (4.9, 0.6), (5.8, 0.12), (1.5, 0.66)]:
        basil_leaf(n, c + R * rad * math.cos(a), c + R * rad * math.sin(a), R * rng.uniform(0.13, 0.22),
                   rng.uniform(0, math.pi), col, ba, h)
    hh = h * R * 0.05
    gy, gx = np.gradient(cv2.GaussianBlur(hh, (0, 0), 1.2))
    nrm = np.dstack([-gx, -gy, np.ones_like(hh)])
    nrm /= np.linalg.norm(nrm, axis=2, keepdims=True)
    from ibi_studio import LIGHT
    lam = np.clip(nrm @ LIGHT, 0, 1)
    rgb = col * (0.62 + 0.5 * lam)[..., None]
    wet = np.clip(cover * (1 - moz) * 0.7 + moz * 0.35 + ba * 0.35 + oil * 0.5, 0, 1)
    half = LIGHT + np.array([0, 0, 1], np.float32)
    half /= np.linalg.norm(half)
    rgb += (np.clip(nrm @ half, 0, 1) ** 36 * wet)[..., None] * 150
    occ = np.clip(cv2.GaussianBlur(np.maximum(moz, ba), (0, 0), R * 0.014) - np.maximum(moz, ba), 0, 1)
    rgb *= (1 - occ * 0.35)[..., None]
    return premul(np.clip(rgb, 0, 255), alpha)


def salami(S, seed):
    rng = np.random.default_rng(300 + seed)
    c = S / 2
    r = S * 0.40 * rng.uniform(0.95, 1.03)
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32) - c
    th = np.arctan2(yy, xx)
    rr = np.sqrt(xx * xx + yy * yy)
    edge = r * (1 + 0.022 * np.sin(th * 5 + seed) + 0.012 * np.sin(th * 13 + seed * 2))
    a = np.clip(edge - rr + 0.5, 0, 1).astype(np.float32)
    u = np.clip(rr / edge, 0, 1)
    col = np.dstack([172 - 40 * u ** 3, 42 - 14 * u ** 3, 38 - 12 * u ** 3]).astype(np.float32)
    col += noise2((S, S), 0.8, seed + 1)[..., None] * 7
    fat = np.clip((noise2((S, S), S * 0.03, seed + 2) - 1.35) * 2.2, 0, 1) * (u < 0.9)
    fat = np.maximum(fat, np.clip((noise2((S, S), S * 0.012, seed + 3) - 2.1) * 2.5, 0, 1) * (u < 0.9))
    col = col * (1 - fat[..., None] * 0.82) + np.array((242, 192, 170), np.float32) * fat[..., None] * 0.82
    for _ in range(int(S * 0.09)):
        an = rng.uniform(0, 2 * math.pi)
        rad = rng.uniform(0, r * 0.86)
        p_ = (int(c + rad * math.cos(an)), int(c + rad * math.sin(an)))
        if rng.random() < 0.6:
            cv2.circle(col, p_, max(1, int(S * rng.uniform(0.006, 0.011))), (64, 14, 12), -1, cv2.LINE_AA)
        else:
            cv2.ellipse(col, p_, (max(1, int(S * 0.016)), max(1, int(S * 0.007))), rng.uniform(0, 180), 0, 360,
                        (222, 92, 34), -1, cv2.LINE_AA)
    casing = np.clip(1 - np.abs(u - 0.965) / 0.03, 0, 1)
    crisp = np.clip((u - 0.78) / 0.18, 0, 1)
    col = col * (1 - crisp[..., None] * 0.3) + np.array((110, 26, 22), np.float32) * crisp[..., None] * 0.3
    col = col * (1 - casing[..., None] * 0.6) + np.array((86, 22, 18), np.float32) * casing[..., None] * 0.6
    pool = np.clip(1 - u / 0.55, 0, 1) ** 0.8
    col = col * (1 - pool[..., None] * 0.2) + np.array((214, 78, 36), np.float32) * pool[..., None] * 0.2
    height = (u ** 2.4) * S * 0.08 + fat * S * 0.004
    rgb = shade(height, col, amb=0.68, dif=0.42, spec=0.45, shin=50)
    hl = np.clip(1 - np.hypot(xx + r * 0.3, yy + r * 0.32) / (r * 0.2), 0, 1) ** 2 * 26
    return premul(np.clip(rgb + hl[..., None], 0, 255), a)


def pepper(S, colour, seed):
    """Roasted bell-pepper strip: wandering curvature and width, oblique cut ends with pale flesh, soft skin,
    uneven ripening colour, roast blisters, a pale cut wall; one in three lies flesh side up."""
    rng = np.random.default_rng(500 + seed)
    c = S / 2
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32) - c
    Ra = S * rng.uniform(0.5, 0.66)
    dx, dy = xx, yy + Ra - S * 0.03
    rr = np.sqrt(dx * dx + dy * dy)
    ang = np.arctan2(dx, dy)
    ph = rng.uniform(0, 6.28)
    Rl = Ra * (1 + 0.1 * np.sin(ang * 2.2 + ph))
    span = rng.uniform(0.66, 0.8)
    tu = np.clip(ang / span, -1.3, 1.3)
    hw = S * rng.uniform(0.12, 0.15) * (1 + 0.22 * np.sin(tu * 2.1 + ph * 0.7) + 0.08 * noise2((S, S), S * 0.06, seed + 3))
    hw = hw * (1 - 0.35 * np.clip(np.abs(tu), 0, 1) ** 5)
    v = (rr - Rl) / np.maximum(hw, 1) + 0.035 * noise2((S, S), S * 0.05, seed + 8)
    e1 = span * (1 + 0.04 * rng.uniform(-1, 1)) + 0.09 * np.clip(v, -1, 1) * rng.choice([-1, 1])
    e0 = -span * (1 + 0.04 * rng.uniform(-1, 1)) + 0.07 * np.clip(v, -1, 1) * rng.choice([-1, 1])
    inside = (1 - np.abs(v)) * hw
    endd = np.minimum(e1 - ang, ang - e0) * rr
    a = np.clip(np.minimum(inside, endd) + 0.5, 0, 1).astype(np.float32)
    cc = np.array(colour, np.float32)
    ci = [tuple(x) for x in PEPC].index(tuple(colour))
    c2 = np.array(SECOND[ci], np.float32)
    ripe = np.clip(noise2((S, S), S * 0.12, seed + 21) * 0.4 + 0.2, 0, 1)[..., None] * 0.45
    skin = cc * (1 - ripe) + c2 * ripe
    flesh_up = seed % 3 == 0
    dome = np.sqrt(np.clip(1 - v * v, 0, 1))
    cut = np.clip(1 - endd / (S * 0.035), 0, 1)
    if not flesh_up:
        col = skin * (0.72 + 0.28 * dome)[..., None]
        wall = np.clip(1 - (v + 1) / 0.22, 0, 1)
        col = col * (1 - wall[..., None] * 0.5) + np.minimum(cc * 0.65 + 110, 250) * wall[..., None] * 0.5
        height = dome * S * 0.02
        sheen = 0.32
    else:
        flesh = np.minimum(cc * 0.9 + 26, 250) * (1 - ripe * 0.5) + np.minimum(c2 * 0.9 + 26, 250) * ripe * 0.5
        rimv = np.clip((np.abs(v) - 0.72) / 0.18, 0, 1)
        col = flesh * (1 - rimv[..., None]) + skin * 0.85 * rimv[..., None]
        height = (1 - dome * 0.6) * S * 0.018
        sheen = 0.15
    col = col * (1 - cut[..., None] * 0.45) + np.minimum(cc * 0.6 + 110, 250) * cut[..., None] * 0.45
    blist = np.clip((noise2((S, S), S * 0.04, seed + 9) - 1.5) * 1.4, 0, 1) * (1 - cut) * (0 if flesh_up else 1)
    col = col * (1 - blist[..., None] * 0.5) + np.array((70, 40, 22)) * blist[..., None] * 0.5
    crease = np.zeros((S, S), np.float32)
    for _ in range(int(rng.integers(2, 4))):
        a_k = rng.uniform(-span * 0.7, span * 0.7)
        d_ = (ang - a_k - 0.06 * v * rng.uniform(-1, 1)) * rr
        crease = np.maximum(crease, np.exp(-(d_ / (S * 0.007)) ** 2) * np.clip(1 - np.abs(v) * 1.6, 0, 1))
    col = col * (1 - crease[..., None] * 0.12)
    height = height - crease * S * 0.005
    col = col * (1 - np.clip(1 - np.minimum(inside, endd) / (S * 0.012), 0, 1)[..., None] * 0.22)
    return premul(shade(height, col, amb=0.7, dif=0.36, spec=sheen, shin=25), a)


def letter_P(px):
    """The extra P, cut from spicy salami."""
    m, pad, _ = text_mask("P", "black", px)
    h, w = m.shape
    rng = np.random.default_rng(9)
    col = np.zeros((h, w, 3), np.float32) + np.array((176, 40, 36), np.float32)
    col += noise2((h, w), 0.8, 2)[..., None] * 8
    fat = np.clip((noise2((h, w), 4.0, 4) - 1.0) * 2.0, 0, 1)
    col = col * (1 - fat[..., None] * 0.8) + np.array((242, 192, 170), np.float32) * fat[..., None] * 0.8
    for _ in range(40):
        cv2.circle(col, (int(rng.uniform(0, w)), int(rng.uniform(0, h))), 2, (66, 14, 12), -1, cv2.LINE_AA)
    inner = cv2.erode((m > 0.5).astype(np.uint8), np.ones((9, 9), np.uint8)).astype(np.float32)
    rimm = np.clip(m - cv2.GaussianBlur(inner, (0, 0), 1.5), 0, 1)
    col = col * (1 - rimm[..., None] * 0.6) + np.array((96, 22, 18), np.float32) * rimm[..., None] * 0.6
    dist = cv2.distanceTransform((m > 0.5).astype(np.uint8), cv2.DIST_L2, 5)
    return premul(shade(np.sqrt(np.clip(dist / 10, 0, 1)) * 6, col, amb=0.7, dif=0.4, spec=0.35, shin=40), m)


def plate(R0, RS):
    Rp = int(R0 * 1.09 * RS)
    n = 2 * Rp + 2 * int(80 * RS)
    c = n / 2
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32) - c
    rr = np.sqrt(xx * xx + yy * yy)
    disc = np.clip(Rp - rr + 0.5, 0, 1)
    col = np.zeros((n, n, 3), np.float32) + np.array(NAVY, np.float32)
    col *= (1 - 0.18 * np.clip((rr - Rp * 0.9) / (Rp * 0.1), 0, 1))[..., None]
    gl = np.clip(1 - np.abs(rr - (Rp - 14 * RS)) / (1.3 * RS), 0, 1)
    col = col * (1 - gl[..., None]) + np.array(GOLD, np.float32) * gl[..., None]
    amt = np.clip(1 - (rr - Rp - 6 * RS) / (60 * RS), 0, 1) * (rr > Rp + 6 * RS) * 0.55 * np.clip(yy / (Rp * 0.5) + 0.35, 0, 1)
    ht = halftone(n, n, int(14 * RS), amt)
    a = np.maximum(disc, ht)
    col = col * disc[..., None] + np.array(EMPH, np.float32) * (ht * (1 - disc))[..., None]
    out = np.dstack([col * a[..., None], a]).astype(np.float32)
    sh = cv2.GaussianBlur(disc, (0, 0), 18 * RS)
    sh = np.roll(np.roll(sh, int(16 * RS), 0), int(8 * RS), 1) * 0.35
    shadow = np.dstack([np.array((60, 40, 30), np.float32) * sh[..., None], sh]).astype(np.float32)
    return out, shadow


def comanda():
    """An original pizzeria order slip torn from a pad: torn top, numbered stub behind a perforation, red
    masthead, handwritten table number, ruled lines, a lifted corner. Returns RGBA premultiplied."""
    w, h = 920, 610
    rgb = paper(h, w, 31, (252, 248, 236), 5)
    rgb *= 1 - 0.05 * np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    stub = 112
    rgb[:, :stub] = rgb[:, :stub] * 0.965 + np.array((250, 236, 226), np.float32) * 0.035
    for y in range(10, h - 10, 14):
        cv2.line(rgb, (stub, y), (stub, y + 6), (190, 176, 170), 2, cv2.LINE_AA)
    m, pad, _ = text_mask("N. 0027", "bold", 30)
    m = np.ascontiguousarray(np.rot90(m))
    comp(rgb, m, EMPH, stub / 2 - m.shape[1] / 2, h / 2 - m.shape[0] / 2)
    for y in [262, 368, 522]:
        cv2.line(rgb, (stub + 28, y), (w - 40, y), (182, 198, 224), 2, cv2.LINE_AA)
    m, pad, _ = text_mask("Comanda", "serif_it", 64, 700)
    comp(rgb, m, EMPH, stub + 28 - pad, 76 - m.shape[0] / 2)
    m, pad, _ = text_mask("PIZZERIA", "bold", 22)
    comp(rgb, m, GREY, stub + 30 - pad, 126 - m.shape[0] / 2)
    m, pad, _ = text_mask("TAVOLO", "bold", 22)
    comp(rgb, m, GREY, w - 230 - pad, 84 - m.shape[0] / 2)
    cv2.line(rgb, (w - 120, 100), (w - 44, 100), (150, 140, 136), 2, cv2.LINE_AA)
    m, pad, _ = text_mask("4", "serif_it", 70, 600)
    comp(rgb, m, INK, w - 92 - m.shape[1] / 2, 70 - m.shape[0] / 2)
    cv2.line(rgb, (stub + 28, 146), (w - 40, 146), EMPH, 2, cv2.LINE_AA)
    a = np.ones((h, w), np.float32)
    r = np.random.default_rng(4)
    edge = np.cumsum(r.normal(0, 1.1, w))
    edge = 8 + (edge - np.linspace(edge[0], edge[-1], w)) * 0.6 + r.uniform(0, 2.5, w)
    edge = np.clip(cv2.GaussianBlur(edge.astype(np.float32)[None], (0, 0), 1.5)[0], 2, 18)
    a *= np.clip(np.arange(h, dtype=np.float32)[:, None] - edge[None, :] + 0.5, 0, 1)
    cv2.fillPoly(a, [np.array([[w, h - 70], [w, h], [w - 70, h]], np.int32)], 0, cv2.LINE_AA)
    fold = np.zeros((h, w), np.float32)
    cv2.fillPoly(fold, [np.array([[w - 1, h - 70], [w - 70, h - 1], [w - 62, h - 62]], np.int32)], 1, cv2.LINE_AA)
    rgb = rgb * (1 - fold[..., None]) + np.array((226, 218, 202), np.float32) * fold[..., None]
    a = np.maximum(a, fold)
    return np.dstack([rgb * a[..., None], a]).astype(np.float32)
