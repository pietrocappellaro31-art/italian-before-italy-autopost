"""QUEST'ANNO IMPARO L'ITALIANO! (Italian Before Italy, 27 Dec 2026). New Year's resolutions.
A tear-off desk calendar shows 31 DICEMBRE 2026. As Pietro says "Quest'anno imparo l'italiano!" the page is torn off
and flies away, revealing 1 GENNAIO 2027 in a burst of confetti, and a gold star lands on the new page. Then the
sentence word by word (this year / I'm learning / Italian) with the pronunciation of each word on Pietro's replay,
the travel-buddy ending, and the loop (the old page flies back on).
python3 propositi_v1.py OUT_DIR [--stills t1,t2,...]   (audio work files in $IBI_AUD, outside the repo)"""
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
import calendar_art as A
import xmas_art as X
from natale_v3 import bell, pop, rustle, thud
from quanto_v1 import _split, clip

AUD = os.environ.get("IBI_AUD", "/home/claude/work/aud")
T = dict(c1=0.30, l1=0.5, l2=1.0, tear=(0.5, 1.3), conf=0.95, en=1.8, n1=2.4, star=2.75, shrink=(4.4, 5.0),
         key=4.7, n2=4.8, c1b=7.3, rows=(7.5, 8.05, 8.55, 9.15), cta=9.6, n3=9.65, reset=(12.3, 12.85), end=13.1)
LAY = [(540, 1090, 1.0), (540, 1225, 0.7)]             # board centre and scale: opening / after the shrink
GREY = (96, 96, 120)
ROWS = [("Quest\u2019anno", "this year", [("kweh-", "semi"), ("STAHN", "black"), ("-noh", "semi")]),
        ("imparo", "I\u2019m learning", [("eem-", "semi"), ("PAH", "black"), ("-roh", "semi")]),
        ("l\u2019italiano", "Italian", [("lee-tah-", "semi"), ("LYAH", "black"), ("-noh", "semi")])]


