"""CAPELLO O CAPPELLO? (Italian Before Italy, 26 Dec 2026). One letter or two, round 2: a hair or a hat?
A single springy curly hair bounces on the page. Pietro says "capello" (a hair); a second P drops into the word and a
navy felt hat falls from above and lands over the hair as Pietro says "cappello" (a hat). Then both words with their
pronunciation ("hold the double P"), an ear replay where the hat lifts (capello) and drops (cappello), the
travel-buddy ending, and the loop (the hat flies away, the hair is alone again).
python3 cappello_v1.py OUT_DIR [--stills t1,t2,...]   (audio work files in $IBI_AUD, outside the repo)"""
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
import hat_art as A
import xmas_art as X
from natale_v3 import bell, pop, rustle, thud

AUD = os.environ.get("IBI_AUD", "/home/claude/work/aud")
T = dict(n1=0.15, shrink=(2.0, 2.5), c1=2.3, c1on=2.49, drop=4.0, land=4.35, c2=4.2, wout=(5.45, 5.75),
         tin=(5.65, 5.95), n2=5.8, lift=8.0, c1b=8.05, fall=9.42, c2b=9.45, cta=10.9, n3=10.95, reset=(13.45, 13.9),
         end=14.0)
FLOOR = 1380
HAIR_S = 1.45
HS = 1.25
HAT_LAND, HAT_UP, HAT_OFF = 1166.0, 990.0, -300.0
WA, WB = "capello", "cappello"
GREY = (96, 96, 120)


