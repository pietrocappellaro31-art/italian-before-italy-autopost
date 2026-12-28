"""SPAGHETTI: HARD G OR SOFT G? (Italian Before Italy, 28 Dec 2026). Pronunciation lab: G and GH.
A steaming plate of spaghetti hops in the first half second. Pietro says "spaghetti" as an H drops into the gap and
the GH turns red (hard G); he says "funghi" and sliced mushrooms pop onto the pasta one by one. The rule: the H keeps
the G hard; "gelato" shows the soft G (like J). Then the order: "Spaghetti ai funghi, per favore.", the travel-buddy
ending, and the loop (the mushrooms pop off and the plate grows back to the opening frame).
python3 gh_v1.py OUT_DIR [--stills t1,t2,...]   (audio work files in $IBI_AUD, outside the repo)"""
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
import pasta_art as P
import peperoni_art as PA
from natale_v3 import bell, pop, thud
from cappello_v1 import boing, whoosh
from quanto_v1 import _split

AUD = os.environ.get("IBI_AUD", "/home/claude/work/aud")
T = dict(hop=0.08, n1=0.15, shrink=(2.2, 2.6), csp=2.45, drop=(2.62, 2.9), cfu=4.15, swap=4.1,
         pops=[4.35, 4.5, 4.65, 4.8, 4.95], n2=5.2, rules=5.2, cge=6.85, gon=7.0, cse=8.15, s1=8.3, s2=10.4,
         cta=11.4, n3=11.45, reset=(14.0, 14.45), end=14.6)
LAY = [(540, 1080, 1.1), (540, 1180, 0.85)]
MUSH = [(-95, -85, -20), (85, -55, 25), (5, 95, 5), (-150, 55, -40), (140, 85, 50)]
GREY = (96, 96, 120)
SOFT = (40, 110, 70)


