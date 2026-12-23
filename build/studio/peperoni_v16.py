"""PEPERONI V16 (Italian Before Italy). One letter changes your pizza order in Italy.
The red P (cut from salami) leaves PEPPERONI; the letters close into PEPERONI while it falls; where it lands the
first slice flips over into a pepper strip and the flip runs outward across the pizza. Italian meaning and
pronunciation. A comanda unrolls with "Una pizza con"; "salame piccante," drops onto it; each of its 14 letters
turns red in turn and flips one pepper back into salami, top to bottom. English translation, then the paper
dissolves under the words, which rise into the menu headline over the served pizza; the CTA; the opening returns.
python3 peperoni_v16.py OUT_DIR [--stills t1,t2,...]"""
import json
import math
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, "/home/claude/italian-before-italy-autopost/build")
from ibi_studio import *  # noqa: F401,F403
import ibi_studio as S
import peperoni_art as A

RS = 1.4
R0 = 470.0
AUD = os.environ.get("IBI_AUD", os.path.join(os.path.dirname(os.path.abspath(__file__)), "aud"))
T = dict(p1=0.08, crouch=(0.2, 0.36), jump=(0.36, 0.9), hit=0.9, speed=420.0, ev=0.62, close=(0.41, 0.9),
         defA=(0.34, 0.5), head=(1.75, 1.95), rise=(1.95, 2.2), defB=2.15, p2=2.7, settle=2.4,
         act3=(4.1, 4.6), unroll=(4.15, 4.55), l2=(4.75, 5.0), back=(5.0, 5.85), l3=(5.9, 6.1),
         pron=(5.0, 6.3), trans=(6.3, 8.45), it=(4.6, 6.8), act4=(7.2, 8.2), grow=(7.75, 8.45), cta=8.45, p4=8.45,
         serve=8.3, loop=(10.75, 11.2), end=11.2)


def slots():
    out = [(0.0, 0.0)]
    for i in range(6):
        a = math.radians(i * 60 + 18)
        out.append((172 * math.cos(a) + (i % 2) * 8, 172 * math.sin(a)))
    for i in range(7):
        a = math.radians(i * 360 / 7 + 2)
        out.append((302 * math.cos(a), 302 * math.sin(a) + (i % 3 - 1) * 6))
    return out


SLOTS = slots()
N = len(SLOTS)