class Film:
    def __init__(self):
        self.hat = A.hat()
        self.hair, self.foot = A.hair()
        self.sh = X.halftone_shadow(720, 100)
        bg = S.paper(H, W, 27, IVORY, 5)
        self.bg = np.clip(bg * S.vignette(H, W, 0.1), 0, 255)
        f = font("serif_it", 160, 600)
        self.xa = [540 - f.getlength(WA) / 2 + f.getlength(WA[:i]) + (f.getlength(WA[:i + 1]) - f.getlength(WA[:i])) / 2
                   for i in range(len(WA))]
        self.xb = [540 - f.getlength(WB) / 2 + f.getlength(WB[:i]) + (f.getlength(WB[:i + 1]) - f.getlength(WB[:i])) / 2
                   for i in range(len(WB))]

    # ------------------------------------------------------------------ state
    def hat_state(self, t):
        """(y of the hat centre, rotation, squash) ; the hat covers the hair when it is down."""
        if t < T["drop"]:
            return HAT_OFF, 0.0, 1.0
        if t < T["land"]:
            u = (t - T["drop"]) / (T["land"] - T["drop"])
            return lerp(HAT_OFF, HAT_LAND, u * u), -6 * (1 - u), 1.0
        sq = 1.0
        for t0 in (T["land"], T["fall"] + 0.25):
            if t0 < t < t0 + 0.45:
                v = (t - t0) / 0.45
                sq = 1 - 0.09 * math.sin(v * math.pi * 2) * (1 - v)
        if t < T["lift"]:
            return HAT_LAND, 0.0, sq
        if t < T["fall"]:
            u = ease_out_back(sstep(T["lift"], T["lift"] + 0.32, t), 1.2)
            bob = 8 * math.sin((t - T["lift"]) * 5)
            return lerp(HAT_LAND, HAT_UP, u) + bob * u, -8 * u, 1.0
        if t < T["fall"] + 0.25:
            u = (t - T["fall"]) / 0.25
            return lerp(HAT_UP, HAT_LAND, u * u), -8 * (1 - u), 1.0
        if t < T["reset"][0]:
            hop = 0.0
            for t0 in (11.7, 12.6):                        # two little hops while the ending is on screen
                if t0 < t < t0 + 0.34:
                    v = (t - t0) / 0.34
                    hop = -46 * 4 * v * (1 - v)
                if t0 + 0.34 < t < t0 + 0.6:
                    v = (t - t0 - 0.34) / 0.26
                    sq = 1 - 0.07 * math.sin(v * math.pi)
            return HAT_LAND + hop, 2.5 * hop / 46, sq
        u = sstep(*T["reset"], t)
        return lerp(HAT_LAND, HAT_OFF, u * u), 10 * u, 1.0

    def hair_spring(self, t):
        """Squash/stretch of the hair around its foot: (sx, sy, rot)."""
        sx, sy, rot = 1.0, 1.0, 0.0
        for t0, amp in [(0.0, 0.22), (T["c1on"], 0.10), (T["lift"] + 0.15, 0.14), (T["reset"][0] + 0.25, 0.12)]:
            if t >= t0:
                u = t - t0
                k = amp * math.exp(-u * 4.5) * math.sin(u * 16)
                sy += k
                sx -= k * 0.5
                rot += k * 12
        return sx, sy, rot

    # ------------------------------------------------------------------ drawing
    def frame(self, t):
        img = self.bg.copy()
        self.headline(img, t)
        hy, hrot, hsq = self.hat_state(t)
        # shadow: tighter and darker as the hat comes down
        near = np.clip((hy - HAT_OFF) / (HAT_LAND - HAT_OFF), 0, 1)
        kz = sstep(*T["shrink"], t) * (1 - sstep(*T["reset"], t))
        hs, fl = lerp(1.8, HAIR_S, kz), lerp(1070, FLOOR, kz)
        blit(img, self.sh, 540, fl + 16, sx=lerp(1.25, lerp(1.0, 1.18, near), kz), sy=lerp(1.3, 1.15, kz))
        # the hair, scaled about its foot line
        sx, sy, rot = self.hair_spring(t)
        hh, hw = self.hair.shape[:2]
        base = 270
        cy = fl - (base - hh / 2) * hs * sy
        blit(img, self.hair, 540, cy, rot=rot, sx=hs * sx, sy=hs * sy)
        # the hat over it
        sh_, sw_ = self.hat.shape[:2]
        bottom = A.BRIM_Y + 54
        if hy > -280:
            cyh = hy + (bottom - sh_ / 2) * HS * (1 - hsq)
            blit(img, self.hat, 540, cyh, rot=hrot, sx=HS / max(0.9, hsq) ** 0.5, sy=HS * hsq)
        self.word(img, t)
        self.table(img, t)
        self.cta(img, t)
        return img

    def headline(self, img, t):
        k = sstep(*T["shrink"], t) * (1 - sstep(*T["reset"], t))
        y, sc = lerp(360, 300, k), lerp(1.0, 0.68, k)
        out = 1.0
        text(img, "A hair or a hat?", "serif_it", 120, EMPH, 540, y, sx=sc, sy=sc, wght=640, shadow=(3, 5, 3, 0.08),
             a=out)
        text(img, "One letter changes the word.", "bold", 52, NAVY, 540, 468, a=1 - k)

    def word(self, img, t):
        a = sstep(T["c1"] - 0.1, T["c1"] + 0.2, t) * (1 - sstep(*T["wout"], t))
        if a <= 0:
            return
        y = 560
        m = sstep(T["drop"], T["drop"] + 0.3, t)
        for i, ch in enumerate(WA):
            j = i if i <= 2 else i + 1
            x = lerp(self.xa[i], self.xb[j], m)
            text(img, ch, "serif_it", 160, EMPH if ch == "p" else NAVY, x, y, a=a, wght=600)
        p = t - T["drop"] - 0.08
        if p > 0:
            q = ease_out_back(min(1.0, p / 0.32), 2.2)
            text(img, "p", "serif_it", 160, EMPH, self.xb[3], lerp(y - 220, y, q), a=a * min(1.0, p / 0.1), wght=600)
        ga = a * (1 - sstep(T["drop"] - 0.05, T["drop"] + 0.1, t))
        gb = a * sstep(T["land"], T["land"] + 0.2, t)
        text(img, "= a hair", "semi", 58, GREY, 540, y + 120, a=ga)
        text(img, "= a hat", "semi", 58, GREY, 540, y + 120, a=gb)

    def row(self, img, y, word, parts, gloss, a, hold):
        f = font("serif_it", 104, 600)
        x = 540 - f.getlength(word) / 2
        for i, ch in enumerate(word):
            wq = f.getlength(word[:i + 1]) - f.getlength(word[:i])
            text(img, ch, "serif_it", 104, EMPH if ch == "p" else NAVY, x + wq / 2, y, a=a, wght=600)
            x += wq
        parts = parts + [("   = " + gloss, "semi")]
        ws = [font(k, 46).getlength(q) for q, k in parts]
        x = 540 - sum(ws) / 2
        x0 = x
        for (q, k), wq in zip(parts, ws):
            text(img, q, k, 46, EMPH if k == "black" else GREY, x + wq / 2, y + 84, a=a)
            x += wq
        if hold > 0:                                          # the held double P, a gold bar under "kahp-"
            comp(img, np.ones((6, max(2, int(ws[0] * hold))), np.float32), GOLD, x0, y + 116, a)

    def table(self, img, t):
        a = sstep(*T["tin"], t) * (1 - sstep(T["cta"] - 0.25, T["cta"], t))
        if a <= 0:
            return
        d1 = 1.0 - 0.6 * sstep(T["fall"] - 0.1, T["fall"] + 0.1, t)
        d2 = 1.0 - 0.6 * sstep(T["lift"] - 0.1, T["lift"] + 0.1, t) * (1 - sstep(T["fall"] - 0.1, T["fall"] + 0.1, t))
        hold = sstep(T["n2"] + 0.2, T["n2"] + 1.4, t)
        self.row(img, 480, WA, [("kah-", "semi"), ("PEHL", "black"), ("-loh", "semi")], "a hair", a * d1, 0)
        self.row(img, 690, WB, [("kahp-", "semi"), ("PEHL", "black"), ("-loh", "semi")], "a hat", a * d2, hold)

    def cta(self, img, t):
        ck = sstep(T["cta"], T["cta"] + 0.35, t) * (1 - sstep(T["reset"][0] - 0.25, T["reset"][0] + 0.05, t))
        if ck <= 0:
            return
        yb = 560 + 14 * (1 - ck)
        text(img, "Send this to your future", "semi", 54, NAVY, 540, yb, a=ck)
        text(img, "Italy travel buddy.", "bold", 54, NAVY, 540, yb + 66, a=ck)
        f = font("bold", 54)
        ul = sstep(T["cta"] + 0.3, T["cta"] + 0.8, t)
        if ul > 0:
            bar = np.ones((5, max(2, int(f.getlength("travel buddy") * ul))), np.float32)
            comp(img, bar, EMPH, 540 - f.getlength("Italy travel buddy.") / 2 + f.getlength("Italy "), yb + 100, ck)


