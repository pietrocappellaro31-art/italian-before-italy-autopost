"""WHERE, OR WHAT TIME? (Italian Before Italy, 30 Dec 2026). New Year's Eve: meeting friends for the fireworks.
A striped firework rocket stands on the page, its fuse spitting sparks. Pietro asks "A che ora ci vediamo?" (what
time, not where); his friend answers "Alle undici, davanti al bar." and on "Alle undici" the rocket launches and bursts
into a red and gold starburst with a big 11 in the middle. Then the key question with its pronunciation, the
travel-buddy ending, and the loop (the burst fades and a new rocket rises into place).
python3 fuochi_v1.py OUT_DIR [--stills t1,t2,...]   (audio work files in $IBI_AUD, outside the repo)"""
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
import firework_art as A
import xmas_art as X
from natale_v3 import bell, thud
from anno_v1 import _line

AUD = os.environ.get("IBI_AUD", "/home/claude/work/aud")
T = dict(n1=0.12, c1=2.2, reveal=4.0, n2=4.15, c2=5.85, launch=(5.9, 6.45), c2b=8.83, pron=9.9, c1b=10.0, cta=11.95,
         n3=12.0, fade=(13.5, 14.1), rise=(14.25, 14.85), end=15.0)
REST = (540, 1130, 1.15)
BURST = (540, 880)
GREY = (96, 96, 120)