class Film:
    def __init__(self):
        self.plate, self.psh = PA.plate(330, 1.0)
        self.nest = P.nest()
        self.mush = P.mushroom(190)
        bg = S.paper(H, W, 31, IVORY, 5)
        self.bg = np.clip(bg * S.vignette(H, W, 0.1), 0, 255)

    def lay(self, t):
        k = sstep(*T["shrink"], t) * (1 - sstep(*T["reset"], t))
        (x0, y0, s0), (x1, y1, s1) = LAY
        return lerp(x0, x1, k), lerp(y0, y1, k), lerp(s0, s1, k), k

    def hop(self, t):
        dy, sq = 0.0, 1.0
        if T["hop"] < t < T["hop"] + 0.42:
            u = (t - T["hop"]) / 0.42
            dy = -70 * 4 * u * (1 - u)
        for t0, amp in [(T["hop"] + 0.42, 0.05), (T["drop"][1], 0.025), (T["s1"] + 0.05, 0.02),
                        (T["reset"][1], 0.03)]:
            if t > t0:
                v = t - t0
                sq -= amp * math.exp(-v * 6) * math.sin(v * 18)
        return dy, sq

    def mscale(self, i, t):
        a = T["pops"][i]
        if t < a:
            return 0.0
        up = ease_out_back(min(1.0, (t - a) / 0.28), 2.0)
        r0 = T["reset"][0] + 0.06 * i
        down = 1 - sstep(r0, r0 + 0.18, t)
        return up * down

    # ------------------------------------------------------------------ drawing
    def frame(self, t):
        img = self.bg.copy()
        cx, cy, s, k = self.lay(t)
        dy, sq = self.hop(t)
        blit(img, self.psh, cx, cy, sx=s, sy=s)
        y = cy + dy * s
        blit(img, self.plate, cx, y, sx=s / sq ** 0.5, sy=s * sq)
        blit(img, self.nest, cx, y, sx=s / sq ** 0.5, sy=s * sq, rot=2 * math.sin(t * 0.8))
        for i, (mx, my, mr) in enumerate(MUSH):
            m = self.mscale(i, t)
            if m > 0:
                blit(img, self.mush, cx + mx * s, y + my * s * sq, rot=mr, sx=s * m, sy=s * m)
        puff = 1 + 0.6 * math.exp(-max(0.0, t - T["hop"]) * 3) if t > T["hop"] else 1.0
        blit(img, P.steam(t), cx, y - 260 * s, sx=s * puff ** 0.5, sy=0.8 * s * puff ** 0.5, alpha=0.8)
        self.headline(img, t, k)
        self.words(img, t)
        return img

    def headline(self, img, t, k):
        out = 1 - sstep(T["cta"] - 0.3, T["cta"], t) * (1 - sstep(*T["reset"], t))
        text(img, "Spaghetti:", "bold", 62, NAVY, 540, 330, a=(1 - k) * out)
        y, sc = lerp(440, 305, k), lerp(1.0, 0.62, k)
        text(img, "hard G or soft G?", "serif_it", 116, EMPH, 540, y, sx=sc, sy=sc, wght=640,
             shadow=(3, 5, 3, 0.08), a=out)

    def letters(self, img, word, red, y, px, a, xs=None, skip=()):
        f = font("serif_it", px, 620)
        x = 540 - f.getlength(word) / 2
        pos = []
        for i, ch in enumerate(word):
            wq = f.getlength(word[:i + 1]) - f.getlength(word[:i])
            pos.append(x + wq / 2)
            x += wq
        for i, ch in enumerate(word):
            if i in skip:
                continue
            px_ = xs[i] if xs is not None else pos[i]
            text(img, ch, "serif_it", px, red.get(i, NAVY), px_, y, a=a, wght=620)
        return pos

    def pron(self, img, parts, y, a, px=56):
        ws = [font(fk, px).getlength(q) for q, fk in parts]
        x = 540 - sum(ws) / 2
        for (q, fk), wq in zip(parts, ws):
            text(img, q, fk, px, EMPH if fk == "black" else (90, 88, 118), x + wq / 2, y, a=a)
            x += wq

    def pill(self, img, label, col, y, a):
        f = font("bold", 40)
        w = int(f.getlength(label) + 50)
        from negozio_v1 import _rr
        comp(img, _rr(64, w, 32), col, 540 - w / 2, y - 32, a)
        text(img, label, "bold", 40, (255, 255, 255), 540, y, a=a)

    def words(self, img, t):
        # 1) spaghetti, the H drops in
        a = sstep(T["csp"] - 0.1, T["csp"] + 0.15, t) * (1 - sstep(T["swap"], T["swap"] + 0.15, t))
        if a > 0:
            word = "spaghetti"
            pos = self.letters(img, word, {3: EMPH, 4: EMPH}, 560, 150, 0, skip=range(9))
            for i, ch in enumerate(word):
                if i == 4:
                    continue
                text(img, ch, "serif_it", 150, EMPH if i == 3 and t > T["drop"][1] else NAVY, pos[i], 560, a=a,
                     wght=620)
            u = (t - T["drop"][0]) / (T["drop"][1] - T["drop"][0])
            if u > 0:
                yh = 560 - 150 * (1 - min(1.0, u) ** 2) if u < 1 else 560 - 18 * math.exp(-(t - T["drop"][1]) * 8) * \
                    abs(math.sin((t - T["drop"][1]) * 16))
                text(img, "h", "serif_it", 150, EMPH, pos[4], yh, a=a * min(1.0, u * 4), wght=620)
            pa = sstep(T["drop"][1] + 0.1, T["drop"][1] + 0.4, t) * a
            self.pron(img, [("spah-", "semi"), ("GET", "black"), ("-tee", "semi")], 700, pa)
            self.pill(img, "GH = hard G, like in \u201cgo\u201d", EMPH, 800, pa)
        # 2) funghi, the mushrooms pop
        b = sstep(T["swap"] + 0.05, T["swap"] + 0.2, t) * (1 - sstep(T["rules"] - 0.15, T["rules"], t))
        if b > 0:
            self.letters(img, "funghi", {3: EMPH, 4: EMPH}, 560, 150, b)
            self.pron(img, [("FOON", "black"), ("-ghee", "semi"), ("   = mushrooms", "semi")], 700, b)
            self.pill(img, "GH = hard G, like in \u201cgo\u201d", EMPH, 800, b)
        # 3) the rule, then gelato (soft)
        c = sstep(T["rules"], T["rules"] + 0.25, t) * (1 - sstep(T["cse"] - 0.15, T["cse"], t))
        if c > 0:
            f = font("serif_it", 92, 620)
            w1, w2 = f.getlength("spaghetti"), f.getlength("funghi")
            gapx = 70
            x1 = 540 - (w1 + gapx + w2) / 2
            for word, x0 in (("spaghetti", x1), ("funghi", x1 + w1 + gapx)):
                xx = x0
                for i, ch in enumerate(word):
                    wq = f.getlength(word[:i + 1]) - f.getlength(word[:i])
                    red = (word == "spaghetti" and i in (3, 4)) or (word == "funghi" and i in (3, 4))
                    text(img, ch, "serif_it", 92, EMPH if red else NAVY, xx + wq / 2, 450, a=c, wght=620)
                    xx += wq
            text(img, "\u00b7", "black", 70, GREY, x1 + w1 + gapx / 2, 450, a=c)
            self.pill(img, "GH = hard G", EMPH, 545, c)
            g = sstep(T["gon"] - 0.25, T["gon"], t) * c
            if g > 0:
                self.letters(img, "gelato", {0: SOFT}, 660, 92, g)
                self.pron(img, [("jeh-", "semi"), ("LAH", "black"), ("-toh", "semi"), ("   = ice cream", "semi")],
                          748, g, 50)
                self.pill(img, "G + E = soft, like J", SOFT, 828, g)
        # 4) the order
        d = sstep(T["s1"], T["s1"] + 0.25, t) * (1 - sstep(T["cta"] - 0.3, T["cta"], t))
        if d > 0:
            _split(img, [("Spa", NAVY), ("gh", EMPH), ("etti ai fun", NAVY), ("gh", EMPH), ("i,", NAVY)], "serif_it",
                   96, 540, 470 + 10 * (1 - d), d, 620)
            d2 = sstep(T["s2"] - 0.1, T["s2"] + 0.15, t) * d
            text(img, "per favore.", "serif_it", 96, NAVY, 540, 580 + 10 * (1 - d2), a=d2, wght=620)
            dm = sstep(T["s1"] + 0.5, T["s1"] + 0.8, t) * d
            _split(img, [("= Spaghetti with ", GREY), ("mushrooms", EMPH), (", please.", GREY)], "semi", 46, 540,
                   690, dm)
        ck = sstep(T["cta"], T["cta"] + 0.35, t) * (1 - sstep(T["reset"][0] - 0.25, T["reset"][0] + 0.05, t))
        if ck > 0:
            yb = 540 + 14 * (1 - ck)
            text(img, "Send this to your future", "semi", 58, NAVY, 540, yb, a=ck)
            text(img, "Italy travel buddy.", "bold", 58, NAVY, 540, yb + 72, a=ck)
            f = font("bold", 58)
            ul = sstep(T["cta"] + 0.3, T["cta"] + 0.8, t)
            if ul > 0:
                bar = np.ones((5, max(2, int(f.getlength("travel buddy") * ul))), np.float32)
                comp(img, bar, EMPH, 540 - f.getlength("Italy travel buddy.") / 2 + f.getlength("Italy "), yb + 110, ck)


