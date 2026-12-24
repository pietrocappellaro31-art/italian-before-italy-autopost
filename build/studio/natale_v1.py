"""BUON NATALE (Italian Before Italy, 24 Dec 2026). Someone wishes you Buon Natale: what do you answer?
A wrapped gift waits under the question; it shakes, the lid pops off in a burst of confetti, and a gift tag rises
out of the tissue paper with Pietro's own answer, "Grazie, altrettanto!". Pronunciation on his slow take, the
meaning, the travel-buddy ending, and the loop back to the closed gift.
python3 natale_v1.py OUT_DIR [--stills t1,t2,...]"""
import json
import math
import os
import sys

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, "/home/claude/italian-before-italy-autopost/build")
from ibi_studio import *  # noqa: F401,F403
import ibi_studio as S
import xmas_art as X

AUD = os.path.join(HERE, "aud")
T = dict(n1=0.2, wig=(0.25, 0.75), shake=(2.45, 2.95), pop=2.95, open=(3.15, 3.9), rise=(3.2, 3.95),
         clip=3.95, w1=(3.95, 4.3), w2=(4.45, 4.85), pron=(5.75, 8.45), slow=6.0, trans=8.55, n2=8.6,
         cta=10.3, n3=10.35, reset=(12.15, 12.6), lid_back=(12.3, 12.62), end=12.9)
BODY_W, BODY_H = 600, 430
HOPS = [(0.32, 0.42, 70), (1.45, 0.34, 38)]