class Film:
    def __init__(self):
        self.rocket = A.rocket()
        self.spark = A.spark(44)
        self.spark_r = A.spark(34, (236, 80, 70))
        self.shadow = X.halftone_shadow(360, 70)
        self.big = A.Burst(36, 390, 4)
        self.left = A.Burst(20, 170, 7, cols=((214, 160, 50), EMPH))
        self.right = A.Burst(20, 150, 9, cols=((214, 160, 50), NAVY))
        rng = np.random.default_rng(31)
        self.fz = [dict(ang=rng.uniform(-150, -20), v=rng.uniform(160, 420), ph=rng.uniform(0, 1), life=rng.uniform(0.35, 0.7),
                        red=bool(rng.random() < 0.3)) for _ in range(40)]
        bg = S.paper(H, W, 31, IVORY, 5)
        self.bg = np.clip(bg * S.vignette(H, W, 0.1), 0, 255)

    # ------------------------------------------------------------------ state
    def rocket_pos(self, t):
        """(x, y, scale, rot, visible) of the rocket sprite centre."""
        x, y, s = REST
        if t < T["launch"][0]:
            rot = 2.2 * math.sin(t * 9) * (0.4 + 0.6 * math.exp(-t * 3))
            hop = -26 * math.sin(min(1.0, t / 0.35) * math.pi) if t < 0.35 else 0.0
            return x, y + hop, s, rot, True
        if t < T["launch"][1]:
            u = (t - T["launch"][0]) / (T["launch"][1] - T["launch"][0])
            yy = lerp(y, BURST[1] - 300 * s, u * u)
            return x, yy, s * (1 - 0.25 * u), 0.0, True
        if t < T["rise"][0]:
            return x, y, s, 0.0, False
        u = sstep(*T["rise"], t)
        return x, lerp(H + 600, y, ease_out_back(u, 1.0)), s, 0.0, True

    # ------------------------------------------------------------------ drawing
    def frame(self, t):
        img = self.bg.copy()
        x, y, s, rot, vis = self.rocket_pos(t)
        # bursts (behind the words)
        p = t - T["launch"][1]
        if p > 0:
            ba = (1 - sstep(*T["fade"], t)) * (1 - 0.35 * sstep(T["pron"] - 0.2, T["pron"] + 0.2, t))
            self.big.draw(img, BURST[0], BURST[1], p, ba)
            self.left.draw(img, 230, 1150, p - 0.45, ba)
            self.right.draw(img, 850, 760, p - 0.8, ba)
            if p < 0.3:                                          # the flash
                g = premul(np.zeros((600, 600, 3), np.float32) + np.array((255, 226, 150), np.float32),
                           _disc_glow(600) * (1 - p / 0.3))
                blit(img, g, BURST[0], BURST[1], sx=1.6, sy=1.6)
            self.eleven(img, t, p, ba)
        if vis:
            on_floor = t < T["launch"][0] or t >= T["rise"][0]
            if on_floor:
                lift = (y - REST[1])
                blit(img, self.shadow, x, REST[1] + 320 * s + 12, sx=s * (1 + lift / 600), sy=s)
            self.trail(img, t, x, y, s)
            blit(img, self.rocket, x, y, rot=rot, sx=s, sy=s)
            if t < T["launch"][1]:
                self.fizz(img, t, x, y, s, rot)
        self.words(img, t)
        return img

    def fizz(self, img, t, x, y, s, rot):
        r = math.radians(rot)
        dx, dy = (A.FUSE_TIP[0] - A.RW / 2) * s, (A.FUSE_TIP[1] - A.RH / 2) * s
        fx, fy = x + dx * math.cos(r) - dy * math.sin(r), y + dx * math.sin(r) + dy * math.cos(r)
        if t >= T["launch"][0]:                                  # once it flies, the sparks come out of the tail
            fx, fy = x, y + (A.TUBE[3] - A.RH / 2) * s
        for c in self.fz:
            q = ((t + c["ph"] * c["life"]) % c["life"]) / c["life"]
            a = math.radians(c["ang"] if t < T["launch"][0] else c["ang"] + 180)
            d = c["v"] * q * c["life"]
            px, py = fx + d * math.cos(a), fy + d * math.sin(a) + 260 * (q * c["life"]) ** 2
            blit(img, self.spark_r if c["red"] else self.spark, px, py, sx=1.1 - 0.7 * q, sy=1.1 - 0.7 * q, alpha=1 - q)

    def trail(self, img, t, x, y, s):
        if not (T["launch"][0] < t < T["launch"][1]):
            return
        tail = y + (A.TUBE[3] - A.RH / 2) * s
        for i in range(14):
            yy = tail + i * 38
            if yy > REST[1] + 300:
                break
            blit(img, self.spark, x + 6 * math.sin(i * 1.7 + t * 30), yy, sx=1.4 - i * 0.08, sy=1.4 - i * 0.08,
                 alpha=1 - i / 14)

    def eleven(self, img, t, p, ba):
        k = ease_out_back(min(1.0, max(0.0, (p - 0.12) / 0.4)), 1.8)
        if k <= 0:
            return
        sc = 0.4 + 0.6 * k
        m, pad, _ = text_mask("11", "black", 300)
        halo = np.clip(cv2.GaussianBlur(cv2.dilate(m, np.ones((25, 25), np.uint8)), (0, 0), 6) * 1.5, 0, 1)
        h, w = m.shape
        M = S.affine(w, h, BURST[0], BURST[1] + 10, 0, sc, sc)
        comp(img, cv2.warpAffine(halo, M, (W, H)), IVORY, 0, 0, ba * min(1.0, k))
        text(img, "11", "black", 300, NAVY, BURST[0], BURST[1] + 10, a=ba * min(1.0, k), sx=sc, sy=sc,
             shadow=(5, 8, 4, 0.12))
        text(img, "at eleven", "bold", 52, EMPH, BURST[0], BURST[1] + 175, a=ba * sstep(0.4, 0.7, p))

    def words(self, img, t):
        back = sstep(T["rise"][0] + 0.2, T["rise"][1], t)
        # 1. the hook question, then the line
        k1 = 1 - sstep(T["c2"] - 0.25, T["c2"], t)
        a = max(k1 if t < T["c2"] + 0.1 else 0.0, back)
        if a > 0:
            rv = sstep(T["reveal"], T["reveal"] + 0.3, t) * (1 - back)
            f = font("serif_it", 98, 640)
            tot = f.getlength("Where, or what time?")
            x0 = 540 - tot / 2
            wa = f.getlength("Where,")
            text(img, "Where,", "serif_it", 98, EMPH, x0 + wa / 2, 320, a=a * (1 - 0.7 * rv), wght=640,
                 shadow=(3, 5, 3, 0.08))
            text(img, "or", "serif_it", 98, NAVY, x0 + f.getlength("Where, ") + f.getlength("or") / 2, 320, a=a, wght=640,
                 shadow=(3, 5, 3, 0.08))
            wt = f.getlength("what time?")
            pop_ = 1 + 0.03 * math.sin(min(1.0, max(0.0, t - T["reveal"]) / 0.35) * math.pi) * (1 - back)
            text(img, "what time?", "serif_it", 98, EMPH, x0 + tot - wt / 2, 320, a=a, wght=640, sx=pop_, sy=pop_,
                 shadow=(3, 5, 3, 0.08))
            if rv > 0:
                comp(img, np.ones((7, max(2, int(wa * rv))), np.float32), NAVY, x0, 322, a * 0.8)
                comp(img, np.ones((8, max(2, int(wt * rv))), np.float32), GOLD, x0 + tot - wt, 378, a)
            la = a * sstep(T["c1"] - 0.1, T["c1"] + 0.15, t) * (t < T["rise"][0])
            hint = a * (1 - sstep(T["c1"] - 0.1, T["c1"] + 0.1, t)) if back == 0 else back
            text(img, "Listen.", "bold", 52, GREY, 540, 440, a=hint)
            text(img, "A che ora ci vediamo?", "serif_it", 94, NAVY, 540, 445, a=la, wght=600, shadow=(3, 5, 3, 0.06))
            ea = la * sstep(T["reveal"], T["reveal"] + 0.3, t)
            text(img, "= What time shall we meet?", "semi", 48, GREY, 540, 530, a=ea)
        # 2. the answer
        k2 = sstep(T["c2"] - 0.05, T["c2"] + 0.2, t) * (1 - sstep(T["pron"] - 0.25, T["pron"], t))
        if k2 > 0:
            d = 14 * (1 - k2)
            text(img, "Alle undici,", "serif_it", 100, EMPH, 540, 330 + d, a=k2, wght=620, shadow=(3, 5, 3, 0.06))
            bk = sstep(T["c2b"] - 0.05, T["c2b"] + 0.2, t) * k2
            text(img, "davanti al bar.", "serif_it", 100, NAVY, 540, 440, a=bk, wght=620, shadow=(3, 5, 3, 0.06))
            e1 = sstep(T["c2"] + 1.1, T["c2"] + 1.4, t) * k2 * (1 - bk)
            text(img, "= At eleven,", "semi", 48, GREY, 540, 540, a=e1)
            text(img, "= At eleven, in front of the caf\u00e9.", "semi", 48, GREY, 540, 540, a=bk * sstep(T["c2b"] + 0.5,
                                                                                                         T["c2b"] + 0.8, t))
        # 3. the key question and how to say it
        k3 = sstep(T["pron"], T["pron"] + 0.3, t) * (1 - sstep(T["cta"] - 0.25, T["cta"], t))
        if k3 > 0:
            d = 14 * (1 - k3)
            text(img, "A che ora ci vediamo?", "serif_it", 96, NAVY, 540, 330 + d, a=k3, wght=620, shadow=(3, 5, 3, 0.06))
            text(img, "= What time shall we meet?", "semi", 48, GREY, 540, 425, a=k3)
            parts = [("ah keh ", "semi"), ("OH", "black"), ("-rah  chee veh-", "semi"), ("DYAH", "black"), ("-moh", "semi")]
            ws = [font(fk, 46).getlength(q) for q, fk in parts]
            tot = sum(ws)
            x = 540 - tot / 2
            for (q, fk), wq in zip(parts, ws):
                text(img, q, fk, 46, EMPH if fk == "black" else (90, 88, 118), x + wq / 2, 515, a=k3)
                x += wq
            sweep = sstep(T["c1b"] + 0.1, T["c1b"] + 1.6, t)
            if sweep > 0:
                comp(img, np.ones((6, max(2, int(tot * sweep))), np.float32), GOLD, 540 - tot / 2, 553, k3)
        ck = sstep(T["cta"], T["cta"] + 0.35, t) * (1 - sstep(T["rise"][0] - 0.1, T["rise"][0] + 0.2, t))
        if ck > 0:
            yb = 360 + 14 * (1 - ck)
            text(img, "Send this to your future", "semi", 58, NAVY, 540, yb, a=ck)
            text(img, "Italy travel buddy.", "bold", 58, NAVY, 540, yb + 74, a=ck)
            f = font("bold", 58)
            ul = sstep(T["cta"] + 0.3, T["cta"] + 0.8, t)
            if ul > 0:
                bar = np.ones((5, max(2, int(f.getlength("travel buddy") * ul))), np.float32)
                comp(img, bar, EMPH, 540 - f.getlength("Italy travel buddy.") / 2 + f.getlength("Italy "), yb + 112, ck)