class Film:
    def __init__(self):
        self.pz = A.pizza(int(R0 * RS))
        self.Sz = int(160 * RS)
        self.sal = [A.salami(self.Sz, i) for i in range(N)]
        self.pep = [A.pepper(self.Sz, A.PEPC[i % 3] if i else A.PEPC[2], i) for i in range(N)]
        self.rot = [((i * 47) % 120) - 60 for i in range(N)]
        self.dist = [math.hypot(x, y) for x, y in SLOTS]
        self.yrank = {i: r for r, i in enumerate(sorted(range(N), key=lambda i: (SLOTS[i][1], SLOTS[i][0])))}
        self.Pspr = A.letter_P(176)
        self.plate, self.pshadow = A.plate(R0, RS)
        self.slip = A.comanda()
        bg = S.paper(H, W, 5, IVORY, 5)
        self.bg = np.clip(bg * S.vignette(H, W, 0.1), 0, 255)
        self.shcache = {}
        self.thick = {}

    # ---------------------------------------------------------------- layout and states
    def pose(self, t):
        k3 = sstep(*T["act3"], t)
        k4 = sstep(*T["grow"], t)
        s = 1.0 * (1 - k3) + 0.78 * k3
        s = s * (1 - k4) + 1.0 * k4
        cy0 = 625 + R0 * s
        k = k3 * (1 - k4)
        cy = cy0 * (1 - k) + 1300 * k
        return 540.0, cy, s

    def ev_time(self, i):
        return T["hit"] - 0.1 + self.dist[i] / T["speed"]

    def letter_time(self, j):
        a, b = T["back"]
        return a + j / (N - 1) * (b - a)

    def back_time(self, i):
        return self.letter_time(self.yrank[i])

    def state(self, i, t):
        """(face, lift, flip, spin, squash). face 0 salami / 1 pepper; flip in [0,1] = |cos| of the flip angle."""
        face, lift, flipc, spin, sq = 0, 0.0, 1.0, 0.0, 1.0
        rot = self.rot[i] * 0.4
        first = (T["hit"] - 0.12, 1, 0.4, 0.8) if i == 0 else (self.ev_time(i), 1, T["ev"], 1.0)
        for t0, to_face, D, hgt in (first, (self.back_time(i), 0, 0.55, 0.85)):
            u = (t - t0) / D
            if -0.16 < u < 0:
                sq = min(sq, 1 - 0.06 * math.sin((u + 0.16) / 0.16 * math.pi))          # anticipation
            if u >= 0:
                uu = min(u, 1.0)
                ph = math.pi * sstep(0.08, 0.82, uu)
                face = to_face if ph > math.pi / 2 else 1 - to_face
                flipc = abs(math.cos(ph))
                lift = hgt * math.sin(math.pi * uu) ** 0.8 * (1 - 0.3 * min(1, self.dist[i] / 300))
                spin = rot * (sstep(0.0, 0.9, uu) if to_face == 1 else 1 - sstep(0.0, 0.9, uu))
                if u > 0.82:
                    tau = t - t0 - 0.82 * D
                    sq = 1 + 0.09 * math.exp(-9 * tau) * math.sin(tau * 34 + math.pi)
                if u >= 1:
                    face, flipc, lift = to_face, 1.0, 0.0
        if i == 0 and 0 <= t - T["hit"] < 0.22:
            sq = 1 - 0.14 * math.sin(math.pi * (t - T["hit"]) / 0.22)                  # struck by the P
        for tq, amp in ((T["settle"] + self.dist[i] / 330 * 0.55, 0.14), (T["serve"] + self.dist[i] / 330 * 0.9, 0.2)):
            w_ = (t - tq) / 0.55
            if 0 <= w_ < 1:
                lift = max(lift, amp * math.sin(math.pi * w_))
                spin += 7 * math.sin(math.pi * w_) * (1 if i % 2 else -1)
        return face, lift, flipc, spin, sq

    # ---------------------------------------------------------------- drawing
    def frame(self, t):
        img = self.bg.copy()
        cx, cy, s = self.pose(t)
        bump = 5 * math.exp(-9 * (t - T["hit"])) * math.sin((t - T["hit"]) * 36) if t > T["hit"] else 0.0
        blit(img, self.pshadow, cx, cy, 0, s / RS, s / RS)
        blit(img, self.plate, cx, cy, 0, s / RS, s / RS)
        blit(img, self.pz, cx, cy + bump, 0, s / RS, s / RS)
        st = [self.state(i, t) for i in range(N)]
        for i in sorted(range(N), key=lambda i: st[i][1]):
            self.topping(img, i, st[i], cx, cy, s)
        self.steam(img, t, cx, cy, s)
        self.word(img, t, cx, cy, s)
        self.order(img, t)
        self.final(img, t)
        la = sstep(T["loop"][0] + 0.18, T["loop"][1], t)
        if la > 0:
            self.word(img, 0.0, cx, cy, s, amul=la, yoff=30 * (1 - la))
        return img

    def topping(self, img, i, st, cx, cy, s):
        face, lift, flipc, spin, sq = st
        spr = self.pep[i] if face else self.sal[i]
        x, y = cx + SLOTS[i][0] * s, cy + SLOTS[i][1] * s
        L = lift * 64 * s
        up = 1 + 0.22 * lift
        k = s / RS * up
        fy = max(0.05, flipc)
        key = (i, face)
        if key not in self.shcache:
            sh = np.zeros_like(spr)
            sh[..., 3] = cv2.GaussianBlur(spr[..., 3], (0, 0), 4) * 0.5
            sh[..., :3] = np.array((70, 18, 8), np.float32) * sh[..., 3:]
            th = np.zeros_like(spr)
            th[..., 3] = spr[..., 3]
            base = np.array((96, 26, 20), np.float32) if not face else np.array(A.PEPC[i % 3 if i else 2]) * 0.55
            th[..., :3] = base * spr[..., 3:]
            self.shcache[key] = sh
            self.thick[key] = th
        blit(img, self.shcache[key], x + 4 + L * 0.3, y + 6 + L * 0.6, spin, k * (2 - sq), k * sq * max(0.3, fy),
             alpha=1 - 0.5 * lift)
        if fy < 0.97:                                       # the edge of the slice shows while it turns over
            for q in (1, 2, 3):
                blit(img, self.thick[key], x, y - L + q * 3.2 * (1 - fy) * s, spin, k * (2 - sq), k * sq * fy)
        blit(img, spr, x, y - L, spin, k * (2 - sq), k * sq * fy)

    def steam(self, img, t, cx, cy, s):
        a = (1 - sstep(3.8, 4.2, t)) + sstep(8.2, 9.0, t)
        a = min(1.0, a)
        if a <= 0:
            return
        lay = np.zeros((420, W), np.float32)
        for j in range(4):
            pts = [(390 + j * 100 + 22 * math.sin(u * 6 + t * 2.4 + j) * u, 400 - u * 360 - (t * 50 + j * 30) % 40)
                   for u in np.linspace(0, 1, 30)]
            cv2.polylines(lay, [np.array(pts, np.int32)], False, 1, 12, cv2.LINE_AA)
        comp(img, cv2.GaussianBlur(lay, (0, 0), 9), (255, 252, 244), 0, cy - R0 * s - 120 - 300 + 260, 0.18 * a)

    def word(self, img, t, cx, cy, s, amul=1.0, yoff=0.0):
        out = sstep(T["act3"][0] - 0.15, T["act3"][0] + 0.05, t)
        if out >= 1:
            return
        a = (1 - out) * amul
        dy = -60 * out + yoff
        ha = 1 - sstep(*T["head"], t)
        if ha > 0:
            text(img, "One letter changes", "bold", 56, NAVY, 540, 176 + dy, a=ha * a)
            text(img, "your pizza order in Italy.", "bold", 56, EMPH, 540, 240 + dy, a=ha * a)
        wy = 392 - 92 * sstep(*T["rise"], t) + dy
        word = "PEPPERONI"
        px = 176
        f = font("black", px)
        adv = [f.getlength(ch) for ch in word]
        tr = -4
        close = sstep(*T["close"], t)
        gap = adv[3] + tr
        total = sum(adv) + tr * (len(word) - 1) - gap * close
        x = W / 2 - total / 2
        home = None
        for i, ch in enumerate(word):
            c_ = x + adv[i] / 2
            if i == 3:
                home = (c_, wy)
            else:
                text(img, ch, "black", px, NAVY, c_, wy, a=a, shadow=(4, 7, 4, 0.18))
            x += adv[i] + tr - (gap * close if i == 3 else 0)
        Px, Py = home
        if t < T["hit"]:
            cr = math.sin(math.pi * min(1, max(0, (t - T["crouch"][0]) / (T["crouch"][1] - T["crouch"][0])))) \
                if t < T["crouch"][1] else 0.0
            jp = min(1.0, max(0.0, (t - T["jump"][0]) / (T["jump"][1] - T["jump"][0])))
            sx, sy, rot = 1 + 0.18 * cr, 1 - 0.22 * cr, 0.0
            xx, yy = Px, Py + 24 * cr
            if jp > 0:
                tx, ty = cx, cy - 18
                e = jp * jp * (3 - 2 * jp)
                xx = lerp(Px, tx, e)
                yy = lerp(Py, ty, jp ** 1.7) - 110 * 4 * jp * (1 - jp)
                rot = -330 * e
                stv = 1 + 0.55 * math.sin(jp * math.pi) * (1 - 0.3 * jp)
                sx = sy = stv
                sh = np.zeros((H, W), np.float32)
                cv2.ellipse(sh, (int(tx), int(ty + 30)), (int(30 + 80 * jp), int(22 + 55 * jp)), 0, 0, 360, 1, -1,
                            cv2.LINE_AA)
                comp(img, cv2.GaussianBlur(sh, (0, 0), 18 - 10 * jp), (60, 20, 10), 0, 0, 0.32 * jp * a)
            blit(img, self.Pspr, xx, yy, rot, sx, sy, alpha=a)
        elif t < T["hit"] + 0.2:
            k = (t - T["hit"]) / 0.2
            blit(img, self.Pspr, cx, cy - 18 + 16 * k, 0, 1 + 0.8 * k, max(0.04, 1 - k), alpha=(1 - k) * a)
        dA = 1 - sstep(*T["defA"], t)
        if dA > 0:
            text(img, "IN AMERICAN ENGLISH", "bold", 28, GREY, 540, 500 + 14 * (1 - dA), a=dA * a)
            text(img, "a spicy cured sausage", "serif_it", 54, NAVY, 540, 552 + 14 * (1 - dA), a=dA * a)
        dB = sstep(T["defB"], T["defB"] + 0.3, t)
        if dB > 0 and amul == 1.0:
            yb = 412 + dy + 16 * (1 - dB)
            text(img, "IN ITALIAN", "bold", 30, GREEN, 540, yb, a=dB * a)
            text(img, "bell peppers", "serif_it", 70, NAVY, 540, yb + 62, a=dB * a)
            syl = ["peh", "·", "peh", "·", "ROH", "·", "nee"]
            ws = [font("black" if q == "ROH" else "semi", 56).getlength(q) + 6 for q in syl]
            x = 540 - sum(ws) / 2
            ap = sstep(T["defB"] + 0.2, T["defB"] + 0.45, t) * a
            for j, (q, wq) in enumerate(zip(syl, ws)):
                lit = sstep(T["p2"] + 0.75 + 0.2 * (j // 2), T["p2"] + 0.95 + 0.2 * (j // 2), t)
                pp = 1 + 0.18 * math.sin(lit * math.pi)
                colq = EMPH if q == "ROH" else (GREY if q == "·" else NAVY)
                text(img, q, "black" if q == "ROH" else "semi", 56, colq, x + wq / 2, yb + 150, a=ap, sx=pp, sy=pp)
                x += wq

    # ---------------------------------------------------------------- the order
    LINES = [("Una pizza con", INK), ("salame piccante,", INK), ("per favore.", INK)]
    SLIP = (540, 462)

    def line_y(self, li):
        return self.SLIP[1] - self.slip.shape[0] / 2 + [242, 348, 502][li]

    def order(self, img, t):
        if t < T["unroll"][0] or t > T["act4"][0] + 0.45:
            return
        h, w = self.slip.shape[:2]
        cx, cy = self.SLIP
        k = sstep(*T["unroll"], t)
        rows = int(h * k)
        spr = self.slip.copy()
        spr[rows:] = 0
        pa = 1 - sstep(T["act4"][0], T["act4"][0] + 0.3, t)
        top = cy - h / 2
        # shadow, the sheet, and while unrolling the paper roll at its lower edge
        sh = np.zeros_like(spr)
        sh[..., 3] = cv2.GaussianBlur(spr[..., 3], (0, 0), 14) * 0.36
        blit(img, sh, cx + 10, cy + 22, alpha=pa)
        blit(img, spr, cx, cy, alpha=pa)
        if 0 < k < 1:
            ry = top + rows
            rad = 22 * (1 - k) + 6
            roll = np.zeros((H, W), np.float32)
            cv2.rectangle(roll, (int(cx - w / 2 + 2), int(ry - rad)), (int(cx + w / 2 - 2), int(ry + rad)), 1, -1)
            yy = np.arange(H, dtype=np.float32)[:, None]
            tone = np.clip(1 - np.abs(yy - ry) / max(rad, 1), 0, 1)
            col = np.array((236, 228, 210), np.float32)
            comp(img, cv2.GaussianBlur(np.roll(roll, 10, 0), (0, 0), 8), (40, 30, 20), 0, 0, 0.3)
            lay = roll * (0.55 + 0.45 * tone)
            img[:] = img * (1 - roll[..., None]) + (col * lay[..., None] + np.array((150, 140, 120)) * (roll - lay)[..., None])
        lx = 595
        if t < T["act4"][0] + 0.3:
            # "Una pizza con" is printed on the sheet and appears as the sheet unrolls
            ly = self.line_y(0)
            if top + rows > ly - 40:
                tmp = img.copy()
                text(tmp, "Una pizza con", "serif_it", 88, INK, lx, ly)
                r = int(min(H, top + rows - (22 if k < 1 else 0)))
                img[:r] = tmp[:r]
            e = sstep(*T["l2"], t)
            if e > 0:
                ly = self.line_y(1)
                if e < 1:
                    sc = 1.22 - 0.22 * e * e
                    text(img, "salame piccante,", "serif_it", 88, INK, lx, ly + 70 * (1 - e) ** 2, sx=sc, sy=sc,
                         a=min(1.0, e * 2.5))
                else:
                    self.letters(img, lx, ly, t)
            e = sstep(*T["l3"], t)
            if e > 0:
                text(img, "per favore.", "serif_it", 88, INK, lx, self.line_y(2) + 22 * (1 - e), a=e)
        # under the sheet: first the pronunciation, then the English meaning (one at a time)
        yb = cy + h / 2 + 52
        pk = sstep(T["pron"][0], T["pron"][0] + 0.25, t) * (1 - sstep(T["pron"][1] - 0.15, T["pron"][1], t))
        if pk > 0:
            parts = [("sah-", "semi"), ("LAH", "black"), ("-meh  peek-", "semi"), ("KAHN", "black"), ("-teh", "semi")]
            ws = [font(fk, 46).getlength(q) for q, fk in parts]
            x = 540 - sum(ws) / 2
            for (q, fk), wq in zip(parts, ws):
                text(img, q, fk, 46, EMPH if fk == "black" else (90, 88, 118), x + wq / 2, yb, a=pk)
                x += wq
        # the English meaning: drawn by final() so it stays one object from the slip to the headline

    def letters(self, img, lx, ly, t):
        """One text object; its letters turn red in turn (same glyphs, same place)."""
        txt = "salame piccante,"
        m, pad, _ = text_mask(txt, "serif_it", 88)
        mh, mw = m.shape
        f = font("serif_it", 88)
        cm = np.zeros(mw, np.float32)
        j = 0
        for k, ch in enumerate(txt):
            a0 = pad + f.getlength(txt[:k])
            a1 = pad + f.getlength(txt[:k + 1])
            if ch == " ":
                continue
            if ch == ",":
                v = sstep(self.letter_time(N - 1), self.letter_time(N - 1) + 0.15, t)
            else:
                v = sstep(self.letter_time(j) - 0.04, self.letter_time(j) + 0.1, t)
                j += 1
            cm[(int(a0) if k else 0):(int(a1) if k < len(txt) - 1 else mw)] = v
        cm = cv2.GaussianBlur(cm[None, :], (0, 0), 1.5)[0][None, :]
        x, y = lx - mw / 2, ly - mh / 2
        comp(img, m * (1 - cm), INK, x, y)
        comp(img, m * cm, EMPH, x, y)

    # ---------------------------------------------------------------- the ending
    FINAL = [(186, 64), (288, 112), (384, 64)]

    def translation(self, img, t):
        tk = sstep(T["trans"][0], T["trans"][0] + 0.25, t) * (1 - sstep(T["trans"][1] - 0.2, T["trans"][1], t))
        if tk <= 0:
            return
        e = sstep(7.7, 8.15, t)                                         # follows the last line of the phrase up
        y0 = self.SLIP[1] + self.slip.shape[0] / 2 + 56
        y = lerp(y0, 474, e) + 10 * (1 - min(1.0, (t - T["trans"][0]) / 0.25))
        text(img, "A pizza with spicy salami, please.", "serif_it", 58, NAVY, 540, y, a=tk, wght=520)

    def final(self, img, t):
        self.translation(img, t)
        fly = sstep(*T["act4"], t)
        if fly <= 0 or t < T["act4"][0] + 0.3:
            return
        fo = 1 - sstep(T["loop"][0], T["loop"][0] + 0.25, t)
        for li, (txt, col) in enumerate(self.LINES):
            col = EMPH if li == 1 else col
            fy, fpx = self.FINAL[li]
            e = sstep(0.3 + 0.08 * li, 0.85 + 0.08 * li, fly)
            y = lerp(self.line_y(li), fy, e) - 30 * math.sin(e * math.pi) - 30 * (1 - fo)
            sc = lerp(1.0, fpx / 88, e)
            text(img, txt, "serif_it", 88, col, lerp(595, 540, e), y, sx=sc, sy=sc, a=fo,
                 shadow=(3, 5, 3, 0.1 * e))
        ck = sstep(T["cta"], T["cta"] + 0.35, t) * fo
        if ck > 0:
            yb = 466 + 14 * (1 - sstep(T["cta"], T["cta"] + 0.35, t)) - 30 * (1 - fo)
            text(img, "Send this to your future", "semi", 50, NAVY, 540, yb + 6, a=ck)
            text(img, "Italy travel buddy.", "bold", 50, NAVY, 540, yb + 68, a=ck)
            f = font("bold", 50)
            ul = sstep(T["cta"] + 0.3, T["cta"] + 0.8, t)
            if ul > 0:
                bar = np.ones((5, max(2, int(f.getlength("travel buddy") * ul))), np.float32)
                comp(img, bar, EMPH, 540 - f.getlength("Italy travel buddy.") / 2 + f.getlength("Italy "), yb + 100, ck)


# -------------------------------------------------------------------------------------------- sound
PENTA = [261.63, 293.66, 329.63, 392.0, 440.0, 523.25, 587.33, 659.25, 783.99, 880.0, 1046.5, 1174.66, 1318.5, 1568.0]


def mar(f, d=0.6, b=0.25):
    tt = np.arange(int(d * SR)) / SR
    x = np.sin(2 * np.pi * f * tt) + b * np.sin(2 * np.pi * 4 * f * tt) * np.exp(-tt * 30) + 0.12 * np.sin(
        2 * np.pi * 2 * f * tt) * np.exp(-tt * 12)
    return (x * np.minimum(1, tt / 0.003) * np.exp(-tt * 7)).astype(np.float32)


def tock(seed, f):
    n = int(0.06 * SR)
    return S.noise_burst(n, seed, 800, 3500) * S.env(n, 0.001, 0.02, 30) * 0.6 + mar(f, 0.06, 0)[:n] * 0.4


def thud(seed):
    n = int(0.22 * SR)
    tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * (110 - 60 * tt) * tt) * np.exp(-tt * 18) * 0.8 +
            S.noise_burst(n, seed, 80, 900) * S.env(n, 0.002, 0.03, 25) * 0.4).astype(np.float32)


