"""TI PIACE? (Italian Before Italy, 26 Dec 2026, Santo Stefano). Christmas recap: they ask if you like the gift.
A navy knitted Christmas sweater swings on its hanger. Pietro asks "Ti piace?" and answers "Mi piace tantissimo!":
on "tantissimo" the cream snowflake on the chest is knitted over, row by row, into a red heart and little hearts
float up. The key phrase, its pronunciation and meaning, the travel-buddy ending, and the loop (the heart unknits).
python3 piace_v1.py OUT_DIR [--stills t1,t2,...]   (audio work files in $IBI_AUD, outside the repo)"""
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
import knit_art as K
import xmas_art as X
from natale_v3 import bell, thud
from negozio_v1 import Film as _Shop

AUD = os.environ.get("IBI_AUD", "/home/claude/work/aud")
T = dict(c1=0.3, c1on=0.52, n1=1.5, shrink=(1.6, 2.2), bB=4.3, c2=4.4, tant=5.25, knit=(5.2, 6.0), hearts=5.95,
         key=6.55, n2=6.7, pron=8.2, c2b=8.4, cta=10.55, n3=10.6, reset=(13.1, 13.6), end=13.9)
ROWS = 11
PEG = [(540, 632, 1.0), (540, 920, 0.8)]               # (x, y, scale) opening / after the shrink
HOFF = (-26, 57)                                        # hanger sprite centre relative to the peg
SOFF = (-26, 397)                                       # sweater sprite centre relative to the peg