_G = {}


def _disc_glow(n):
    if n not in _G:
        yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
        d = ((xx - n / 2) / (n / 2)) ** 2 + ((yy - n / 2) / (n / 2)) ** 2
        _G[n] = np.clip(1 - d, 0, 1) ** 2 * 0.8
    return _G[n]


# -------------------------------------------------------------------------------------------- sound
def clip(name, peak=0.7):
    x = S.load_wav(os.path.join(AUD, name))
    return x / (np.abs(x).max() + 1e-6) * peak


def fizz(d, seed):
    n = int(d * SR)
    tt = np.arange(n) / SR
    crack = (np.random.default_rng(seed).random(n) > 0.992).astype(np.float32)
    crack = np.convolve(crack, np.exp(-np.arange(150) / 20), mode="same")
    return ((S.noise_burst(n, seed, 3000, 9000) * 0.18 + crack * 0.25) * np.minimum(1, tt / 0.05)).astype(np.float32)


def launch(d=0.6):
    n = int(d * SR)
    tt = np.arange(n) / SR
    f = 500 + 1800 * (tt / d) ** 1.5
    ph = 2 * math.pi * np.cumsum(f) / SR
    return ((np.sin(ph) * 0.25 + S.noise_burst(n, 3, 800, 6000) * 0.35) * np.sin(np.linspace(0, math.pi, n)) ** 0.7
            ).astype(np.float32)


