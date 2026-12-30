"""BUON ANNO: ONE N OR TWO? (Italian Before Italy, 30 Dec 2026). Count down to midnight.
A red twin-bell alarm clock ticks at 11:59 under the word "an_o" with a gap. On Pietro's "Buon anno a tutti!" the
hands hit twelve, the bells ring, confetti flies and a red second N drops into the gap. Then the meaning and the held
double N, a rewind to 11:59 for "Manca un minuto a mezzanotte!" while the second hand races, the clock strikes again
on a second "Buon anno a tutti!", the travel-buddy ending, and the loop (hands back to 11:59:57).
python3 anno_v1.py OUT_DIR [--stills t1,t2,...]   (audio work files in $IBI_AUD, outside the repo)"""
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
import clock_art as A
import xmas_art as X
from natale_v3 import bell, pop, thud
from piace_v1 import click

AUD = os.environ.get("IBI_AUD", "/home/claude/work/aud")
T = dict(n1=0.12, c1=2.15, strike=2.55, n2=3.8, full=3.65, rew=(6.45, 6.9), n3=6.6, c2=8.3, c3=10.5, strike2=10.85,
         cta=12.15, n4=12.2, reset=(14.5, 14.9), end=15.0)
TICKS1 = [0.85, 1.7, T["strike"]]                              # 57 -> 58 -> 59 -> 12:00
TICKS2 = [6.9 + i * (T["strike2"] - 6.9) / 8 for i in range(1, 9)]   # 52 -> 60, faster while he says the line
LAY = [(540, 1090, 0.88), (540, 1152, 0.76)]
GREY = (96, 96, 120)
SOFF = (A.BW / 2 - A.CX, A.BH / 2 - A.CY)


