"""QUANTO CI VUOLE? (Italian Before Italy, 27 Dec 2026). Taking a taxi to the airport: how long does it take?
A big navy timer crowned with a taxi roof light. The TAXI light clicks on as Pietro asks "Quanto ci vuole?"; the
driver answers "Circa mezz'ora, se non c'è traffico." and on "mezz'ora" the red needle sweeps from 0 to 30 while the
half-hour wedge fills. Then the key question, its pronunciation and meaning, the travel-buddy ending, and the loop
(the needle sweeps back to 0 and the light goes off).
python3 quanto_v1.py OUT_DIR [--stills t1,t2,...]   (audio work files in $IBI_AUD, outside the repo)"""
import json
import math
import os
import sys

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, ".."))
from ibi_studio import *  # noqa: F401,F403
import ibi_studio as S
import timer_art as A
import xmas_art as X
from natale_v3 import bell, thud
from negozio_v1 import _rr
from piace_v1 import click

AUD = os.environ.get("IBI_AUD", "/home/claude/work/aud")
T = dict(press=0.12, c1=0.30, c1on=0.5, n1=1.55, shrink=(1.5, 2.1), bB=4.5, c2=4.6, hl=5.0, sweep=(5.05, 5.95),
         key=7.55, n2=7.6, pron=9.45, c1b=9.6, cta=10.95, n3=11.0, reset=(13.55, 14.05), end=14.3)
LAY = [(540, 1060, 1.08), (540, 1160, 0.78)]            # dial centre on screen and scale: opening / after the shrink
GREY = (96, 96, 120)
SOFF = (A.BW / 2 - A.CX, A.BH / 2 - A.CY)              # body sprite centre relative to the dial centre