def paper_rustle(d, seed):
    n = int(d * SR)
    tt = np.arange(n) / SR
    crackle = (np.random.default_rng(seed).random(n) > 0.985).astype(np.float32)
    crackle = np.convolve(crackle, np.exp(-np.arange(200) / 30), mode="same")
    return (S.noise_burst(n, seed, 1500, 7000) * (0.25 + 0.2 * np.sin(tt * 40) ** 2) + crackle * 0.35) * \
        np.sin(np.linspace(0, np.pi, n)) ** 0.5


def sound(film):
    sys.path.insert(0, "/home/claude/italian-before-italy-autopost/build")
    import music
    ev = [(tock(41, 760) * 0.8, T["crouch"][0], 0.5), (mar(523.25, 0.4, 0.6) * 0.7, T["jump"][0], 0.5)]
    n = int(0.3 * SR)
    plop = (np.sin(2 * np.pi * (300 - 500 * np.arange(n) / SR) * np.arange(n) / SR) * np.exp(-np.arange(n) / SR * 9) * 0.8
            + S.noise_burst(n, 77, 150, 1600) * S.env(n, 0.003, 0.05, 14) * 0.4).astype(np.float32)
    ev.append((plop, T["hit"], 0.8))
    for r, i in enumerate(sorted(range(N), key=film.ev_time)):
        ev.append((mar(PENTA[r], 0.7), film.ev_time(i) + 0.2, 0.42))
        ev.append((thud(r) * 0.3, film.ev_time(i) + 0.82 * T["ev"], 0.3))
    ev.append((sum(mar(f, 1.6, 0.15) for f in (523.25, 659.25, 783.99, 987.77)) * 0.3, T["defB"], 0.45))
    ev.append((paper_rustle(0.45, 5), T["unroll"][0], 0.45))
    ev.append((thud(90) * 0.5, T["l2"][1] - 0.02, 0.35))
    for r, i in enumerate(sorted(range(N), key=film.back_time)):
        ev.append((mar(PENTA[N - 1 - r], 0.6) * 0.8, film.back_time(i) + 0.15, 0.34))
    ev.append((paper_rustle(0.35, 6) * 0.7, T["act4"][0], 0.35))
    ev.append((sum(mar(f, 2.2, 0.12) for f in (392.0, 523.25, 659.25, 783.99)) * 0.3, T["act4"][0] + 0.6, 0.45))
    for i in range(N):
        ev.append((mar(PENTA[4 + (i % 8)], 0.45, 0.1) * 0.3, T["serve"] + film.dist[i] / 330 * 0.9 + 0.05, 0.22))
    voices = [(S.load_wav(os.path.join(AUD, "p1.wav")), T["p1"]), (S.load_wav(os.path.join(AUD, "p2.wav")), T["p2"]),
              (S.load_wav(os.path.join(AUD, "a4.wav")), T["p4"])]
    mus = music.score(T["end"] + 1, mood="caffe", seed=27).astype(np.float32)
    mus = mus / (np.abs(mus).max() + 1e-6)
    return voices, ev, mus, [(T["it"][0], T["it"][1], 0.5)]


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    film = Film()
    if "--stills" in sys.argv:
        for t in [float(x) for x in sys.argv[sys.argv.index("--stills") + 1].split(",")]:
            cv2.imwrite(os.path.join(out, "s-%05.2f.jpg" % t), cv2.cvtColor(np.clip(film.frame(t), 0, 255).astype(np.uint8),
                                                                           cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
        return
    voices, ev, mus, duck = sound(film)
    wav = S.mix(T["end"], voices, ev, mus, duck, os.path.join(out, "mix.wav"))
    mp4 = os.path.join(out, "IBI-peperoni-v16.mp4")
    S.encode(film.frame, T["end"], mp4, wav)
    I, tp = S.loudness(mp4)
    print(json.dumps({"lufs": I, "true_peak": tp, "probe": S.probe(mp4)}))


if __name__ == "__main__":
    main()