class Film:
    def __init__(self):
        self.body = A.body()
        self.dial = A.dial()
        self.hh = A.hand(170, 30, tail=30)
        self.mh = A.hand(250, 22, tail=40)
        self.sh_ = A.hand(262, 8, tail=60, colour=EMPH, tip=True)
        self.cap = A.cap()
        self.bell = A.bell()
        self.ham = A.hammer()
        self.ring = A.ring_lines()
        self.glow = A.glow()
        self.shadow = X.halftone_shadow(720, 110)
        self.conf = X.confetti_sprites()
        rng = np.random.default_rng(30)
        self.cf = [dict(x=rng.uniform(-260, 260), vx=rng.uniform(-700, 700), vy=rng.uniform(-1500, -800),
                        r0=rng.uniform(0, 360), vr=rng.uniform(-700, 700), k=int(rng.integers(0, 5)),
                        sc=rng.uniform(0.9, 1.4), dl=rng.uniform(0, 0.1)) for _ in range(80)]
        bg = S.paper(H, W, 30, IVORY, 5)
        self.bg = np.clip(bg * S.vignette(H, W, 0.1), 0, 255)

    # ------------------------------------------------------------------ state
    def lay(self, t):
        k = sstep(T["n2"] - 0.2, T["n2"] + 0.3, t) * (1 - sstep(*T["reset"], t))
        (x0, y0, s0), (x1, y1, s1) = LAY
        return lerp(x0, x1, k), lerp(y0, y1, k), lerp(s0, s1, k)

    def secs(self, t):
        """Seconds past 11:59 (60 = midnight), with a small overshoot on each tick."""
        def ticked(ticks, start, t):
            s = start
            for i, t0 in enumerate(ticks):
                if t >= t0:
                    u = t - t0
                    s = start + i + 1 - 0.25 * math.exp(-u * 30) * math.cos(u * 60) * (u < 0.3)
            return s
        if t < T["rew"][0]:
            s = ticked(TICKS1, 57, t)
            if t >= T["strike"] + 1.0:                         # after midnight it keeps ticking
                s += math.floor(t - T["strike"])
            return s
        if t < T["rew"][1]:
            s0 = 60 + math.floor(T["rew"][0] - T["strike"])
            return lerp(s0, 52, sstep(*T["rew"], t))
        if t < T["reset"][0]:
            s = ticked(TICKS2, 52, t)
            if t >= T["strike2"] + 1.0:
                s += math.floor(t - T["strike2"])
            return s
        s0 = 60 + math.floor(T["reset"][0] - T["strike2"])
        return lerp(s0, 57, sstep(*T["reset"], t))

    def ringing(self, t):
        for t0 in (T["strike"], T["strike2"]):
            u = t - t0
            if 0 <= u < 1.3:
                return 1 - sstep(0.9, 1.3, u), u
        return 0.0, 0.0

    # ------------------------------------------------------------------ drawing
    def frame(self, t):
        img = self.bg.copy()
        cx, cy, s = self.lay(t)
        rk, ru = self.ringing(t)
        rot = rk * 4.5 * math.sin(ru * 55)
        jump = -18 * rk * abs(math.sin(ru * 27))
        if t < 0.5:                                           # the opening shudder: action in the first half second
            rot += 3.0 * math.sin(t * 40) * (1 - t / 0.5)
        r = math.radians(rot)
        floor = cy + (A.R_OUT + 135) * s
        cy += jump * s

        def at(dx, dy):
            dx, dy = dx * s, dy * s
            return cx + dx * math.cos(r) - dy * math.sin(r), cy + dx * math.sin(r) + dy * math.cos(r)
        blit(img, self.shadow, cx, floor, sx=s * (1 + jump / 300), sy=s)
        if rk > 0:
            gx, gy = at(0, 0)
            blit(img, self.glow, gx, gy, sx=s * 2.0, sy=s * 2.0, alpha=rk * 0.8)
        # bells and hammer behind the case
        for sg in (-1, 1):
            a = math.radians(-90 + sg * 40)
            bx, by = A.R_OUT * 1.02 * math.cos(a), A.R_OUT * 1.02 * math.sin(a)
            wob = rk * 7 * math.sin(ru * 70 + sg)
            blit(img, self.bell, *at(bx, by - 30), rot=rot + sg * 40 + wob, sx=s, sy=s)
            if rk > 0:
                lx, ly = at(bx + sg * 150, by - 110)
                blit(img, self.ring, lx, ly, rot=rot + (0 if sg > 0 else 180) - sg * 30, sx=s * (0.9 + 0.2 * math.sin(ru * 30)),
                     sy=s, alpha=rk)
        hx, hy = at(0, -A.R_OUT + 10)
        blit(img, self.ham, hx, hy - 40 * s, rot=rot + rk * 28 * math.sin(ru * 70), sx=s, sy=s)
        blit(img, self.body, *at(*SOFF), rot=rot, sx=s, sy=s)
        blit(img, self.dial, *at(*SOFF), rot=rot, sx=s, sy=s)
        sec = self.secs(t)
        mins = 59 + sec / 60                                  # minutes past 11:00
        hrs = 11 + mins / 60
        blit(img, self.hh, cx, cy, rot=rot + hrs * 30, sx=s, sy=s)
        blit(img, self.mh, cx, cy, rot=rot + mins * 6, sx=s, sy=s)
        blit(img, self.sh_, cx, cy, rot=rot + sec * 6, sx=s, sy=s)
        blit(img, self.cap, cx, cy, sx=s, sy=s)
        for t0 in (T["strike"], T["strike2"]):
            self.confetti(img, t - t0, cy - (A.R_OUT + 120) * s)
        self.headline(img, t)
        self.words(img, t)
        return img

    def confetti(self, img, p, top):
        if p <= 0 or p > 2.0:
            return
        fade = 1 - sstep(1.3, 2.0, p)
        for c in self.cf:
            q = p - c["dl"]
            if q <= 0:
                continue
            x = 540 + c["x"] * 0.5 + c["vx"] * q
            y = top + c["vy"] * q + 1400 * q * q
            blit(img, self.conf[c["k"]], x, y, rot=c["r0"] + c["vr"] * q, sx=c["sc"],
                 sy=c["sc"] * abs(math.cos(q * 6 + c["r0"])) + 0.15, alpha=fade)

    def headline(self, img, t):
        a = 1 - sstep(T["full"] - 0.25, T["full"], t) * (1 - sstep(T["reset"][0], T["reset"][1], t))
        if a <= 0:
            return
        text(img, "One N or two?", "serif_it", 124, EMPH, 540, 360, a=a, wght=640, shadow=(3, 5, 3, 0.08))
        # the puzzle word: "Buon an_o" with a gap that the red N drops into on the strike
        f = font("serif_it", 136, 600)
        word = "Buon anno"
        x0 = 540 - f.getlength(word) / 2
        xs = [x0 + f.getlength(word[:i]) + (f.getlength(word[:i + 1]) - f.getlength(word[:i])) / 2 for i in range(len(word))]
        y = 540
        drop = t - T["strike"] - 0.05
        back = sstep(*T["reset"], t)                          # the loop: the N lifts away again
        for i, ch in enumerate(word):
            if ch == " ":
                continue
            if i == 7:
                if drop <= 0 or back > 0:
                    gy = y + 52
                    dash = np.ones((7, 30), np.float32)
                    for k in range(2):
                        comp(img, dash, GOLD, xs[i] - 34 + k * 40, gy, a * (1 - min(1.0, max(0.0, drop) / 0.15)) if back == 0 else a * back)
                    if back > 0:
                        text(img, "n", "serif_it", 136, EMPH, xs[i], lerp(y, y - 260, back), a=a * (1 - back), wght=600)
                    continue
                q = ease_out_back(min(1.0, drop / 0.3), 2.2)
                text(img, "n", "serif_it", 136, EMPH, xs[i], lerp(y - 260, y, q), a=a * min(1.0, drop / 0.08), wght=600)
                continue
            text(img, ch, "serif_it", 136, EMPH if i == 6 else NAVY, xs[i], y, a=a, wght=600)
        hint = a * (1 - sstep(T["strike"], T["strike"] + 0.2, t)) if back == 0 else a * back
        text(img, "Listen.", "bold", 50, GREY, 540, 650, a=hint)

    def words(self, img, t):
        fo = 1 - sstep(T["reset"][0] - 0.25, T["reset"][0] + 0.05, t)
        # 1. the whole line, its meaning, the held double N
        k1 = sstep(T["full"], T["full"] + 0.3, t) * (1 - sstep(T["rew"][0] - 0.2, T["rew"][0] + 0.05, t))
        if k1 > 0:
            d = 14 * (1 - k1)
            _line(img, [("Buon a", NAVY), ("nn", EMPH), ("o a tutti!", NAVY)], "serif_it", 104, 540, 350 + d, k1, 620)
            text(img, "= Happy New Year, everyone!", "semi", 48, GREY, 540, 450, a=k1)
            pk = sstep(T["n2"] + 0.3, T["n2"] + 0.6, t) * k1
            parts = [("bwohn  ", "semi"), ("AHN", "black"), ("-noh", "semi")]
            ws = [font(fk, 66).getlength(q) for q, fk in parts]
            x = 540 - sum(ws) / 2
            x0 = x
            for (q, fk), wq in zip(parts, ws):
                text(img, q, fk, 66, EMPH if fk == "black" else (90, 88, 118), x + wq / 2, 565, a=pk)
                x += wq
            hold = sstep(T["n2"] + 1.4, T["n2"] + 2.4, t)
            if hold > 0:
                comp(img, np.ones((7, max(2, int((ws[1] + ws[2] * 0.4) * hold))), np.float32), GOLD, x0 + ws[0], 608, pk)
            mk = sstep(T["n2"] + 1.0, T["n2"] + 1.3, t) * k1
            _line(img, [("anno", EMPH), (" = year. Hold the double N.", NAVY)], "bold", 48, 540, 670, mk)
            nk = sstep(T["n2"] + 1.6, T["n2"] + 1.9, t) * k1
            text(img, "With one N, it's a very different word!", "semi", 38, GREY, 540, 740, a=nk)
        # 2. a minute before midnight
        k2 = sstep(T["n3"], T["n3"] + 0.3, t) * (1 - sstep(T["c3"] - 0.2, T["c3"] + 0.05, t))
        if k2 > 0:
            d = 14 * (1 - k2)
            text(img, "A minute before midnight:", "bold", 60, NAVY, 540, 335 + d, a=k2)
            lk = sstep(T["c2"] - 0.05, T["c2"] + 0.2, t) * k2
            text(img, "Manca un minuto", "serif_it", 100, EMPH, 540, 450, a=lk, wght=620, shadow=(3, 5, 3, 0.06))
            text(img, "a mezzanotte!", "serif_it", 100, EMPH, 540, 560, a=lk, wght=620, shadow=(3, 5, 3, 0.06))
            ek = sstep(T["c2"] + 1.0, T["c2"] + 1.3, t) * k2
            text(img, "= One minute to midnight!", "semi", 48, GREY, 540, 660, a=ek)
            pk = sstep(T["c2"] + 1.5, T["c2"] + 1.8, t) * k2
            parts = [("MAHN", "black"), ("-kah ... med-dzah-", "semi"), ("NOT", "black"), ("-teh", "semi")]
            ws = [font(fk, 44).getlength(q) for q, fk in parts]
            x = 540 - sum(ws) / 2
            for (q, fk), wq in zip(parts, ws):
                text(img, q, fk, 44, EMPH if fk == "black" else (90, 88, 118), x + wq / 2, 735, a=pk)
                x += wq
        # 3. midnight again
        k3 = sstep(T["c3"], T["c3"] + 0.25, t) * (1 - sstep(T["cta"] - 0.25, T["cta"], t))
        if k3 > 0:
            pop_ = 1 + 0.08 * math.sin(min(1.0, max(0.0, t - T["strike2"]) / 0.35) * math.pi)
            _line(img, [("Buon a", NAVY), ("nn", EMPH), ("o a tutti!", NAVY)], "serif_it", 108, 540, 430, k3, 620,
                  sc=pop_)
            text(img, "= Happy New Year, everyone!", "semi", 48, GREY, 540, 540, a=k3)
        ck = sstep(T["cta"], T["cta"] + 0.35, t) * fo
        if ck > 0:
            yb = 420 + 14 * (1 - ck)
            text(img, "Send this to your future", "semi", 58, NAVY, 540, yb, a=ck)
            text(img, "Italy travel buddy.", "bold", 58, NAVY, 540, yb + 74, a=ck)
            f = font("bold", 58)
            ul = sstep(T["cta"] + 0.3, T["cta"] + 0.8, t)
            if ul > 0:
                bar = np.ones((5, max(2, int(f.getlength("travel buddy") * ul))), np.float32)
                comp(img, bar, EMPH, 540 - f.getlength("Italy travel buddy.") / 2 + f.getlength("Italy "), yb + 112, ck)