class Film:
    def __init__(self):
        self.body = A.body()
        self.dial = A.dial()
        self.nums = A.dial(numbers=True)
        self.needle = A.needle()
        self.cap = A.cap()
        self.sign = [A.taxi_sign(0.0), A.taxi_sign(1.0)]
        self.glow = A.glow()
        self.sh = X.halftone_shadow(700, 110)
        self.wedges = {}
        bg = S.paper(H, W, 28, IVORY, 5)
        self.bg = np.clip(bg * S.vignette(H, W, 0.1), 0, 255)

    # ------------------------------------------------------------------ state
    def lay(self, t):
        k = sstep(*T["shrink"], t) * (1 - sstep(*T["reset"], t))
        (x0, y0, s0), (x1, y1, s1) = LAY
        return lerp(x0, x1, k), lerp(y0, y1, k), lerp(s0, s1, k), k

    def minutes(self, t):
        if t < T["sweep"][0]:
            return 0.0
        if t < T["reset"][0]:
            u = (t - T["sweep"][0]) / (T["sweep"][1] - T["sweep"][0])
            if u >= 1:                                     # a tiny overshoot settle on 30
                v = t - T["sweep"][1]
                return 30 + 0.8 * math.exp(-v * 5) * math.sin(v * 18)
            return 30 * sstep(0, 1, u)
        return 30 * (1 - sstep(*T["reset"], t))

    def wobble(self, t):
        a = 0.0
        for t0, amp in [(T["press"], 2.5), (T["sweep"][1], 1.5), (T["reset"][1], 1.5)]:
            if t > t0:
                u = t - t0
                a += amp * math.exp(-u * 3.0) * math.sin(u * 9.0)
        return a

    def lit(self, t):
        return sstep(T["press"], T["press"] + 0.08, t) * (1 - sstep(T["reset"][0], T["reset"][0] + 0.2, t))

    def press(self, t):
        """How far (px, sprite units) the taxi sign is pushed down."""
        p = 0.0
        for t0 in (T["press"], T["c1b"]):
            u = t - t0 + 0.08
            if 0 < u < 0.3:
                p = max(p, 18 * math.sin(min(1, u / 0.3) * math.pi))
        return p

    def wedge(self, mins):
        q = round(mins * 4) / 4
        if q not in self.wedges:
            self.wedges[q] = A.wedge(q)
        return self.wedges[q]

    # ------------------------------------------------------------------ drawing
    def frame(self, t):
        img = self.bg.copy()
        cx, cy, s, k = self.lay(t)
        rot = self.wobble(t)
        r = math.radians(rot)

        def at(dx, dy):
            dx, dy = dx * s, dy * s
            return cx + dx * math.cos(r) - dy * math.sin(r), cy + dx * math.sin(r) + dy * math.cos(r)
        blit(img, self.sh, cx, cy + (A.R_OUT + 34) * s, sx=s, sy=s)
        self.headline(img, t, k)
        lit = self.lit(t)
        sy_ = -(A.CY - 70) + self.press(t)
        if lit > 0:
            gx, gy = at(0, sy_)
            pulse = 1 + 0.06 * math.sin(t * 6)
            blit(img, self.glow, gx, gy, rot=rot, sx=s * pulse, sy=s * pulse, alpha=lit)
        blit(img, self.sign[0], *at(0, sy_), rot=rot, sx=s, sy=s, alpha=1 - lit)
        blit(img, self.sign[1], *at(0, sy_), rot=rot, sx=s, sy=s, alpha=lit)
        blit(img, self.body, *at(*SOFF), rot=rot, sx=s, sy=s)
        mins = self.minutes(t)
        wg = self.wedge(max(0.0, min(30.0, mins)))
        if wg is not None:
            blit(img, wg, *at(*SOFF), rot=rot, sx=s, sy=s)
        blit(img, self.dial, *at(*SOFF), rot=rot, sx=s, sy=s)
        tick = 0.0
        if t < T["sweep"][0]:                                 # the needle trembles at 0 while it waits
            tick = 1.2 * math.sin(t * 22) * sstep(T["press"], T["press"] + 0.1, t)
        blit(img, self.needle, cx, cy, rot=rot + 6 * mins + tick, sx=s, sy=s)
        blit(img, self.cap, cx, cy, sx=s, sy=s)
        blit(img, self.nums, *at(*SOFF), rot=rot, sx=s, sy=s)
        self.prompt(img, t)
        self.bubble(img, t)
        self.words(img, t)
        return img

    def headline(self, img, t, k):
        y, sc = lerp(350, 300, k), lerp(1.0, 0.62, k)
        v = t - T["c1on"]
        pop_ = 1 + 0.07 * math.sin(min(1.0, v / 0.35) * math.pi) if 0 < v < 0.35 else 1.0
        out = 1 - sstep(T["key"] - 0.2, T["key"] + 0.1, t) * (1 - sstep(*T["reset"], t))
        text(img, "Quanto ci vuole?", "serif_it", 118, EMPH, 540, y, sx=sc * pop_, sy=sc * pop_, wght=640,
             shadow=(3, 5, 3, 0.08), a=out)
        text(img, "= How long does it take?", "semi", 52, GREY, 540, 462, a=(1 - k) * out)
        text(img, "= How long does it take?", "semi", 42, GREY, 540, 372, a=k * out)

    def prompt(self, img, t):
        a = sstep(2.0, 2.3, t) * (1 - sstep(T["bB"] - 0.25, T["bB"], t))
        if a <= 0:
            return
        d = 14 * (1 - a)
        text(img, "Taxi to the airport.", "bold", 58, NAVY, 540, 500 + d, a=a)
        text(img, "What will the driver say?", "serif_it", 76, EMPH, 540, 610 + d, a=a, wght=640,
             shadow=(3, 5, 3, 0.06))
        q = t - 2.6
        if q > 0:
            for i in range(3):
                b = 0.5 + 0.5 * math.sin(q * 7 - i * 0.9)
                comp(img, _dot(), NAVY, 540 - 50 + i * 40 - 9, 715 - 8 * b, a * (0.35 + 0.65 * b))

    def bubble(self, img, t):
        a = sstep(T["bB"] - 0.1, T["bB"] + 0.2, t) * (1 - sstep(T["key"] - 0.25, T["key"], t))
        if a <= 0:
            return
        hk = sstep(T["hl"], T["hl"] + 0.3, t)
        x0, y0, w, h = 85, 452 + 16 * (1 - a), 910, 250
        m = np.zeros((H, W), np.float32)
        sub = np.zeros((h + 60, w), np.float32)
        sub[:h] = _rr(h, w, 34)
        tx = 120
        tri = np.array([[tx, h - 4], [tx + 44, h - 4], [tx, h + 44]], np.float32)
        cv2.fillPoly(sub, [np.round(tri * 4).astype(np.int32)], 1, cv2.LINE_AA, 2)
        ys, xs = int(y0), int(x0)
        m[ys:ys + h + 60, xs:xs + w] = sub
        edge = np.clip(m - cv2.erode(m, np.ones((7, 7), np.uint8)), 0, 1)
        sh = cv2.GaussianBlur(m, (0, 0), 10)
        sh = cv2.warpAffine(sh, np.float32([[1, 0, 6], [0, 1, 10]]), (W, H)) * 0.18
        img[:] = img * (1 - sh[..., None] * a)
        img[:] = img * (1 - m[..., None] * a) + np.array((255, 252, 246), np.float32) * (m[..., None] * a)
        img[:] = img * (1 - edge[..., None] * a) + np.array(NAVY, np.float32) * (edge[..., None] * a)
        lab = "Driver"
        lw = font("bold", 30).getlength(lab) + 36
        comp(img, _rr(50, int(lw), 25), NAVY, x0 + 40, y0 - 25, a)
        text(img, lab, "bold", 30, (255, 255, 255), x0 + 40 + lw / 2, y0, a=a)
        red = tuple(np.array(NAVY, np.float32) * (1 - hk) + np.array(EMPH, np.float32) * hk)
        _split(img, [("Circa ", NAVY), ("mezz\u2019ora", red), (",", NAVY)], "serif_it", 64, 540, y0 + 66, a, 600)
        _split(img, [("se non c\u2019\u00e8 traffico.", NAVY)], "serif_it", 64, 540, y0 + 140, a, 600)
        _split(img, [("About ", GREY), ("half an hour", red), (", if there\u2019s no traffic.", GREY)], "semi", 36,
               540, y0 + 208, a)

    def words(self, img, t):
        fo = 1 - sstep(T["reset"][0] - 0.25, T["reset"][0] + 0.05, t)
        kk = sstep(T["key"], T["key"] + 0.35, t) * (1 - sstep(T["cta"] - 0.25, T["cta"], t))
        if kk > 0:
            d = 14 * (1 - kk)
            text(img, "Quanto ci vuole?", "serif_it", 118, EMPH, 540, 420 + d, a=kk, wght=640, shadow=(3, 5, 3, 0.06))
            ek = sstep(T["key"] + 0.3, T["key"] + 0.6, t) * kk
            text(img, "= How long does it take?", "bold", 58, NAVY, 540, 560, a=ek)
        pk = sstep(T["pron"], T["pron"] + 0.3, t) * (1 - sstep(T["cta"] - 0.25, T["cta"], t))
        if pk > 0:
            sweep = sstep(T["c1b"] + 0.2, T["c1b"] + 1.1, t)
            parts = [("KWAHN", "black"), ("-toh  ", "semi"), ("chee  ", "semi"), ("VWOH", "black"), ("-leh", "semi")]
            ws = [font(fk, 60).getlength(q) for q, fk in parts]
            tot = sum(ws)
            x = 540 - tot / 2
            for (q, fk), wq in zip(parts, ws):
                text(img, q, fk, 60, EMPH if fk == "black" else (90, 88, 118), x + wq / 2, 680, a=pk)
                x += wq
            if sweep > 0:
                comp(img, np.ones((6, max(2, int(tot * sweep))), np.float32), GOLD, 540 - tot / 2, 720, pk)
        ck = sstep(T["cta"], T["cta"] + 0.35, t) * fo
        if ck > 0:
            yb = 540 + 14 * (1 - ck)
            text(img, "Send this to your future", "semi", 56, NAVY, 540, yb, a=ck)
            text(img, "Italy travel buddy.", "bold", 56, NAVY, 540, yb + 70, a=ck)
            f = font("bold", 56)
            ul = sstep(T["cta"] + 0.3, T["cta"] + 0.8, t)
            if ul > 0:
                bar = np.ones((5, max(2, int(f.getlength("travel buddy") * ul))), np.float32)
                comp(img, bar, EMPH, 540 - f.getlength("Italy travel buddy.") / 2 + f.getlength("Italy "), yb + 106, ck)