class Film:
    def __init__(self):
        self.sA = K.sweater("snow")
        self.sB = K.sweater("heart")
        self.hanger, self.pegpt = K.hanger()
        self.peg = K.peg(20)
        self.heart = [K.heart(px) for px in (70, 90, 110)]
        self.sh = X.halftone_shadow(760, 110)
        rng = np.random.default_rng(26)
        self.hp = [dict(x=rng.uniform(-200, 200), vx=rng.uniform(-300, 300), vy=rng.uniform(-260, -120),
                        k=int(rng.integers(0, 3)), dl=rng.uniform(0, 0.35), ph=rng.uniform(0, 6)) for _ in range(9)]
        bg = S.paper(H, W, 26, IVORY, 5)
        self.bg = np.clip(bg * S.vignette(H, W, 0.1), 0, 255)

    # ------------------------------------------------------------------ state
    def lay(self, t):
        k = sstep(*T["shrink"], t) * (1 - sstep(*T["reset"], t))
        (x0, y0, s0), (x1, y1, s1) = PEG
        return lerp(x0, x1, k), lerp(y0, y1, k), lerp(s0, s1, k), k

    def swing(self, t):
        a = 0.0
        for t0, amp in [(0.02, 7), (T["tant"], 3), (T["knit"][1], 4), (T["reset"][0], 3)]:
            if t > t0:
                u = t - t0
                a += amp * math.exp(-u * 2.0) * math.sin(u * 6.0)
        return a

    def rows_done(self, t):
        """How many motif rows (from the bottom) are knitted in the heart colourway."""
        on = (t - T["knit"][0]) / (T["knit"][1] - T["knit"][0])
        off = (t - T["reset"][0]) / (T["reset"][1] - T["reset"][0])
        n = int(np.clip(on, 0, 1) * ROWS + 1e-6) if t < T["reset"][0] else int(np.clip(1 - off, 0, 1) * ROWS + 1e-6)
        return n

    def sweater(self, t):
        n = self.rows_done(t)
        if n <= 0:
            return self.sA
        if n >= ROWS:
            return self.sB
        spr = self.sA.copy()
        x0, y0, x1, y1 = K.MOTIF_BOX
        cut = y1 - n * K.CH
        spr[cut:y1, x0:x1] = self.sB[cut:y1, x0:x1]
        return spr

    # ------------------------------------------------------------------ drawing
    def frame(self, t):
        img = self.bg.copy()
        px, py, s, k = self.lay(t)
        rot = self.swing(t)
        r = math.radians(rot)

        def at(off):
            ox, oy = off[0] * s, off[1] * s
            return px + ox * math.cos(r) - oy * math.sin(r), py + ox * math.sin(r) + oy * math.cos(r)
        blit(img, self.sh, px - 20 * s + rot * 6, py + 770 * s, sx=s, sy=s)
        self.headline(img, t, k)
        blit(img, self.hanger, *at(HOFF), rot=rot, sx=s, sy=s)
        n = self.rows_done(t)
        pk = 1.0
        if T["knit"][1] < t < T["knit"][1] + 0.4:
            pk = 1 + 0.04 * math.sin((t - T["knit"][1]) / 0.4 * math.pi)
        blit(img, self.sweater(t), *at(SOFF), rot=rot, sx=s * pk, sy=s * pk)
        if 0 < n < ROWS and T["knit"][0] < t < T["knit"][1]:          # a gold "needle" glint on the row being knitted
            x0, y0, x1, y1 = K.MOTIF_BOX
            for q in range(8):
                gx, gy = at((SOFF[0] - 385 + x0 + (x1 - x0) * q / 7, SOFF[1] - 350 + y1 - n * K.CH))
                comp(img, np.ones((5, 18), np.float32), GOLD, gx - 9, gy - 2, 0.8)
        blit(img, self.peg, px, py)
        self.hearts(img, t, at)
        self.prompt(img, t)
        self.bubble(img, t)
        self.words(img, t)
        return img

    def hearts(self, img, t, at):
        p = t - T["hearts"]
        if p <= 0 or p > 2.2:
            return
        cx, cy = at((SOFF[0], SOFF[1] - 350 + 300))
        for h in self.hp:
            q = p - h["dl"]
            if q <= 0:
                continue
            a = sstep(0, 0.15, q) * (1 - sstep(0.7, 1.1, q))
            sc = 0.6 + 0.4 * sstep(0, 0.3, q)
            x = cx + h["x"] * 0.5 + h["vx"] * q + 18 * math.sin(q * 5 + h["ph"])
            y = cy + h["vy"] * q
            blit(img, self.heart[h["k"]], x, y, rot=10 * math.sin(q * 4 + h["ph"]), sx=sc, sy=sc, alpha=a)

    def headline(self, img, t, k):
        y, sc = lerp(360, 300, k), lerp(1.0, 0.62, k)
        v = t - T["c1on"]
        pop_ = 1 + 0.07 * math.sin(min(1.0, v / 0.35) * math.pi) if 0 < v < 0.35 else 1.0
        out = 1 - sstep(T["key"] - 0.2, T["key"] + 0.1, t) * (1 - sstep(*T["reset"], t))
        text(img, "Ti piace?", "serif_it", 150, EMPH, 540, y, sx=sc * pop_, sy=sc * pop_, wght=640,
             shadow=(3, 5, 3, 0.08), a=out)
        text(img, "= Do you like it?", "semi", 50, (96, 96, 120), 540, 476, a=1 - k)
        text(img, "How do you answer?", "bold", 56, NAVY, 540, 544, a=1 - k)
        text(img, "= Do you like it?", "semi", 44, (96, 96, 120), 540, 374, a=k * out)

    def prompt(self, img, t):
        a = sstep(2.25, 2.55, t) * (1 - sstep(T["bB"] - 0.25, T["bB"], t))
        if a <= 0:
            return
        d = 14 * (1 - a)
        text(img, "Tell them you love it:", "bold", 56, NAVY, 540, 500 + d, a=a)
        text(img, "\u201cI love it!\u201d = ?", "serif_it", 104, EMPH, 540, 630 + d, a=a, wght=640, shadow=(3, 5, 3, 0.06))
        q = t - 3.2
        if q > 0:                                             # three typing dots, as if you are about to answer
            for i in range(3):
                b = 0.5 + 0.5 * math.sin(q * 7 - i * 0.9)
                comp(img, _dot(), NAVY, 540 - 50 + i * 40 - 9, 745 - 8 * b, a * (0.35 + 0.65 * b))

    def bubble(self, img, t):
        a = sstep(T["bB"] - 0.1, T["bB"] + 0.2, t) * (1 - sstep(T["key"] - 0.25, T["key"], t))
        _Shop.bubble(self, img, 150, 500, 780, 150, "You", "Mi piace tantissimo!", "I love it!", a, False,
                     "tantissimo!", sstep(T["tant"], T["tant"] + 0.3, t))

    def words(self, img, t):
        fo = 1 - sstep(T["reset"][0] - 0.25, T["reset"][0] + 0.05, t)
        kk = sstep(T["key"], T["key"] + 0.35, t) * (1 - sstep(T["cta"] - 0.25, T["cta"], t))
        G = (90, 88, 118)
        if kk > 0:
            d = 14 * (1 - kk)
            text(img, "Mi piace", "serif_it", 116, NAVY, 540, 400 + d, a=kk, wght=640, shadow=(3, 5, 3, 0.06))
            text(img, "tantissimo!", "serif_it", 116, EMPH, 540, 610 + d, a=kk, wght=640, shadow=(3, 5, 3, 0.06))
            ek = sstep(T["key"] + 0.3, T["key"] + 0.6, t) * kk
            text(img, "= I love it!", "bold", 60, NAVY, 540, 805, a=ek)
        pk = sstep(T["pron"], T["pron"] + 0.3, t) * (1 - sstep(T["cta"] - 0.25, T["cta"], t))
        if pk > 0:
            sweep = sstep(T["c2b"] + 0.15, T["c2b"] + 1.75, t)
            for parts, y, a0, a1 in ([[("mee  ", "semi"), ("PYAH", "black"), ("-cheh", "semi")], 496, 0.0, 0.42],
                                     [[("tahn-", "semi"), ("TEES", "black"), ("-see-moh", "semi")], 706, 0.42, 1.0]):
                ws = [font(fk, 52).getlength(q) for q, fk in parts]
                tot = sum(ws)
                x = 540 - tot / 2
                for (q, fk), wq in zip(parts, ws):
                    text(img, q, fk, 52, EMPH if fk == "black" else G, x + wq / 2, y, a=pk)
                    x += wq
                u = np.clip((sweep - a0) / (a1 - a0), 0, 1)
                if u > 0:
                    comp(img, np.ones((6, max(2, int(tot * u))), np.float32), GOLD, 540 - tot / 2, y + 36, pk)
        ck = sstep(T["cta"], T["cta"] + 0.35, t) * fo
        if ck > 0:
            yb = 560 + 14 * (1 - ck)
            text(img, "Send this to your future", "semi", 54, NAVY, 540, yb, a=ck)
            text(img, "Italy travel buddy.", "bold", 54, NAVY, 540, yb + 66, a=ck)
            f = font("bold", 54)
            ul = sstep(T["cta"] + 0.3, T["cta"] + 0.8, t)
            if ul > 0:
                bar = np.ones((5, max(2, int(f.getlength("travel buddy") * ul))), np.float32)
                comp(img, bar, EMPH, 540 - f.getlength("Italy travel buddy.") / 2 + f.getlength("Italy "), yb + 100, ck)