def _line(img, parts, kind, px, cx, cy, a, wght=None, sc=1.0):
    """One centred line made of differently coloured runs (optionally scaled about the line centre)."""
    f = font(kind, px, wght)
    tot = f.getlength("".join(p for p, _ in parts))
    x = cx - tot / 2
    for p, col in parts:
        wq = f.getlength(p)
        mid = x + wq / 2
        text(img, p, kind, px, col, cx + (mid - cx) * sc, cy, a=a, wght=wght, sx=sc, sy=sc,
             shadow=(3, 5, 3, 0.06) if px > 80 else None)
        x += wq


# -------------------------------------------------------------------------------------------- sound
def clip(name, peak=0.7):
    x = S.load_wav(os.path.join(AUD, name))
    return x / (np.abs(x).max() + 1e-6) * peak


def ring(d=1.1, seed=0):
    """An alarm-clock ring: fast alternating strikes on two bells."""
    n = int(d * SR)
    out = np.zeros(n, np.float32)
    k = 0
    for i in range(int(d / 0.045)):
        b = bell(2093.0 if i % 2 else 1975.5, 0.35, 0.4) * (0.6 + 0.4 * (i % 2))
        place(out, b * 0.5, i * 0.045)
        k += 1
    tt = np.arange(n) / SR
    return (out * np.clip(1.2 - tt / d, 0, 1)).astype(np.float32)