def _split(img, parts, kind, px, cx, cy, a, wght=None):
    """One centred line made of differently coloured runs."""
    f = font(kind, px, wght)
    tot = f.getlength("".join(p for p, _ in parts))
    x = cx - tot / 2
    for p, col in parts:
        wq = f.getlength(p)
        text(img, p, kind, px, col, x + wq / 2, cy, a=a, wght=wght)
        x += wq


_DOT = []


def _dot():
    if not _DOT:
        m = np.zeros((72, 72), np.uint8)
        cv2.circle(m, (36, 36), 34, 255, -1, cv2.LINE_AA)
        _DOT.append(cv2.resize(m, (18, 18), interpolation=cv2.INTER_AREA).astype(np.float32) / 255)
    return _DOT[0]


# -------------------------------------------------------------------------------------------- sound
def clip(name, peak=0.7):
    x = S.load_wav(os.path.join(AUD, name))
    return x / (np.abs(x).max() + 1e-6) * peak


def sound():
    import music
    ev = [(click(11) * 1.2, T["press"], 0.5), (bell(1318.5, 0.9) * 0.4, T["press"] + 0.04, 0.2),
          (bell(1046.5, 1.0) * 0.5, T["bB"] - 0.1, 0.2), (thud(3, 120) * 0.4, T["sweep"][1], 0.3),
          (sum(bell(f, 2.0, 0.1) for f in (523.25, 659.25, 783.99)) * 0.3, T["sweep"][1] + 0.05, 0.3),
          (sum(bell(f, 2.0, 0.1) for f in (587.33, 739.99, 880.0)) * 0.25, T["key"], 0.3),
          (click(12), T["c1b"] - 0.08, 0.35),
          (sum(bell(f, 2.2, 0.1) for f in (392.0, 523.25, 659.25)) * 0.3, T["cta"], 0.35)]
    for i in range(15):                                       # ticks as the needle sweeps, and back
        ev.append((click(40 + i) * 0.8, T["sweep"][0] + (T["sweep"][1] - T["sweep"][0]) * sstep(0, 1, i / 14), 0.35))
        ev.append((click(70 + i) * 0.5, T["reset"][0] + (T["reset"][1] - T["reset"][0]) * i / 14, 0.25))
    voices = [(clip("IBI-W06-026.wav"), T["c1"]),
              (S.load_wav(os.path.join(AUD, "q_n1.wav")), T["n1"]),
              (clip("IBI-W06-027.wav"), T["c2"]),
              (S.load_wav(os.path.join(AUD, "q_n2.wav")), T["n2"]),
              (clip("IBI-W06-026.wav"), T["c1b"]),
              (S.load_wav(os.path.join(AUD, "cta.wav")), T["n3"])]
    mus = music.score(T["end"] + 1, mood="pop", seed=28).astype(np.float32)
    mus = mus / (np.abs(mus).max() + 1e-6)
    return voices, ev, mus, [(T["c1"] - 0.1, T["c1b"] + 1.4, 0.5)]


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
    mp4 = os.path.join(out, "quanto_v1.mp4")
    S.encode(film.frame, T["end"], mp4, wav)
    I, tp = S.loudness(mp4)
    print(json.dumps({"lufs": I, "true_peak": tp, "probe": S.probe(mp4)}))


if __name__ == "__main__":
    main()
