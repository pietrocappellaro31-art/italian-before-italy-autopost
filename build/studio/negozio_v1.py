"""APERTO O CHIUSO? (Italian Before Italy, 24 Dec 2026). Christmas Eve: is the shop open tomorrow?
An Italian shopfront with a striped awning and twinkling lights; the door opens a crack and the shop bell rings.
Pietro asks "E domani siete aperti?" and answers himself "No, domani è festa: siamo chiusi."; the APERTO sign
flips to CHIUSO on "chiusi". The key phrase, its pronunciation and meaning, the travel-buddy ending, and the loop.
python3 negozio_v1.py OUT_DIR [--stills t1,t2,...]"""
import json
import math
import os
import sys

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, "/home/claude/xmas")
sys.path.insert(0, "/home/claude/italian-before-italy-autopost/build")
from ibi_studio import *  # noqa: F401,F403
import ibi_studio as S
import shop_art as A
from natale_v3 import bell, rustle, thud

AUD = os.path.join(HERE, "aud")
T = dict(n1=0.15, door=(0.3, 1.25), shrink=(3.2, 3.85), bA=3.4, cA=3.5, bB=5.35, cB=5.45, chiusi=7.45,
         flip=7.75, key=9.0, n2=9.1, cta=11.45, n3=11.5, reset=(13.3, 13.8), flipback=13.35, end=14.0)
WC = (380, 430)                                         # wall centre in wall coordinates


