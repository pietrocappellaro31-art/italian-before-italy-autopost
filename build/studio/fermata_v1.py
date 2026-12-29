"""BUS STOP OR TICKET? (Italian Before Italy, 29 Dec 2026). Getting around quiz (bus and taxi review).
A blue FERMATA sign on its pole spins in the first half second, flashing its back face: a bus ticket. Pietro asks "Dove
si compra il biglietto?" and the sign flips into the BIGLIETTO; he asks "Dov'è la fermata?" and it flips back to the
stop. Then both questions side by side (where is it / where do you buy it), the key words with their pronunciation,
the travel-buddy ending, and the loop (the ticket slides back behind the sign, which recentres to the opening frame).
python3 fermata_v1.py OUT_DIR [--stills t1,t2,...]   (audio work files in $IBI_AUD, outside the repo)"""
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
import stop_art as A
import xmas_art as X
from natale_v3 import bell, pop, thud
from cappello_v1 import boing, whoosh
from quanto_v1 import _split
from pesce_v1 import clip

AUD = os.environ.get("IBI_AUD", "/home/claude/work/aud")
T = dict(spin=(0.04, 0.75), n1=0.1, ct=2.3, l1a=2.4, l1b=3.35, f1=(3.45, 3.75), m1=3.9, k1=4.4, out1=5.55, cs=5.6,
         l2=5.7, f2=(6.4, 6.7), m2=6.8, tin=(7.9, 8.3), n2=8.0, cta=10.6, n3=10.62, reset=(13.1, 13.55), end=13.7)
SIGN_A = (540, 1085, 1.12)
SIGN_B = (320, 1110, 0.8)
TICK_B = (765, 1185, 0.6, -8)
GREY = (96, 96, 120)
POLE_LEN = 180