class Film:
    def __init__(self):
        self.board = A.board()
        self.old = A.page("31", "DICEMBRE 2026", "gioved\u00ec")
        self.new = A.page("1", "GENNAIO 2027", "venerd\u00ec", seed=2)
        self.pshadow = A.page_shadow()
        self.star = A.star(120)
        self.sh = X.halftone_shadow(760, 110)
        self.conf = X.confetti_sprites()
        rng = np.random.default_rng(29)
        self.cf = [dict(x=rng.uniform(-300, 300), vx=rng.uniform(-520, 520), vy=rng.uniform(-1300, -700),
                        k=int(rng.integers(0, 5)), dl=rng.uniform(0, 0.15), r0=rng.uniform(0, 6),
                        vr=rng.uniform(-500, 500), sc=rng.uniform(0.8, 1.3)) for _ in range(46)]
        bg = S.paper(H, W, 29, IVORY, 5)
        self.bg = np.clip(bg * S.vignette(H, W, 0.1), 0, 255)

    def lay(self, t):
        k = sstep(*T["shrink"], t) * (1 - sstep(*T["reset"], t))
        (x0, y0, s0), (x1, y1, s1) = LAY
        return lerp(x0, x1, k), lerp(y0, y1, k), lerp(s0, s1, k), k

    def bob(self, t):
        a = 0.0
        for t0, amp in [(T["tear"][0] + 0.3, 2.0), (T["star"] + 0.25, 1.2), (T["reset"][1], 1.6)]:
            if t > t0:
                u = t - t0
                a += amp * math.exp(-u * 3.0) * math.sin(u * 9.0)
        return a

    def page_pose(self, t):
        """Old page offset (dx, dy, rot, sy) from its place, in board units; None when it is gone."""
        a, b = T["tear"]
        if t < a:                                            # the corner flutters: it wants to go
            f = 1.5 * math.sin(t * 30) * sstep(0.0, 0.08, t) * (1 - sstep(0.35, a, t))
            return 0, 0, f, 1.0
        if t < b:
            u = (t - a) / (b - a)
            lift = sstep(0, 0.35, u)
            fly = max(0.0, (u - 0.3) / 0.7)
            return 760 * fly ** 1.6, -40 * lift - 1150 * fly ** 1.3, -6 * lift + 55 * fly, 1 - 0.06 * lift
        c, d = T["reset"]
        if t < c:
            return None
        u = 1 - sstep(c, d, t)
        return 760 * u ** 1.6, -1150 * u ** 1.3, 55 * u, 1.0

    def frame(self, t):
        img = self.bg.copy()
        cx, cy, s, k = self.lay(t)
        rot = self.bob(t)
        r = math.radians(rot)

        def at(dx, dy):
            dx, dy = dx * s, dy * s
            return cx + dx * math.cos(r) - dy * math.sin(r), cy + dx * math.sin(r) + dy * math.cos(r)
        blit(img, self.sh, cx, cy + (A.BH / 2 + 20) * s, sx=s, sy=s)
        self.headline(img, t)
        blit(img, self.board, cx, cy, rot=rot, sx=s, sy=s)
        pdx, pdy = A.PX - A.BW / 2, A.PY - A.BH / 2
        blit(img, self.new, *at(pdx, pdy), rot=rot, sx=s, sy=s)
        sa = sstep(T["star"], T["star"] + 0.12, t) * (1 - sstep(T["reset"][0], T["reset"][0] + 0.15, t))
        if sa > 0:
            u = sstep(T["star"], T["star"] + 0.3, t)
            sc = lerp(2.2, 1.0, ease_out_back(u, 2.0))
            blit(img, self.star, *at(pdx + 205, pdy - 150), rot=rot + lerp(-60, 12, u), sx=s * sc, sy=s * sc, alpha=sa)
        pp = self.page_pose(t)
        if pp is not None:
            dx, dy, pr, psy = pp
            px, py = at(pdx + dx, pdy + dy)
            if dx or dy:
                blit(img, self.pshadow, px + 14 * s, py + 22 * s, rot=rot + pr, sx=s, sy=s * psy)
            blit(img, self.old, px, py, rot=rot + pr, sx=s, sy=s * psy)
        self.confetti(img, t, cy - 120 * s)
        self.words(img, t)
        return img

    def confetti(self, img, t, top):
        p = t - T["conf"]
        if p <= 0 or p > 1.9:
            return
        fade = 1 - sstep(1.2, 1.9, p)
        for c in self.cf:
            q = p - c["dl"]
            if q <= 0:
                continue
            x = 540 + c["x"] * 0.6 + c["vx"] * q
            y = top + c["vy"] * q + 1500 * q * q
            blit(img, self.conf[c["k"]], x, y, rot=c["r0"] + c["vr"] * q, sx=c["sc"],
                 sy=c["sc"] * abs(math.cos(q * 6 + c["r0"])) + 0.15, alpha=fade)

    def headline(self, img, t):
        a = 1 - sstep(T["l1"] - 0.2, T["l1"], t) * (1 - sstep(*T["reset"], t))
        if a <= 0:
            return
        text(img, "Your 2027 resolution", "bold", 64, NAVY, 540, 370, a=a)
        text(img, "in Italian?", "serif_it", 130, EMPH, 540, 500, a=a, wght=640, shadow=(3, 5, 3, 0.08))

    def words(self, img, t):
        fo = 1 - sstep(T["reset"][0] - 0.25, T["reset"][0] + 0.05, t)
        out = 1 - sstep(T["key"] - 0.2, T["key"] + 0.1, t)
        a1 = sstep(T["l1"], T["l1"] + 0.25, t) * out
        a2 = sstep(T["l2"], T["l2"] + 0.25, t) * out
        ae = sstep(T["en"], T["en"] + 0.3, t) * out
        if a1 > 0:
            text(img, "Quest\u2019anno", "serif_it", 128, EMPH, 540, 360 + 14 * (1 - a1), a=a1, wght=640,
                 shadow=(3, 5, 3, 0.08))
        if a2 > 0:
            text(img, "imparo l\u2019italiano!", "serif_it", 104, NAVY, 540, 500 + 14 * (1 - a2), a=a2, wght=640,
                 shadow=(3, 5, 3, 0.06))
        if ae > 0:
            text(img, "= This year I\u2019m learning Italian!", "semi", 48, GREY, 540, 610, a=ae)
        kk = sstep(T["key"], T["key"] + 0.35, t) * (1 - sstep(T["cta"] - 0.25, T["cta"], t))
        if kk > 0:
            text(img, "= This year I\u2019m learning Italian!", "bold", 46, NAVY, 540, 320, a=kk)
            for i, (it, en, pr) in enumerate(ROWS):
                y = 430 + i * 165
                ai = sstep(T["key"] + 0.15 + i * 0.35, T["key"] + 0.45 + i * 0.35, t) * kk
                if ai <= 0:
                    continue
                d = 14 * (1 - ai)
                hot = sstep(T["rows"][i], T["rows"][i] + 0.1, t) * (1 - sstep(T["rows"][i + 1], T["rows"][i + 1] + 0.1, t))
                sc = 1 + 0.06 * hot
                f = font("serif_it", 86, 640)
                g = font("semi", 48)
                wi, wg = f.getlength(it), g.getlength("  = " + en)
                x = 540 - (wi + wg) / 2
                text(img, it, "serif_it", 86, EMPH, x + wi / 2, y + d, a=ai, wght=640, sx=sc, sy=sc)
                text(img, "  = " + en, "semi", 48, NAVY, x + wi + wg / 2, y + 6 + d, a=ai)
                pk = sstep(T["rows"][i] - 0.05, T["rows"][i] + 0.2, t) * kk
                if pk > 0:
                    ws = [font(fk, 46).getlength(q) for q, fk in pr]
                    tot = sum(ws)
                    xx = 540 - tot / 2
                    for (q, fk), wq in zip(pr, ws):
                        text(img, q, fk, 46, EMPH if fk == "black" else (90, 88, 118), xx + wq / 2, y + 74, a=pk)
                        xx += wq
                    u = sstep(T["rows"][i], T["rows"][i + 1], t)
                    comp(img, np.ones((5, max(2, int(tot * u))), np.float32), GOLD, 540 - tot / 2, y + 104, pk)
        ck = sstep(T["cta"], T["cta"] + 0.35, t) * fo
        if ck > 0:
            yb = 560 + 14 * (1 - ck)
            text(img, "Send this to your future", "semi", 56, NAVY, 540, yb, a=ck)
            text(img, "Italy travel buddy.", "bold", 56, NAVY, 540, yb + 70, a=ck)
            f = font("bold", 56)
            ul = sstep(T["cta"] + 0.3, T["cta"] + 0.8, t)
            if ul > 0:
                bar = np.ones((5, max(2, int(f.getlength("travel buddy") * ul))), np.float32)
                comp(img, bar, EMPH, 540 - f.getlength("Italy travel buddy.") / 2 + f.getlength("Italy "), yb + 106, ck)