class Film:
    def __init__(self):
        self.wall, (self.dx0, self.dy0, self.dw, self.dh) = A.shopfront()
        self.door, self.glass = A.door()
        self.awn = A.awning()
        self.sA = A.sign("APERTO", A.GREENS)
        self.sC = A.sign("CHIUSO", EMPH)
        self.bulb = A.bulb()
        bg = S.paper(H, W, 17, IVORY, 5)
        self.bg = np.clip(bg * S.vignette(H, W, 0.1), 0, 255)
        sh = np.zeros((90, 900), np.float32)
        yy, xx = np.mgrid[0:90, 0:900].astype(np.float32)
        amt = np.clip(1 - ((xx - 450) / 450) ** 2 - ((yy - 45) / 45) ** 2, 0, 1) ** 0.8 * 0.6
        self.shadow = premul(np.zeros((90, 900, 3), np.float32) + np.array(EMPH, np.float32), halftone(90, 900, 16, amt) * 0.8)

    # ------------------------------------------------------------------ layout
    def pose(self, t):
        k = sstep(*T["shrink"], t) * (1 - sstep(*T["reset"], t))
        return 540.0, lerp(1060, 1224, k), lerp(0.95, 0.66, k)

    def to_screen(self, ex, ey, g):
        gx, gy, s = g
        return gx + (ex - WC[0]) * s, gy + (ey - WC[1]) * s

    def swing(self, t):
        a = 0.0
        for t0, amp in [(T["door"][0] + 0.2, 9), (T["flip"], 12), (T["flipback"], 8)]:
            if t > t0:
                u = t - t0
                a += amp * math.exp(-u * 2.6) * math.sin(u * 8.5)
        return a + 1.2 * math.sin(t * 1.3)

    def door_angle(self, t):
        a, b = T["door"]
        if a < t < b:
            u = (t - a) / (b - a)
            return 38 * math.sin(u * math.pi) ** 1.5
        return 0.0

    # ------------------------------------------------------------------ drawing
    def frame(self, t):
        img = self.bg.copy()
        self.headline(img, t)
        g = self.pose(t)
        gx, gy, s = g
        blit(img, self.shadow, gx, gy + (860 - WC[1]) * s + 10 * s, sx=s, sy=s)
        blit(img, self.wall, *self.to_screen(380, 430, g), sx=s, sy=s)
        ang = self.door_angle(t)
        sxd = math.cos(math.radians(ang))
        hx, hy = self.to_screen(self.dx0, self.dy0 + self.dh / 2, g)
        blit(img, self.door, hx + self.dw * s * sxd / 2, hy, sx=s * sxd, sy=s)
        # the sign hangs from a hook at the top of the glass and moves with the door
        hookx, hooky = self.to_screen(self.dx0 + self.dw / 2 * sxd, self.dy0 + self.glass[1] + 8, g)
        self.draw_sign(img, t, hookx, hooky, s, sxd)
        blit(img, self.awn, *self.to_screen(380, -60 + 85, g), sx=s, sy=s)
        for i in range(11):
            ex = 40 + i * 68
            ey = 112 + 14 * math.sin(i / 10 * math.pi)
            tw = 0.55 + 0.45 * math.sin(t * 3.4 + i * 1.9) ** 2
            blit(img, self.bulb, *self.to_screen(ex, ey, g), sx=s * 1.2, sy=s * 1.2, alpha=tw)
        self.bubbles(img, t)
        self.words(img, t)
        return img

    def draw_sign(self, img, t, hx, hy, s, sxd):
        rot = self.swing(t)
        u = sstep(T["flip"], T["flip"] + 0.38, t) * (1 - sstep(T["flipback"], T["flipback"] + 0.38, t))
        face = self.sC if u >= 0.5 else self.sA
        fsx = abs(math.cos(u * math.pi)) * 0.96 + 0.04
        r = math.radians(rot)
        L = 150 * s
        cx, cy = hx - math.sin(r) * L, hy + math.cos(r) * L
        m = np.zeros((H, W), np.uint8)
        for side in (-1, 1):
            ox = side * 105 * s * fsx
            ex = cx + ox * math.cos(r) - (-50 * s) * math.sin(r)
            ey = cy + ox * math.sin(r) + (-50 * s) * math.cos(r)
            cv2.line(m, (int(hx * 4), int(hy * 4)), (int(ex * 4), int(ey * 4)), 255, max(4, int(9 * s)), cv2.LINE_AA, 2)
        mf = m.astype(np.float32)[..., None] / 255 * 0.85
        img[:] = img * (1 - mf) + np.array((70, 60, 52), np.float32) * mf
        blit(img, face, cx, cy, rot=rot, sx=s * fsx * sxd, sy=s)

    def headline(self, img, t):
        k = sstep(*T["shrink"], t) * (1 - sstep(*T["reset"], t))
        y, sc = lerp(395, 305, k), lerp(1.0, 0.66, k)
        text(img, "Christmas Eve:", "semi", 50, NAVY, 540, y - 92 * sc, sx=sc, sy=sc, a=1 - k)
        text(img, "Open tomorrow?", "serif_it", 120, EMPH, 540, y + 6 * sc, sx=sc, sy=sc, wght=640,
             shadow=(3, 5, 3, 0.08))

    def bubble(self, img, x0, y0, w, h, label, it, en, a, tail_left, hl=None, hlk=0.0):
        if a <= 0:
            return
        y0 += 16 * (1 - a)
        m = np.zeros((H, W), np.float32)
        sub = np.zeros((h + 60, w), np.float32)
        sub[:h] = _rr(h, w, 34)
        tx = 70 if tail_left else w - 110
        tri = np.array([[tx, h - 4], [tx + 40, h - 4], [tx + (0 if tail_left else 40), h + 40]], np.float32)
        cv2.fillPoly(sub, [np.round(tri * 4).astype(np.int32)], 1, cv2.LINE_AA, 2)
        ys, xs = int(y0), int(x0)
        m[ys:ys + h + 60, xs:xs + w] = sub[:H - ys, :W - xs]
        edge = np.clip(m - cv2.erode(m, np.ones((7, 7), np.uint8)), 0, 1)
        sh = cv2.GaussianBlur(m, (0, 0), 10)
        sh = cv2.warpAffine(sh, np.float32([[1, 0, 6], [0, 1, 10]]), (W, H)) * 0.18
        img[:] = img * (1 - sh[..., None] * a)
        img[:] = img * (1 - m[..., None] * a) + np.array((255, 252, 246), np.float32) * (m[..., None] * a)
        img[:] = img * (1 - edge[..., None] * a) + np.array(NAVY, np.float32) * (edge[..., None] * a)
        lw = font("bold", 30).getlength(label) + 36
        chip = _rr(50, int(lw), 25)
        cxl = x0 + 40 if tail_left else x0 + w - 40 - lw
        comp(img, chip, NAVY, cxl, y0 - 25, a)
        text(img, label, "bold", 30, (255, 255, 255), cxl + lw / 2, y0, a=a)
        cx = x0 + w / 2
        if hl and hl in it and hlk > 0:
            pre, post = it.split(hl)[0], hl
            f = font("serif_it", 60, 560)
            full = f.getlength(it)
            x = cx - full / 2
            text(img, pre, "serif_it", 60, NAVY, x + f.getlength(pre) / 2, y0 + h * 0.4, a=a, wght=560)
            colr = tuple(np.array(NAVY, np.float32) * (1 - hlk) + np.array(EMPH, np.float32) * hlk)
            text(img, post, "serif_it", 60, colr, x + f.getlength(pre) + f.getlength(post) / 2, y0 + h * 0.4, a=a,
                 wght=560)
        else:
            text(img, it, "serif_it", 60, NAVY, cx, y0 + h * 0.4, a=a, wght=560)
        text(img, en, "semi", 36, (96, 96, 120), cx, y0 + h * 0.76, a=a)

    def bubbles(self, img, t):
        fo = 1 - sstep(T["reset"][0] - 0.2, T["reset"][0] + 0.1, t)
        aA = sstep(T["bA"], T["bA"] + 0.3, t) * fo
        aB = sstep(T["bB"], T["bB"] + 0.3, t) * fo
        self.bubble(img, 80, 372, 720, 150, "You", "E domani siete aperti?", "And are you open tomorrow?", aA, True)
        self.bubble(img, 66, 572, 948, 150, "Shop", "No, domani è festa: siamo chiusi.",
                    "No, tomorrow is a holiday: we're closed.", aB, False, "siamo chiusi.",
                    sstep(T["chiusi"], T["chiusi"] + 0.3, t))

    def words(self, img, t):
        fo = 1 - sstep(T["reset"][0] - 0.2, T["reset"][0] + 0.1, t)
        kk = sstep(T["key"], T["key"] + 0.35, t) * (1 - sstep(T["cta"] - 0.25, T["cta"], t))
        if kk > 0:
            y = 790 + 14 * (1 - kk)
            text(img, "siamo chiusi = we're closed", "serif_it", 68, EMPH, 540, y, a=kk, wght=580)
        pk = sstep(T["key"] + 0.4, T["key"] + 0.7, t) * (1 - sstep(T["cta"] - 0.25, T["cta"], t))
        if pk > 0:
            parts = [("SYAH", "black"), ("-moh  ", "semi"), ("KYOO", "black"), ("-zee", "semi")]
            ws = [font(fk, 52).getlength(q) for q, fk in parts]
            x = 540 - sum(ws) / 2
            for (q, fk), wq in zip(parts, ws):
                text(img, q, fk, 52, EMPH if fk == "black" else (90, 88, 118), x + wq / 2, 862, a=pk)
                x += wq
        ck = sstep(T["cta"], T["cta"] + 0.35, t) * fo
        if ck > 0:
            yb = 800 + 14 * (1 - ck)
            text(img, "Send this to your future", "semi", 48, NAVY, 540, yb, a=ck)
            text(img, "Italy travel buddy.", "bold", 48, NAVY, 540, yb + 58, a=ck)
            f = font("bold", 48)
            ul = sstep(T["cta"] + 0.3, T["cta"] + 0.8, t)
            if ul > 0:
                bar = np.ones((5, max(2, int(f.getlength("travel buddy") * ul))), np.float32)
                comp(img, bar, EMPH, 540 - f.getlength("Italy travel buddy.") / 2 + f.getlength("Italy "), yb + 88, ck)