class Film:
    def __init__(self):
        self.body = X.gift_body()
        self.lid, self.lid_top = X.lid_with_bow()
        self.top = X.gift_open_top()
        self.tag, self.tag_sh = X.tag()
        self.shadow = X.halftone_shadow(820, 130)
        self.conf = X.confetti_sprites()
        rng = np.random.default_rng(24)
        self.cf = [dict(x=rng.uniform(-200, 200), vx=rng.uniform(-620, 620), vy=rng.uniform(-1700, -900),
                        r0=rng.uniform(0, 360), vr=rng.uniform(-700, 700), k=int(rng.integers(0, 5)),
                        sc=rng.uniform(0.8, 1.25), dl=rng.uniform(0, 0.08)) for _ in range(70)]
        bg = S.paper(H, W, 7, IVORY, 5)
        self.bg = np.clip(bg * S.vignette(H, W, 0.1), 0, 255)
        st = np.zeros((90, 90), np.float32)
        yy, xx = np.mgrid[0:90, 0:90].astype(np.float32) - 45
        st = np.clip(1 - (np.abs(xx) ** 0.5 + np.abs(yy) ** 0.5) / 6.2, 0, 1) ** 1.4 * 2
        st = np.clip(st + np.exp(-(xx * xx + yy * yy) / 60) * 0.6, 0, 1)
        self.star = premul(np.zeros((90, 90, 3), np.float32) + np.array((236, 198, 104), np.float32), st)
        r2 = np.random.default_rng(8)
        self.sp = []
        for i in range(9):
            a = r2.uniform(0, 2 * math.pi)
            self.sp.append((math.cos(a) * r2.uniform(400, 470), math.sin(a) * r2.uniform(220, 270),
                            r2.uniform(0, 1.6), r2.uniform(0.5, 0.9)))
        f = font("serif_it", 126, 560)
        self.w2px = min(126, 126 * 600 / f.getlength("altrettanto!"))

    # ------------------------------------------------------------------ layout
    def pose(self, t):
        k = sstep(*T["open"], t)
        s = lerp(1.24, 0.86, k)
        cy = lerp(1262, 1470, k)
        rot = 0.0
        a, b = T["shake"]
        if a < t < b:
            u = (t - a) / (b - a)
            rot = 3.2 * math.sin(u * math.pi * 7) * math.sin(u * math.pi)
        sy, hop = 1.0, 0.0
        for a, d, hh in HOPS:
            if a <= t < a + d:
                u = (t - a) / d
                hop = -hh * 4 * u * (1 - u)
            if a + d <= t < a + d + 0.25:
                u = (t - a - d) / 0.25
                sy = 1 - 0.06 * hh / 70 * math.sin(u * math.pi) * (1 - u)
        r = sstep(*T["reset"], t)                                      # back to the opening for the loop
        s, cy = lerp(s, 1.24, r), lerp(cy, 1262, r)
        return 540.0, cy + hop, s, rot, sy

    def head_y(self, t):
        k = sstep(3.15, 3.75, t) * (1 - sstep(*T["reset"], t))
        return lerp(330, 132, k), lerp(1.0, 0.74, k)

    def tag_pose(self, t):
        a, b = T["rise"]
        if t < a:
            return None
        cx, cy, s, _, _ = self.pose(t)
        top = cy - BODY_H / 2 * s
        u = min(1.0, (t - a) / (b - a))
        e = ease_out_back(u, 1.2)
        y = lerp(top + 60, 600, e)
        sc = lerp(0.22, 0.96, min(1.0, e))
        rot = lerp(-14, -2, e) + 1.1 * math.sin((t - a) * 2.4) * sstep(0.6, 1.0, u)
        return 540 + 20, y, sc, rot

    # ------------------------------------------------------------------ drawing
    def frame(self, t):
        return self._frame(t)

    def _frame(self, t):
        img = self.bg.copy()
        self.headline(img, t)
        cx, cy, s, rot, sy = self.pose(t)
        blit(img, self.shadow, cx + 10, cy + BODY_H / 2 * s + 18 * s, sx=s, sy=s)
        opened = T["pop"] <= t < T["lid_back"][1]
        if opened:
            ka = sstep(T["pop"], T["pop"] + 0.25, t)
            blit(img, self.top, cx, cy - BODY_H / 2 * s - 88 * s * ka, sx=s, sy=s * (0.5 + 0.5 * ka))
        tp = self.tag_pose(t)
        self.fade = 1 - sstep(12.05, 12.3, t)
        if self.fade <= 0:
            tp = None
        if tp and tp[2] < 0.5:                                  # still inside the box: behind the front wall
            self.draw_tag(img, t, tp)
        blit(img, self.body, cx, cy, rot=rot, sx=s, sy=s * sy)
        if tp and tp[2] >= 0.5:
            self.confetti(img, t, cy - BODY_H / 2 * s)
            self.draw_tag(img, t, tp)
        else:
            self.confetti(img, t, cy - BODY_H / 2 * s)
        self.draw_lid(img, t, cx, cy, s, rot, sy)
        self.words(img, t)
        return img

    def draw_lid(self, img, t, cx, cy, s, rot, sy):
        lh = self.lid.shape[0]
        lid_c = cy - BODY_H / 2 * s * sy - (59 - 16) * s           # centre of the lid band
        oc = lid_c - (self.lid_top + 59 - lh / 2) * s              # centre of the lid+bow sprite
        if t < T["pop"]:
            blit(img, self.lid, cx, oc, rot=rot, sx=s, sy=s)
            return
        p = t - T["pop"]
        if t >= T["lid_back"][0]:
            u = sstep(*T["lid_back"], t)
            blit(img, self.lid, cx, oc - 900 * (1 - u) ** 2, rot=8 * (1 - u), sx=s, sy=s)
            return
        if p > 0.9:
            return
        x = cx + 980 * p
        y = oc - 700 * p + 900 * p * p
        blit(img, self.lid, x, y, rot=-48 * p - 90 * p * p, sx=s, sy=s, alpha=1 - sstep(0.55, 0.9, p))

    def confetti(self, img, t, top):
        p = t - T["pop"]
        if p <= 0 or p > 1.9:
            return
        fade = 1 - sstep(1.2, 1.9, p)
        for c in self.cf:
            q = p - c["dl"]
            if q <= 0:
                continue
            x = 540 + c["x"] * 0.4 + c["vx"] * q
            y = top + c["vy"] * q + 1500 * q * q
            blit(img, self.conf[c["k"]], x, y, rot=c["r0"] + c["vr"] * q, sx=c["sc"],
                 sy=c["sc"] * abs(math.cos(q * 6 + c["r0"])) + 0.15, alpha=fade)

    def draw_tag(self, img, t, tp):
        x, y, sc, rot = tp
        cx, cy, s, _, _ = self.pose(t)
        # the gold string from the punched hole down into the box
        r = math.radians(rot)
        hx = x + (64 - self.tag.shape[1] / 2) * sc * math.cos(r)
        hy = y + (64 - self.tag.shape[1] / 2) * sc * math.sin(r)
        bx, by = 540, cy - BODY_H / 2 * s - 30 * s
        pts = []
        for u in np.linspace(0, 1, 40):
            px_ = lerp(hx, bx, u) - 110 * math.sin(u * math.pi) * sc
            py_ = lerp(hy, by, u) + 40 * math.sin(u * math.pi)
            pts.append((px_, py_))
        sa = 1 - sstep(T["rise"][1] - 0.1, T["rise"][1] + 0.25, t)       # the tag comes free of its string
        if sa <= 0:
            return self._tag_only(img, t, tp)
        m = np.zeros((H, W), np.uint8)
        cv2.polylines(m, [np.round(np.array(pts) * 4).astype(np.int32)], False, 255, int(5 * 4 * max(sc, 0.5)),
                      cv2.LINE_AA, 2)
        mf = m.astype(np.float32)[..., None] / 255 * sa
        img[:] = img * (1 - mf) + np.array(GOLD, np.float32) * mf
        self._tag_only(img, t, tp)

    def _tag_only(self, img, t, tp):
        x, y, sc, rot = tp
        y -= 60 * (1 - self.fade)
        blit(img, self.tag_sh, x, y, rot=rot, sx=sc, sy=sc, alpha=self.fade)
        blit(img, self.tag, x, y, rot=rot, sx=sc, sy=sc, alpha=self.fade)
        self.sparkles(img, t, x, y)
        self.tag_text(img, t, x, y, sc, rot)

    def sparkles(self, img, t, x, y):
        if t < 4.0:
            return
        for i, (dx, dy, ph, sz) in enumerate(self.sp):
            life = (t - 4.0 + ph) % 1.6
            if life > 0.7:
                continue
            k = math.sin(life / 0.7 * math.pi) * self.fade
            blit(img, self.star, x + dx, y + dy, rot=life * 90, sx=k * sz, sy=k * sz)

    def tag_text(self, img, t, x, y, sc, rot):
        r = math.radians(rot)

        def at(dx, dy):
            return x + (dx * math.cos(r) - dy * math.sin(r)) * sc, y + (dx * math.sin(r) + dy * math.cos(r)) * sc
        k1 = sstep(*T["w1"], t)
        k2 = sstep(*T["w2"], t)
        if k1 > 0:
            px, py = at(52, -78 + 18 * (1 - k1))
            text(img, "Grazie,", "serif_it", 92, NAVY, px, py, a=k1 * self.fade, sx=sc, sy=sc, rot=-rot, wght=520)
        if k2 > 0:
            pop = 1 + 0.08 * math.sin(min(1.0, (t - T["w2"][0]) / 0.45) * math.pi)
            px, py = at(52, 58)
            text(img, "altrettanto!", "serif_it", self.w2px, EMPH, px, py, a=k2 * self.fade, sx=sc * pop, sy=sc * pop, rot=-rot,
                 wght=600)

    def headline(self, img, t):
        y, k = self.head_y(t)
        fo = 1 - sstep(2.9, 3.1, t) + sstep(12.55, 12.85, t)
        text(img, "Someone wishes you", "semi", 52, NAVY, 540, y - 108 * k, sx=k, sy=k)
        text(img, "Buon Natale!", "serif_it", 168, EMPH, 540, y + 12 * k, sx=k, sy=k, wght=640,
             shadow=(3, 5, 3, 0.08))
        if fo > 0:
            text(img, "What do you answer?", "bold", 56, NAVY, 540, y + 138, a=fo)

    def words(self, img, t):
 
        a, b = T["pron"]
        pk = sstep(a, a + 0.25, t) * (1 - sstep(b - 0.2, b, t))
        if pk > 0:
            parts = [("GRAH", "black"), ("-tsyeh,  al-treh-", "semi"), ("TAHN", "black"), ("-toh", "semi")]
            ws = [font(fk, 54).getlength(q) for q, fk in parts]
            tot = sum(ws)
            x = 540 - sum(ws) / 2
            sweep = sstep(T["slow"] + 0.05, T["slow"] + 2.3, t)
            tot = sum(ws)
            acc = 0
            for (q, fk), wq in zip(parts, ws):
                lit = sstep(acc / tot - 0.02, acc / tot + 0.06, sweep) if sweep > 0 else 0
                base = np.array(EMPH if fk == "black" else (90, 88, 118), np.float32)
                dim = base * 0.45 + np.array((200, 196, 200), np.float32) * 0.55
                col = tuple(dim * (1 - lit) + base * lit)
                lift = 6 * math.sin(min(1.0, lit) * math.pi) if 0 < lit < 1 else 0
                text(img, q, fk, 54, col, x + wq / 2, 900 - lift, a=pk)
                x += wq
                acc += wq
            if sweep > 0:
                bar = np.ones((6, max(2, int(tot * sweep))), np.float32)
                comp(img, bar, GOLD, 540 - tot / 2, 942, pk)
        tk = sstep(T["trans"], T["trans"] + 0.3, t) * (1 - sstep(12.05, 12.3, t))
        if tk > 0:
            y = 905 + 14 * (1 - tk)
            text(img, "Thanks, same to you!", "serif_it", 70, NAVY, 540, y, a=tk, wght=520)
        ck = sstep(T["cta"], T["cta"] + 0.35, t) * (1 - sstep(12.05, 12.3, t))
        if ck > 0:
            yb = 1000 + 14 * (1 - ck)
            text(img, "Send this to your future", "semi", 50, NAVY, 540, yb, a=ck)
            text(img, "Italy travel buddy.", "bold", 50, NAVY, 540, yb + 62, a=ck)
            f = font("bold", 50)
            ul = sstep(T["cta"] + 0.3, T["cta"] + 0.8, t)
            if ul > 0:
                bar = np.ones((5, max(2, int(f.getlength("travel buddy") * ul))), np.float32)
                comp(img, bar, EMPH, 540 - f.getlength("Italy travel buddy.") / 2 + f.getlength("Italy "), yb + 94, ck)