# -------------------------------------------------------------------------------------------- sound
def clip(name, peak=0.7):
    x = S.load_wav(os.path.join(AUD, name))
    return x / (np.abs(x).max() + 1e-6) * peak


def sound():
    import music
    ev = [(boing(0.5), T["hop"], 0.4), (thud(3, 100) * 0.5, T["hop"] + 0.42, 0.35),
          (whoosh(0.3, 4), T["drop"][0] - 0.05, 0.3), (thud(2, 90) * 0.6, T["drop"][1], 0.45),
          (bell(1046.5, 1.0) * 0.5, T["drop"][1] + 0.02, 0.2),
          (sum(bell(f, 2.0, 0.1) for f in (523.25, 659.25, 783.99)) * 0.3, T["rules"], 0.3),
          (sum(bell(f, 2.0, 0.1) for f in (587.33, 739.99, 880.0)) * 0.25, T["s1"] - 0.05, 0.25),
          (sum(bell(f, 2.2, 0.1) for f in (392.0, 523.25, 659.25)) * 0.3, T["cta"], 0.35),
          (whoosh(0.45, 8), T["reset"][0], 0.3)]
    for i, p in enumerate(T["pops"]):
        ev.append((pop(), p, 0.35))
        ev.append((pop() * 0.6, T["reset"][0] + 0.06 * i, 0.2))
    voices = [(S.load_wav(os.path.join(AUD, "gh_n1.wav")), T["n1"]),
              (clip("IBI-W05-016.wav"), T["csp"]),
              (clip("IBI-W05-018.wav"), T["cfu"]),
              (S.load_wav(os.path.join(AUD, "gh_n2.wav")), T["n2"]),
              (clip("IBI-W05-015.wav"), T["cge"]),
              (clip("IBI-W05-019.wav"), T["cse"]),
              (S.load_wav(os.path.join(AUD, "cta.wav")), T["n3"])]
    mus = music.score(T["end"] + 1, mood="bounce", seed=30).astype(np.float32)
    mus = mus / (np.abs(mus).max() + 1e-6)
    return voices, ev, mus, [(T["csp"] - 0.1, T["cta"], 0.5)]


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
    mp4 = os.path.join(out, "gh_v1.mp4")
    S.encode(film.frame, T["end"], mp4, wav)
    I, tp = S.loudness(mp4)
    print(json.dumps({"lufs": I, "true_peak": tp, "probe": S.probe(mp4)}))


if __name__ == "__main__":
    main()