_rrc = {}


def _rr(h, w, r):
    if (h, w, r) not in _rrc:
        sys.path.insert(0, "/home/claude/xmas")
        from xmas_art import _rrect
        _rrc[(h, w, r)] = _rrect(h, w, r)
    return _rrc[(h, w, r)]


# -------------------------------------------------------------------------------------------- sound
def sound():
    import music
    ev = [(bell(1568.0, 1.4) * 0.5 + bell(2093.0, 1.4) * 0.3, T["door"][0] + 0.12, 0.3),
          (thud(4, 80) * 0.4, T["door"][1] - 0.05, 0.3),
          (rustle(0.25, 8) * 0.8, T["flip"] - 0.05, 0.4), (thud(6, 120) * 0.3, T["flip"] + 0.35, 0.3),
          (bell(1046.5, 1.0) * 0.6, T["bA"], 0.2), (bell(1318.5, 1.0) * 0.6, T["bB"], 0.2),
          (sum(bell(f, 2.0, 0.1) for f in (523.25, 659.25, 783.99)) * 0.3, T["key"], 0.35),
          (sum(bell(f, 2.2, 0.1) for f in (392.0, 523.25, 659.25)) * 0.3, T["cta"], 0.35),
          (rustle(0.25, 9) * 0.6, T["flipback"] - 0.05, 0.3)]
    voices = [(S.load_wav(os.path.join(AUD, "n1.wav")), T["n1"]),
              (S.load_wav(os.path.join(AUD, "IBI-W05-041.wav")), T["cA"]),
              (S.load_wav(os.path.join(AUD, "IBI-W05-042.wav")), T["cB"]),
              (S.load_wav(os.path.join(AUD, "n2.wav")), T["n2"]),
              (S.load_wav(os.path.join(AUD, "n3.wav")), T["n3"])]
    mus = music.score(T["end"] + 1, mood="caffe", seed=31).astype(np.float32)
    mus = mus / (np.abs(mus).max() + 1e-6)
    return voices, ev, mus, [(T["cA"] - 0.1, T["cB"] + 3.5, 0.5)]


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    film = Film()
    if "--stills" in sys.argv:
        for t in [float(x) for x in sys.argv[sys.argv.index("--stills") + 1].split(",")]:
            cv2.imwrite(os.path.join(out, "s-%05.2f.jpg" % t),
                        cv2.cvtColor(np.clip(film.frame(t), 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR),
                        [cv2.IMWRITE_JPEG_QUALITY, 90])
        return
    voices, ev, mus, duck = sound()
    wav = S.mix(T["end"], voices, ev, mus, duck, os.path.join(out, "mix.wav"))
    mp4 = os.path.join(out, "negozio_v1.mp4")
    S.encode(film.frame, T["end"], mp4, wav)
    I, tp = S.loudness(mp4)
    print(json.dumps({"lufs": I, "true_peak": tp}))


if __name__ == "__main__":
    main()