_DOT = []


def _dot():
    if not _DOT:
        m = np.zeros((72, 72), np.uint8)
        cv2.circle(m, (36, 36), 34, 255, -1, cv2.LINE_AA)
        _DOT.append(cv2.resize(m, (18, 18), interpolation=cv2.INTER_AREA).astype(np.float32) / 255)
    return _DOT[0]


# -------------------------------------------------------------------------------------------- sound
PENTA = [523.25, 587.33, 659.25, 783.99, 880.0, 1046.5, 1174.66, 1318.5, 1568.0, 1760.0]


def click(seed):
    n = int(0.06 * SR)
    a = S.noise_burst(n, seed, 2500, 9000) * S.env(n, 0.001, 0.008, 80) * 0.6
    tt = np.arange(n) / SR
    b = np.sin(2 * math.pi * 3100 * tt) * np.exp(-tt * 70) * 0.35
    return (a + b).astype(np.float32)


def sound():
    import music
    ev = [(thud(1, 100) * 0.3, 0.05, 0.25), (bell(1318.5, 0.9) * 0.4, T["c1on"], 0.15),
          (bell(1046.5, 1.0) * 0.5, T["bB"] - 0.1, 0.2),
          (sum(bell(f, 2.0, 0.1) for f in (523.25, 659.25, 783.99)) * 0.3, T["key"], 0.35),
          (sum(bell(f, 2.2, 0.1) for f in (392.0, 523.25, 659.25)) * 0.3, T["cta"], 0.35)]
    dt = (T["knit"][1] - T["knit"][0]) / ROWS
    for i in range(ROWS):
        ev.append((click(30 + i), T["knit"][0] + (i + 1) * dt - 0.01, 0.45))
        ev.append((click(60 + i) * 0.6, T["reset"][0] + (i + 1) * (T["reset"][1] - T["reset"][0]) / ROWS, 0.3))
    for i in range(8):
        ev.append((bell(PENTA[i + 2], 0.8), T["hearts"] + i * 0.06, 0.18))
    voices = [(S.load_wav(os.path.join(AUD, "IBI-W06-005.wav")), T["c1"]),
              (S.load_wav(os.path.join(AUD, "piace_n1.wav")), T["n1"]),
              (S.load_wav(os.path.join(AUD, "IBI-W06-006.wav")), T["c2"]),
              (S.load_wav(os.path.join(AUD, "piace_n2.wav")), T["n2"]),
              (S.load_wav(os.path.join(AUD, "IBI-W06-006.wav")), T["c2b"]),
              (S.load_wav(os.path.join(AUD, "cta.wav")), T["n3"])]
    mus = music.score(T["end"] + 1, mood="lofi", seed=26).astype(np.float32)
    mus = mus / (np.abs(mus).max() + 1e-6)
    return voices, ev, mus, [(T["c1"] - 0.1, T["c2b"] + 2.0, 0.5)]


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
    mp4 = os.path.join(out, "piace_v1.mp4")
    S.encode(film.frame, T["end"], mp4, wav)
    I, tp = S.loudness(mp4)
    print(json.dumps({"lufs": I, "true_peak": tp, "probe": S.probe(mp4)}))


if __name__ == "__main__":
    main()