# -------------------------------------------------------------------------------------------- sound
def tear(d=0.45, seed=9):
    n = int(d * SR)
    tt = np.arange(n) / SR
    x = S.noise_burst(n, seed, 900, 9000) * (0.4 + 0.6 * (np.random.default_rng(seed).random(n) > 0.6))
    return (x * np.minimum(1, tt / 0.01) * np.exp(-tt * 5) * 0.7).astype(np.float32)


def sound():
    import music
    ev = [(rustle(0.35, 2) * 0.8, 0.02, 0.35), (tear(), T["tear"][0] + 0.15, 0.6), (pop(), T["conf"], 0.5),
          (sum(bell(f, 2.0, 0.1) for f in (523.25, 659.25, 783.99)) * 0.3, T["conf"] + 0.02, 0.35),
          (bell(1568.0, 1.0) * 0.5, T["star"] + 0.25, 0.25), (thud(5, 140) * 0.3, T["star"] + 0.28, 0.25),
          (sum(bell(f, 2.0, 0.1) for f in (587.33, 739.99, 880.0)) * 0.25, T["key"], 0.3),
          (sum(bell(f, 2.2, 0.1) for f in (392.0, 523.25, 659.25)) * 0.3, T["cta"], 0.35),
          (rustle(0.5, 7) * 0.7, T["reset"][0], 0.3), (thud(6, 110) * 0.4, T["reset"][1] - 0.05, 0.3)]
    for i, f0 in enumerate((1046.5, 1174.66, 1318.5)):
        ev.append((bell(f0, 0.6) * 0.4, T["rows"][i], 0.15))
    voices = [(clip("IBI-W06-028.wav"), T["c1"]),
              (S.load_wav(os.path.join(AUD, "r_n1.wav")), T["n1"]),
              (S.load_wav(os.path.join(AUD, "r_n2.wav")), T["n2"]),
              (clip("IBI-W06-028.wav"), T["c1b"]),
              (S.load_wav(os.path.join(AUD, "cta.wav")), T["n3"])]
    mus = music.score(T["end"] + 1, mood="piazza", seed=29).astype(np.float32)
    mus = mus / (np.abs(mus).max() + 1e-6)
    return voices, ev, mus, [(T["c1"] - 0.1, T["c1b"] + 2.0, 0.5)]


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
    mp4 = os.path.join(out, "propositi_v1.mp4")
    S.encode(film.frame, T["end"], mp4, wav)
    I, tp = S.loudness(mp4)
    print(json.dumps({"lufs": I, "true_peak": tp, "probe": S.probe(mp4)}))


if __name__ == "__main__":
    main()