class Film:
    def __init__(self):
        self.sign = A.sign()
        self.tick = A.ticket()
        self.pole = A.pole(POLE_LEN)
        self.sh = X.halftone_shadow(560, 90)
        bg = S.paper(H, W, 33, IVORY, 5)
        self.bg = np.clip(bg * S.vignette(H, W, 0.1), 0, 255)

    def phase(self, t):
        """Flip angle of the panel in turns (0 = FERMATA facing, 0.5 = BIGLIETTO facing)."""
        a, b = T["spin"]
        if t < b:
            u = sstep(a, b, t)
            return 2.0 * (1 - (1 - u) ** 2)                     # two quick turns, easing out
        ph = 0.0
        ph += 0.5 * ease_out_back(sstep(*T["f1"], t), 1.3)
        ph += 0.5 * ease_out_back(sstep(*T["f2"], t), 1.3)
        return ph

    def layout(self, t):
        k = sstep(*T["tin"], t) * (1 - sstep(*T["reset"], t))
        x = lerp(SIGN_A[0], SIGN_B[0], k)
        y = lerp(SIGN_A[1], SIGN_B[1], k)
        s = lerp(SIGN_A[2], SIGN_B[2], k)
        return x, y, s, k

    # ------------------------------------------------------------------ drawing
    def frame(self, t):
        img = self.bg.copy()
        x, y, s, k = self.layout(t)
        sway = 1.8 * math.sin(t * 1.7)
        # the separate ticket (table state): slides out from behind the sign to the right
        tk = ease_out_back(sstep(T["tin"][0] + 0.15, T["tin"][1] + 0.25, t), 1.4) * (1 - sstep(*T["reset"], t))
        if tk > 0:
            tx, ty, ts, tr = TICK_B
            blit(img, self.sh, lerp(x, tx, tk), 1330, sx=0.65 * tk, sy=0.8)
            bob = 8 * math.sin(t * 2.4)
            blit(img, self.tick, lerp(x, tx, tk), lerp(y, ty, tk) + bob, rot=tr * tk + 2 * math.sin(t * 1.9),
                 sx=lerp(s * 0.8, ts, tk), sy=lerp(s * 0.8, ts, tk))
        # pole, shadow, panel
        top = y + 200 * s
        blit(img, self.sh, x, top + POLE_LEN * s - 10, sx=0.7 * s, sy=0.8)
        blit(img, self.pole, x, top + POLE_LEN * s / 2 - 10, sx=s, sy=s)
        ph = self.phase(t)
        c = math.cos(ph * 2 * math.pi)
        face = self.sign if c >= 0 else self.tick
        hop = 0.0
        for t0 in (T["f1"][0], T["f2"][0]):
            if t0 < t < t0 + 0.35:
                v = (t - t0) / 0.35
                hop = -40 * 4 * v * (1 - v)
        blit(img, face, x, y + hop * s, rot=sway, sx=s * max(0.02, abs(c)), sy=s)
        self.headline(img, t, k)
        self.lines(img, t)
        self.table(img, t)
        self.cta(img, t)
        return img

    def headline(self, img, t, k):
        sh = sstep(2.2, 2.5, t) * (1 - sstep(*T["reset"], t))
        out = 1 - sstep(T["tin"][0] - 0.3, T["tin"][0], t) * (1 - sstep(*T["reset"], t))
        y, sc = lerp(380, 300, sh), lerp(1.0, 0.62, sh)
        text(img, "Bus stop, or ticket?", "serif_it", 108, EMPH, 540, y, sx=sc, sy=sc, wght=640,
             shadow=(3, 5, 3, 0.08), a=out)
        la = sstep(0.5, 0.8, t) * (1 - sstep(2.1, 2.3, t))
        text(img, "Two questions. Listen.", "bold", 56, NAVY, 540, 500, a=la)

    def chip(self, img, parts, y, a, cx=540, px=40):
        from negozio_v1 import _rr
        f = [font(k, px) for _, k in parts]
        ws = [fo.getlength(q) for (q, _), fo in zip(parts, f)]
        w = int(sum(ws) + 50)
        comp(img, _rr(64, w, 32), NAVY, cx - w / 2, y - 32, a)
        x = cx - sum(ws) / 2
        for (q, k), wq in zip(parts, ws):
            text(img, q, k, px, (255, 214, 120) if k == "black" else (255, 255, 255), x + wq / 2, y, a=a)
            x += wq

    def lines(self, img, t):
        # question 1: where do you buy the ticket?
        a = sstep(T["l1a"] - 0.05, T["l1a"] + 0.2, t) * (1 - sstep(T["out1"] - 0.2, T["out1"], t))
        if a > 0:
            _split(img, [("Dove si ", NAVY), ("compra", EMPH)], "serif_it", 104, 540, 470, a, 620)
            b = sstep(T["l1b"] - 0.05, T["l1b"] + 0.15, t) * a
            _split(img, [("il ", NAVY), ("biglietto", EMPH), ("?", NAVY)], "serif_it", 104, 540, 585, b, 620)
            m = sstep(T["m1"], T["m1"] + 0.25, t) * a
            _split(img, [("= Where do you ", GREY), ("buy", EMPH), (" the ", GREY), ("ticket", EMPH), ("?", GREY)],
                   "semi", 48, 540, 690, m)
            c = sstep(T["k1"], T["k1"] + 0.25, t) * a
            self.chip(img, [("KOHM", "black"), ("-prah = buy", "bold")], 785, c, cx=275)
            self.chip(img, [("bee-", "bold"), ("LYEHT", "black"), ("-toh = ticket", "bold")], 785, c, cx=745)
        # question 2: where's the bus stop?
        a = sstep(T["l2"] - 0.05, T["l2"] + 0.2, t) * (1 - sstep(T["tin"][0] - 0.2, T["tin"][0], t))
        if a > 0:
            _split(img, [("Dov\u2019\u00e8 la ", NAVY), ("fermata", EMPH), ("?", NAVY)], "serif_it", 104, 540, 540, a, 620)
            m = sstep(T["m2"], T["m2"] + 0.25, t) * a
            _split(img, [("= Where\u2019s the ", GREY), ("bus stop", EMPH), ("?", GREY)], "semi", 48, 540, 652, m)
            self.chip(img, [("fehr-", "bold"), ("MAH", "black"), ("-tah = stop", "bold")], 760, m)

    def table(self, img, t):
        a = sstep(*T["tin"], t) * (1 - sstep(T["cta"] - 0.25, T["cta"], t))
        if a <= 0:
            return
        y0 = 400 + 10 * (1 - a)
        text(img, "Where is it?", "bold", 46, GREY, 540, y0 - 70, a=a)
        _split(img, [("Dov\u2019\u00e8 la ", NAVY), ("fermata", EMPH), ("?", NAVY)], "serif_it", 76, 540, y0 + 10, a, 620)
        a2 = sstep(T["n2"] + 1.0, T["n2"] + 1.3, t) * a
        text(img, "Where do you buy it?", "bold", 46, GREY, 540, y0 + 150, a=a2)
        _split(img, [("Dove si ", NAVY), ("compra", EMPH), (" il ", NAVY), ("biglietto", EMPH), ("?", NAVY)], "serif_it",
               72, 540, y0 + 230, a2, 620)

    def cta(self, img, t):
        ck = sstep(T["cta"], T["cta"] + 0.35, t) * (1 - sstep(T["reset"][0] - 0.25, T["reset"][0] + 0.05, t))
        if ck <= 0:
            return
        yb = 560 + 14 * (1 - ck)
        text(img, "Send this to your future", "semi", 58, NAVY, 540, yb, a=ck)
        text(img, "Italy travel buddy.", "bold", 58, NAVY, 540, yb + 72, a=ck)
        f = font("bold", 58)
        ul = sstep(T["cta"] + 0.3, T["cta"] + 0.8, t)
        if ul > 0:
            bar = np.ones((5, max(2, int(f.getlength("travel buddy") * ul))), np.float32)
            comp(img, bar, EMPH, 540 - f.getlength("Italy travel buddy.") / 2 + f.getlength("Italy "), yb + 110, ck)