# -------------------------------------------------------------------------------------------- sound
PENTA = [523.25, 587.33, 659.25, 783.99, 880.0, 1046.5, 1174.66, 1318.5, 1568.0, 1760.0]


def bell(f, d=1.2, b=0.3):
    tt = np.arange(int(d * SR)) / SR
    x = (np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * 2.76 * f * tt) * np.exp(-tt * 6)
         + b * np.sin(2 * np.pi * 5.4 * f * tt) * np.exp(-tt * 14))
    return (x * np.minimum(1, tt / 0.002) * np.exp(-tt * 3.2) * 0.5).astype(np.float32)


def thud(seed, f0=110):
    n = int(0.22 * SR)
    tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * (f0 - 60 * tt) * tt) * np.exp(-tt * 18) * 0.8 +
            S.noise_burst(n, seed, 80, 900) * S.env(n, 0.002, 0.03, 25) * 0.4).astype(np.float32)


def rustle(d, seed):
    n = int(d * SR)
    tt = np.arange(n) / SR
    crack = (np.random.default_rng(seed).random(n) > 0.985).astype(np.float32)
    crack = np.convolve(crack, np.exp(-np.arange(200) / 30), mode="same")
    return ((S.noise_burst(n, seed, 1500, 7000) * (0.25 + 0.2 * np.sin(tt * 40) ** 2) + crack * 0.35)
            * np.sin(np.linspace(0, np.pi, n)) ** 0.5).astype(np.float32)