def sound():
    import music
    ev = [(click(3) * 1.1, 0.02, 0.4)]
    for i, t0 in enumerate(TICKS1[:-1] + TICKS2[:-1]):
        ev.append((click(10 + i), t0, 0.4))
    for t0 in (T["strike"] + 1.0, T["strike"] + 2.0, T["strike2"] + 1.0):
        ev.append((click(40 + int(t0)) * 0.7, t0, 0.3))
    ev += [(ring(1.1), T["strike"], 0.32), (pop(), T["strike"] + 0.05, 0.5), (thud(2, 95) * 0.5, T["strike"] + 0.3, 0.3),
           (ring(1.1), T["strike2"], 0.32), (pop(), T["strike2"] + 0.05, 0.5),
           (sum(bell(f, 2.0, 0.1) for f in (523.25, 659.25, 783.99)) * 0.3, T["full"], 0.25),
           (sum(bell(f, 2.2, 0.1) for f in (392.0, 523.25, 659.25)) * 0.3, T["cta"], 0.35)]
    for i in range(12):                                       # the rewind and the loop reset: quick reverse ticks
        ev.append((click(70 + i) * 0.5, T["rew"][0] + (T["rew"][1] - T["rew"][0]) * i / 11, 0.25))
        ev.append((click(90 + i) * 0.4, T["reset"][0] + (T["reset"][1] - T["reset"][0]) * i / 11, 0.2))
    voices = [(S.load_wav(os.path.join(AUD, "cd_n1.wav")), T["n1"]),
              (clip("IBI-W06-054.wav"), T["c1"]),
              (S.load_wav(os.path.join(AUD, "cd_n2.wav")), T["n2"]),
              (S.load_wav(os.path.join(AUD, "cd_n3.wav")), T["n3"]),
              (clip("IBI-W06-052.wav"), T["c2"]),
              (clip("IBI-W06-054.wav"), T["c3"]),
              (S.load_wav(os.path.join(AUD, "cta.wav")), T["n4"])]
    mus = music.score(T["end"] + 1, mood="pop", seed=30).astype(np.float32)
    mus = mus / (np.abs(mus).max() + 1e-6)
    return voices, ev, mus, [(T["c1"] - 0.1, T["c3"] + 1.6, 0.5)]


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
    mp4 = os.path.join(out, "anno_v1.mp4")
    S.encode(film.frame, T["end"], mp4, wav)
    I, tp = S.loudness(mp4)
    print(json.dumps({"lufs": I, "true_peak": tp, "probe": S.probe(mp4)}))


if __name__ == "__main__":
    main()