# -------------------------------------------------------------------------------------------- sound
def flipsnd(seed):
    return (whoosh(0.22, seed) * 0.8).astype(np.float32)


def sound():
    import music
    ev = [(whoosh(0.35, 2), T["spin"][0], 0.35), (whoosh(0.3, 3), T["spin"][0] + 0.3, 0.3),
          (thud(3, 120) * 0.5, T["spin"][1], 0.35),
          (flipsnd(4), T["f1"][0], 0.35), (thud(2, 100) * 0.5, T["f1"][0] + 0.35, 0.35),
          (bell(1046.5, 1.0) * 0.5, T["f1"][1], 0.2),
          (flipsnd(5), T["f2"][0], 0.35), (thud(4, 100) * 0.5, T["f2"][0] + 0.35, 0.35),
          (bell(880.0, 1.0) * 0.5, T["f2"][1], 0.2),
          (sum(bell(f, 2.0, 0.1) for f in (523.25, 659.25, 783.99)) * 0.3, T["tin"][0], 0.3),
          (pop(), T["tin"][0] + 0.3, 0.3),
          (sum(bell(f, 2.2, 0.1) for f in (392.0, 523.25, 659.25)) * 0.3, T["cta"], 0.35),
          (whoosh(0.45, 8), T["reset"][0], 0.3), (thud(5, 95) * 0.4, T["reset"][1], 0.3)]
    voices = [(S.load_wav(os.path.join(AUD, "bus_n1.wav")), T["n1"]),
              (clip("IBI-W06-034.wav"), T["ct"]),
              (clip("IBI-W06-033.wav"), T["cs"]),
              (S.load_wav(os.path.join(AUD, "bus_n2.wav")), T["n2"]),
              (S.load_wav(os.path.join(AUD, "cta.wav")), T["n3"])]
    mus = music.score(T["end"] + 1, mood="lofi", seed=33).astype(np.float32)
    mus = mus / (np.abs(mus).max() + 1e-6)
    return voices, ev, mus, [(T["ct"] - 0.1, T["cta"], 0.5)]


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
    mp4 = os.path.join(out, "fermata_v1.mp4")
    S.encode(film.frame, T["end"], mp4, wav)
    I, tp = S.loudness(mp4)
    print(json.dumps({"lufs": I, "true_peak": tp, "probe": S.probe(mp4)}))


if __name__ == "__main__":
    main()
