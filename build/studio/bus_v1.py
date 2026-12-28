"""QUESTO AUTOBUS VA IN CENTRO? (Italian Before Italy, 28 Dec 2026). Taking the bus: is this your bus?
A big red city bus, front view. It beeps, flashes its lights and wipes its windshield in the first half second while
its amber destination display blinks "? ? ?". Pietro asks "Questo autobus va in centro?" and on "centro" the display
rolls, row by row, to CENTRO. Then the meaning, the slow take with the pronunciation line by line, the travel-buddy
ending, and the loop (the display rolls back to "? ? ?" and the bus grows back to the opening frame).
python3 bus_v1.py OUT_DIR [--stills t1,t2,...]   (audio work files in $IBI_AUD, outside the repo)"""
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
import bus_art as A
import xmas_art as X
from natale_v3 import bell, thud
from piace_v1 import click
from cappello_v1 import whoosh
from quanto_v1 import _split

AUD = os.environ.get("IBI_AUD", "/home/claude/work/aud")
T = dict(beep=0.08, wipe=(0.1, 0.75), c1=0.3, shrink=(0.3, 0.8), l1=0.5, l2=2.05, roll=(2.5, 2.85), n1=3.2,
         mean=3.3, slow=6.0, p1=(6.33, 7.6), p2=(8.39, 9.34), cta=9.75, n3=9.8, reset=(12.45, 12.95),
         wipe2=(12.4, 13.0), end=13.1)
LAY = [(540, 1030, 1.0), (540, 1135, 0.8)]
GREY = (96, 96, 120)
Q = "? ? ?"


class Film:
    def __init__(self):
        self.body = A.body()
        self.wiper = A.wiper()
        self.glow = A.glow()
        self.sh = X.halftone_shadow(760, 110)
        bg = S.paper(H, W, 30, IVORY, 5)
        self.bg = np.clip(bg * S.vignette(H, W, 0.1), 0, 255)

    # ------------------------------------------------------------------ state
    def lay(self, t):
        k = sstep(*T["shrink"], t) * (1 - sstep(*T["reset"], t))
        (x0, y0, s0), (x1, y1, s1) = LAY
        return lerp(x0, x1, k), lerp(y0, y1, k), lerp(s0, s1, k), k

    def bob(self, t):
        """(dy, squash) after the beep, when CENTRO lands, and after the reset."""
        dy, sq = 0.0, 1.0
        for t0, amp in [(T["beep"], 14), (T["roll"][1], 9), (T["reset"][1] - 0.1, 8)]:
            if t > t0:
                u = t - t0
                k = math.exp(-u * 5.0) * math.sin(u * 15.0)
                dy += amp * k
                sq -= 0.012 * amp / 10 * k
        dy += 0.9 * math.sin(t * 2 * math.pi * 6)            # the engine idling
        return dy, sq

    def roll(self, t):
        """0 = "? ? ?", 1 = CENTRO."""
        return sstep(*T["roll"], t) * (1 - sstep(T["reset"][0], T["reset"][0] + 0.35, t))

    def lights(self, t):
        a = 0.0
        for t0, d in [(T["beep"], 0.17), (T["beep"] + 0.24, 0.17), (T["roll"][1], 0.3)]:
            if t0 < t < t0 + d:
                a = max(a, math.sin((t - t0) / d * math.pi))
        return a

    def wipe(self, t):
        for a, b in (T["wipe"], T["wipe2"]):
            if a < t < b:
                return 78 - 100 * math.sin((t - a) / (b - a) * math.pi)
        return 78.0

    # ------------------------------------------------------------------ drawing
    def frame(self, t):
        img = self.bg.copy()
        cx, cy, s, k = self.lay(t)
        dy, sq = self.bob(t)
        blit(img, self.sh, cx, cy + (A.BH / 2 - 20) * s, sx=s * (1 + 0.02 * dy / 14), sy=s)
        self.headline(img, t, k)
        by = cy + dy * s + (A.BH / 2) * s * (1 - sq)            # squash about the wheels
        blit(img, self.body, cx, by, sx=s / sq ** 0.5, sy=s * sq)

        def at(px, py):
            return cx + (px - A.BW / 2) * s / sq ** 0.5, by + (py - A.BH / 2) * s * sq
        r = self.roll(t)
        blink = 1.0 if r > 0 else (0.55 + 0.45 * (math.sin(t * 9) > -0.3))
        disp = A.display(Q, "CENTRO", r, bright=blink)
        blit(img, disp, *at((A.DISP[0] + A.DISP[2]) / 2, (A.DISP[1] + A.DISP[3]) / 2), sx=s, sy=s * sq)
        blit(img, self.wiper, *at(*A.PIVOT), rot=self.wipe(t), sx=s, sy=s)
        la = self.lights(t)
        if la > 0:
            for lx, ly in A.LIGHTS:
                blit(img, self.glow, *at(lx, ly), sx=s * 0.8, sy=s * 0.8, alpha=la)
        self.words(img, t, k)
        return img

    def headline(self, img, t, k):
        y, sc = lerp(360, 300, k), lerp(1.0, 0.6, k)
        out = 1 - sstep(T["cta"] - 0.3, T["cta"], t) * (1 - sstep(*T["reset"], t))
        text(img, "Is this your bus?", "serif_it", 120, EMPH, 540, y, sx=sc, sy=sc, wght=640,
             shadow=(3, 5, 3, 0.08), a=out)
        text(img, "Ask before you get on.", "bold", 54, NAVY, 540, 476,
             a=1 - sstep(0.3, 0.5, t) * (1 - sstep(T["reset"][0] + 0.2, T["reset"][1], t)))

    def words(self, img, t, k):
        fo = 1 - sstep(T["cta"] - 0.3, T["cta"], t)
        a1 = sstep(T["l1"], T["l1"] + 0.25, t) * fo
        a2 = sstep(T["l2"], T["l2"] + 0.25, t) * fo
        red = sstep(T["roll"][0], T["roll"][1], t)
        cen = tuple(np.array(NAVY, np.float32) * (1 - red) + np.array(EMPH, np.float32) * red)
        if a1 > 0:
            text(img, "Questo autobus", "serif_it", 104, NAVY, 540, 410 + 12 * (1 - a1), a=a1, wght=620)
        if a2 > 0:
            _split(img, [("va in ", NAVY), ("centro", cen), ("?", NAVY)], "serif_it", 104, 540, 522 + 12 * (1 - a2),
                   a2, 620)
        fw = font("serif_it", 104, 620)
        for (a, b), y, s_ in ((T["p1"], 410, "Questo autobus"), (T["p2"], 522, "va in centro?")):
            sw = sstep(a, b, t) * fo
            if sw > 0:
                L = fw.getlength(s_)
                comp(img, np.ones((6, max(2, int(L * sw))), np.float32), GOLD, 540 - L / 2, y + 66, sw ** 0.2 * fo)
        ma = sstep(T["mean"], T["mean"] + 0.35, t) * fo
        if ma > 0:
            _split(img, [("= Does this bus go to the ", GREY), ("city centre", EMPH), ("?", GREY)], "semi", 44, 540,
                   628, ma)
        for (a, b), y, parts in ((T["p1"], 712, [("KWEH", "black"), ("-stoh  ", "semi"), ("OW", "black"),
                                                  ("-toh-boos", "semi")]),
                                  (T["p2"], 778, [("vah  een  ", "semi"), ("CHEN", "black"), ("-troh", "semi")])):
            pa = sstep(a - 0.15, a + 0.15, t) * fo
            if pa > 0:
                ws = [font(fk, 54).getlength(q) for q, fk in parts]
                x = 540 - sum(ws) / 2
                for (q, fk), wq in zip(parts, ws):
                    text(img, q, fk, 54, EMPH if fk == "black" else (90, 88, 118), x + wq / 2, y + 10 * (1 - pa), a=pa)
                    x += wq
        ck = sstep(T["cta"], T["cta"] + 0.35, t) * (1 - sstep(T["reset"][0] - 0.25, T["reset"][0] + 0.05, t))
        if ck > 0:
            yb = 520 + 14 * (1 - ck)
            text(img, "Send this to your future", "semi", 58, NAVY, 540, yb, a=ck)
            text(img, "Italy travel buddy.", "bold", 58, NAVY, 540, yb + 72, a=ck)
            f = font("bold", 58)
            ul = sstep(T["cta"] + 0.3, T["cta"] + 0.8, t)
            if ul > 0:
                bar = np.ones((5, max(2, int(f.getlength("travel buddy") * ul))), np.float32)
                comp(img, bar, EMPH, 540 - f.getlength("Italy travel buddy.") / 2 + f.getlength("Italy "), yb + 110, ck)