def boom(seed=1):
    n = int(1.6 * SR)
    tt = np.arange(n) / SR
    low = np.sin(2 * math.pi * (70 - 25 * tt) * tt) * np.exp(-tt * 5)
    crack = (np.random.default_rng(seed).random(n) > 0.996).astype(np.float32) * np.exp(-tt * 1.6)
    crack = np.convolve(crack, np.exp(-np.arange(200) / 25), mode="same")
    return (low * 0.8 + S.noise_burst(n, seed, 60, 2500) * S.env(n, 0.002, 0.1, 7) * 0.6 + crack * 0.5
            ).astype(np.float32)


def sound():
    import music
    ev = [(fizz(T["launch"][0], 2) * 0.9, 0.0, 0.35), (thud(5, 120) * 0.4, 0.33, 0.25),
          (launch(T["launch"][1] - T["launch"][0] + 0.1), T["launch"][0], 0.5),
          (boom(1), T["launch"][1], 0.65), (boom(2) * 0.5, T["launch"][1] + 0.45, 0.35),
          (boom(3) * 0.45, T["launch"][1] + 0.8, 0.3),
          (sum(bell(f, 2.0, 0.1) for f in (587.33, 739.99, 880.0)) * 0.25, T["reveal"], 0.3),
          (sum(bell(f, 2.0, 0.1) for f in (523.25, 659.25, 783.99)) * 0.3, T["pron"], 0.25),
          (sum(bell(f, 2.2, 0.1) for f in (392.0, 523.25, 659.25)) * 0.3, T["cta"], 0.35),
          (fizz(0.8, 9) * 0.7, T["rise"][0] + 0.2, 0.3)]
    voices = [(S.load_wav(os.path.join(AUD, "fw_n1.wav")), T["n1"]),
              (clip("IBI-W06-044.wav"), T["c1"]),
              (S.load_wav(os.path.join(AUD, "fw_n2.wav")), T["n2"]),
              (clip("IBI-W06-045.wav"), T["c2"]),
              (clip("IBI-W06-044.wav"), T["c1b"]),
              (S.load_wav(os.path.join(AUD, "cta.wav")), T["n3"])]
    mus = music.score(T["end"] + 1, mood="bounce", seed=31).astype(np.float32)
    mus = mus / (np.abs(mus).max() + 1e-6)
    return voices, ev, mus, [(T["c1"] - 0.1, T["c1b"] + 1.9, 0.5)]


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
    mp4 = os.path.join(out, "fuochi_v1.mp4")
    S.encode(film.frame, T["end"], mp4, wav)
    I, tp = S.loudness(mp4)
    print(json.dumps({"lufs": I, "true_peak": tp, "probe": S.probe(mp4)}))


if __name__ == "__main__":
    main()