def pop():
    n = int(0.25 * SR)
    tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * (420 - 900 * tt) * tt) * np.exp(-tt * 22) * 0.9
            + S.noise_burst(n, 5, 300, 4000) * S.env(n, 0.001, 0.02, 40) * 0.6).astype(np.float32)


def sound():
    import music
    ev = [(thud(1, 95) * 0.5, HOPS[0][0] + HOPS[0][1], 0.35), (thud(2, 105) * 0.35, HOPS[1][0] + HOPS[1][1], 0.3),
          (thud(3, 90) * 0.45, T["lid_back"][1], 0.3), (rustle(0.5, 3), T["shake"][0], 0.4), (pop(), T["pop"], 0.85)]
    for i in range(9):
        ev.append((bell(PENTA[i], 0.9), T["pop"] + 0.04 + i * 0.055, 0.22))
    ev.append((sum(bell(f, 2.0, 0.1) for f in (523.25, 659.25, 783.99)) * 0.35, T["rise"][0] + 0.25, 0.4))
    ev.append((bell(1046.5, 1.2) * 0.6, T["trans"], 0.25))
    ev.append((sum(bell(f, 2.2, 0.1) for f in (392.0, 523.25, 659.25)) * 0.3, T["cta"], 0.35))
    voices = [(S.load_wav(os.path.join(AUD, "n1.wav")), T["n1"]),
              (S.load_wav(os.path.join(AUD, "IBI-W05-011.wav")), T["clip"]),
              (S.load_wav(os.path.join(AUD, "IBI-W05-011-slow.wav")), T["slow"]),
              (S.load_wav(os.path.join(AUD, "n2.wav")), T["n2"]),
              (S.load_wav(os.path.join(AUD, "n3.wav")), T["n3"])]
    mus = music.score(T["end"] + 1, mood="caffe", seed=12).astype(np.float32)
    mus = mus / (np.abs(mus).max() + 1e-6)
    return voices, ev, mus, [(T["clip"] - 0.1, T["slow"] + 2.6, 0.5)]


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
    mp4 = os.path.join(out, "natale.mp4")
    S.encode(film.frame, T["end"], mp4, wav)
    I, tp = S.loudness(mp4)
    print(json.dumps({"lufs": I, "true_peak": tp, "probe": S.probe(mp4)}))


if __name__ == "__main__":
    main()