# -------------------------------------------------------------------------------------------- sound
def horn(d=0.16):
    n = int(d * SR)
    tt = np.arange(n) / SR
    x = sum(np.tanh(3 * np.sin(2 * math.pi * f * tt)) for f in (370.0, 466.2)) * 0.3
    e = np.minimum(1, tt / 0.01) * np.minimum(1, (d - tt) / 0.03)
    return (x * e).astype(np.float32)


def clip(name, peak=0.7):
    x = S.load_wav(os.path.join(AUD, name))
    return x / (np.abs(x).max() + 1e-6) * peak


def sound():
    import music
    ev = [(horn(), T["beep"], 0.35), (horn(), T["beep"] + 0.24, 0.35), (whoosh(0.6, 9), T["wipe"][0], 0.25),
          (thud(5, 100) * 0.4, T["beep"] + 0.05, 0.25),
          (bell(1318.5, 1.0) * 0.5, T["roll"][1], 0.25),
          (sum(bell(f, 2.0, 0.1) for f in (523.25, 659.25, 783.99)) * 0.3, T["roll"][1] + 0.03, 0.3),
          (sum(bell(f, 2.0, 0.1) for f in (587.33, 739.99, 880.0)) * 0.25, T["slow"] - 0.05, 0.25),
          (sum(bell(f, 2.2, 0.1) for f in (392.0, 523.25, 659.25)) * 0.3, T["cta"], 0.35),
          (whoosh(0.6, 11), T["wipe2"][0], 0.22)]
    for i in range(10):                                       # the display rows ticking over, and back
        ev.append((click(30 + i) * 0.7, T["roll"][0] + (T["roll"][1] - T["roll"][0]) * i / 9, 0.3))
        ev.append((click(60 + i) * 0.5, T["reset"][0] + 0.35 * i / 9, 0.25))
    voices = [(clip("IBI-W06-032.wav"), T["c1"]),
              (S.load_wav(os.path.join(AUD, "bus_n1.wav")), T["n1"]),
              (clip("IBI-W06-032-slow.wav"), T["slow"]),
              (S.load_wav(os.path.join(AUD, "cta.wav")), T["n3"])]
    mus = music.score(T["end"] + 1, mood="lofi", seed=29).astype(np.float32)
    mus = mus / (np.abs(mus).max() + 1e-6)
    return voices, ev, mus, [(T["c1"] - 0.1, T["p2"][1] + 0.4, 0.5)]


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
    mp4 = os.path.join(out, "bus_v1.mp4")
    S.encode(film.frame, T["end"], mp4, wav)
    I, tp = S.loudness(mp4)
    print(json.dumps({"lufs": I, "true_peak": tp, "probe": S.probe(mp4)}))


if __name__ == "__main__":
    main()