# -------------------------------------------------------------------------------------------- sound
def boing(d=0.5):
    n = int(d * SR)
    tt = np.arange(n) / SR
    f = 220 + 160 * np.exp(-tt * 6) * np.cos(tt * 60)
    ph = 2 * math.pi * np.cumsum(f) / SR
    return (np.sin(ph) * np.exp(-tt * 6) * 0.5).astype(np.float32)


def whoosh(d, seed, up=True):
    n = int(d * SR)
    x = S.noise_burst(n, seed, 300, 4000)
    e = np.sin(np.linspace(0, math.pi, n)) ** 2
    return (x * e * 0.5).astype(np.float32)


def sound():
    import music
    ev = [(boing(0.5), 0.02, 0.45), (boing(0.35) * 0.6, T["c1on"], 0.2), (whoosh(0.35, 3), T["drop"], 0.4),
          (thud(2, 90) * 0.6, T["land"], 0.45), (pop(), T["drop"] + 0.2, 0.35),
          (whoosh(0.3, 5), T["lift"], 0.35), (boing(0.35) * 0.6, T["lift"] + 0.15, 0.2),
          (thud(4, 95) * 0.5, T["fall"] + 0.25, 0.4), (thud(6, 110) * 0.3, 12.04, 0.25), (thud(7, 115) * 0.3, 12.94, 0.25), (whoosh(0.45, 7), T["reset"][0], 0.35),
          (bell(1046.5, 1.0) * 0.5, T["c1"] - 0.08, 0.2),
          (sum(bell(f, 2.0, 0.1) for f in (523.25, 659.25, 783.99)) * 0.3, T["tin"][0], 0.3),
          (sum(bell(f, 2.2, 0.1) for f in (392.0, 523.25, 659.25)) * 0.3, T["cta"], 0.35)]
    voices = [(S.load_wav(os.path.join(AUD, "cap_n1.wav")), T["n1"]),
              (S.load_wav(os.path.join(AUD, "IBI-W06-020.wav")), T["c1"]),
              (S.load_wav(os.path.join(AUD, "IBI-W06-021.wav")), T["c2"]),
              (S.load_wav(os.path.join(AUD, "cap_n2.wav")), T["n2"]),
              (S.load_wav(os.path.join(AUD, "IBI-W06-020.wav")), T["c1b"]),
              (S.load_wav(os.path.join(AUD, "IBI-W06-021.wav")), T["c2b"]),
              (S.load_wav(os.path.join(AUD, "cta.wav")), T["n3"])]
    mus = music.score(T["end"] + 1, mood="bounce", seed=27).astype(np.float32)
    mus = mus / (np.abs(mus).max() + 1e-6)
    return voices, ev, mus, [(T["c1"] - 0.1, T["c2b"] + 1.4, 0.5)]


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
    mp4 = os.path.join(out, "cappello_v1.mp4")
    S.encode(film.frame, T["end"], mp4, wav)
    I, tp = S.loudness(mp4)
    print(json.dumps({"lufs": I, "true_peak": tp, "probe": S.probe(mp4)}))


if __name__ == "__main__":
    main()
