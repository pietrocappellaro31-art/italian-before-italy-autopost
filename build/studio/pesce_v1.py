"""PESCE O PESCHE? (Italian Before Italy, 29 Dec 2026). Pronunciation lab: SC (sh) and SCH (sk).
A plump fish flips on the page in the first half second. Pietro says "pesce" (a fish); an H drops into the word, the
fish vanishes in a puff and three peaches pop out as Pietro says "pesche" (peaches). Then both words side by side with
their pronunciation and the rule (SC + E = sh, SCH = sk), the useful line "Scusi, dov'è l'uscita?" with its two SC
sounds, the travel-buddy ending, and the loop (the peaches puff away and the fish swims back to the opening frame).
python3 pesce_v1.py OUT_DIR [--stills t1,t2,...]   (audio work files in $IBI_AUD, outside the repo)"""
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
import fishpeach_art as F
import xmas_art as X
from natale_v3 import bell, pop, thud
from cappello_v1 import boing, whoosh
from quanto_v1 import _split

AUD = os.environ.get("IBI_AUD", "/home/claude/work/aud")
T = dict(hop=0.06, n1=0.12, c1=2.0, w1=2.1, drop=(3.05, 3.3), c2=3.05, swap=3.28, pk=[3.32, 3.45, 3.58],
         shrink=(4.35, 4.8), n2=4.45, tin=(4.5, 4.8), line=7.0, cline=7.0, cta=10.3, n3=10.32, reset=(12.85, 13.35),
         end=13.5)
FISH_A = (520, 1170, 1.38)
FISH_B = (310, 1240, 0.74)
PEACH_A = [(-210, 40, 1.05, False), (210, 50, 1.05, True), (0, -30, 1.12, False)]
PEACH_B = (770, 1250, 0.62)
GREY = (96, 96, 120)
SH = (36, 112, 84)


class Film:
    def __init__(self):
        self.fish = F.fish()
        self.pch = [F.peach(260, 7), F.peach(260, 9, flip=True), F.peach(260, 11)]
        self.sh = X.halftone_shadow(760, 110)
        bg = S.paper(H, W, 29, IVORY, 5)
        self.bg = np.clip(bg * S.vignette(H, W, 0.1), 0, 255)

    # ------------------------------------------------------------------ state
    def fish_state(self, t):
        """(x, y, scale, rot, alpha) of the fish."""
        x, y, s = FISH_A
        rot, a = 0.0, 1.0
        # opening flip: a hop with a wiggle
        if T["hop"] < t < T["hop"] + 0.5:
            u = (t - T["hop"]) / 0.5
            y -= 120 * 4 * u * (1 - u)
            rot = -14 * math.sin(u * math.pi * 2)
        if t > T["hop"] + 0.5:
            v = t - T["hop"] - 0.5
            rot += 4 * math.exp(-v * 5) * math.sin(v * 20)
        rot += 1.5 * math.sin(t * 2.2)                                  # gentle breathing
        if T["swap"] - 0.05 < t < T["shrink"][0]:
            a = 1 - sstep(T["swap"] - 0.05, T["swap"] + 0.08, t)
            s *= 1 - 0.3 * sstep(T["swap"] - 0.05, T["swap"] + 0.08, t)
        if t >= T["shrink"][0]:
            k = ease_out_back(sstep(T["shrink"][0] + 0.1, T["shrink"][1] + 0.1, t), 1.5)
            r = sstep(*T["reset"], t)
            bx, by, bs = FISH_B
            x, y, s = lerp(bx, FISH_A[0], r), lerp(by, FISH_A[1], r), lerp(bs * k, FISH_A[2], r)
            a = 1.0 if k > 0 else 0.0
        return x, y, s, rot, a

    def peach_state(self, i, t):
        """list of (x, y, scale, alpha) for peach i."""
        p0 = T["pk"][i]
        if t < p0:
            return None
        dx, dy, sc, _ = PEACH_A[i]
        up = ease_out_back(min(1.0, (t - p0) / 0.3), 2.0)
        x, y, s = FISH_A[0] + 20 + dx, FISH_A[1] + dy, sc * up
        if t >= T["shrink"][0]:
            k = sstep(*T["shrink"], t)
            bx, by, bs = PEACH_B
            tx, ty = bx + (dx * 0.62), by + dy * 0.62
            x, y, s = lerp(x, tx, k), lerp(y, ty, k), lerp(s, sc * bs, k)
        r0 = T["reset"][0] + 0.05 * i
        gone = sstep(r0, r0 + 0.16, t)
        if gone >= 1:
            return None
        bob = 6 * math.sin(t * 3 + i * 2)
        return x, y + bob, s * (1 - gone), 1.0

    # ------------------------------------------------------------------ drawing
    def frame(self, t):
        img = self.bg.copy()
        fx, fy, fs, frot, fa = self.fish_state(t)
        k = sstep(*T["shrink"], t) * (1 - sstep(*T["reset"], t))
        # shadows: one under the fish (centre in A, left in B) and one under the peaches in B
        blit(img, self.sh, lerp(540, 300, k), lerp(1330, 1340, k), sx=lerp(1.15, 0.6, k), sy=lerp(1.1, 0.8, k))
        if k > 0:
            blit(img, self.sh, 790, 1345, sx=0.62 * k, sy=0.8)
        if fa > 0 and fs > 0.01:
            blit(img, self.fish, fx, fy, rot=frot, sx=fs, sy=fs, alpha=fa)
        for i in (0, 1, 2):
            st = self.peach_state(i, t)
            if st and st[2] > 0.01:
                blit(img, self.pch[i], st[0], st[1], sx=st[2], sy=st[2])
        # the swap puff (and the reset puff)
        for t0, cx, cy, R in ((T["swap"] - 0.04, FISH_A[0], FISH_A[1], 330), (T["reset"][0], 790, 1240, 200)):
            u = (t - t0) / 0.45
            if 0 < u < 1:
                blit(img, F.poof(u, R), cx, cy)
        self.headline(img, t, k)
        self.word(img, t)
        self.table(img, t)
        self.line(img, t)
        self.cta(img, t)
        return img

    def headline(self, img, t, k):
        out = 1 - sstep(T["line"] - 0.3, T["line"], t) * (1 - sstep(*T["reset"], t))
        y, sc = lerp(360, 300, k), lerp(1.0, 0.66, k)
        text(img, "A fish, or peaches?", "serif_it", 104, EMPH, 540, y, sx=sc, sy=sc, wght=640,
             shadow=(3, 5, 3, 0.08), a=out)
        la = sstep(0.5, 0.8, t) * (1 - sstep(T["w1"] - 0.2, T["w1"], t))
        text(img, "One letter. Listen.", "bold", 56, NAVY, 540, 480, a=la)

    def letters(self, img, word, cols, y, px, a, xs=None, skip=()):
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
            text(img, ch, "serif_it", px, cols.get(i, NAVY), xs[i] if xs else pos[i], y, a=a, wght=620)
        return pos

    def pron(self, img, parts, y, a, px=56, cx=540):
        norm = [(q, fk) if isinstance(fk, tuple) else (q, (fk, EMPH if fk == "black" else GREY)) for q, fk in parts]
        ws = [font(fk, px).getlength(q) for q, (fk, _) in norm]
        x = cx - sum(ws) / 2
        for (q, (fk, col)), wq in zip(norm, ws):
            text(img, q, fk, px, col, x + wq / 2, y, a=a)
            x += wq

    def pill(self, img, label, col, y, a, cx=540, px=40):
        f = font("bold", px)
        w = int(f.getlength(label) + 50)
        from negozio_v1 import _rr
        comp(img, _rr(64, w, 32), col, cx - w / 2, y - 32, a)
        text(img, label, "bold", px, (255, 255, 255), cx, y, a=a)

    def word(self, img, t):
        a = sstep(T["w1"] - 0.1, T["w1"] + 0.12, t) * (1 - sstep(T["tin"][0] - 0.15, T["tin"][0], t))
        if a <= 0:
            return
        y, px = 600, 170
        fa = font("serif_it", px, 620)
        wa, wb = "pesce", "pesche"
        pa = self.letters(img, wa, {}, y, px, 0, skip=range(5))
        pb = self.letters(img, wb, {}, y, px, 0, skip=range(6))
        m = sstep(T["drop"][0], T["drop"][0] + 0.18, t)
        after = t > T["drop"][1]
        for i, ch in enumerate(wa):
            j = i if i <= 3 else i + 1
            col = NAVY
            if i in (2, 3):
                col = EMPH if after else SH
            text(img, ch, "serif_it", px, col, lerp(pa[i], pb[j], m), y, a=a, wght=620)
        u = (t - T["drop"][0]) / (T["drop"][1] - T["drop"][0])
        if u > 0:
            if u < 1:
                yh = y - 150 * (1 - u * u)
            else:
                v = t - T["drop"][1]
                yh = y - 22 * math.exp(-v * 8) * abs(math.sin(v * 16))
            text(img, "h", "serif_it", px, EMPH, pb[4], yh, a=a * min(1.0, u * 2.5), wght=620)
        g1 = a * sstep(T["w1"] + 0.2, T["w1"] + 0.45, t) * (1 - sstep(T["drop"][0] - 0.05, T["drop"][0] + 0.08, t))
        g2 = a * sstep(T["drop"][1] + 0.05, T["drop"][1] + 0.3, t)
        self.pron(img, [("PEH-", ("black", SH)), ("sheh", ("semi", SH)), ("   = a fish", "semi")], 750, g1)
        self.pill(img, "SC + E sounds like SH", SH, 850, g1)
        self.pron(img, [("PEH-", "black"), ("skeh", ("semi", EMPH)), ("   = peaches", "semi")], 750, g2)
        self.pill(img, "SCH sounds like SK", EMPH, 850, g2)

    def table(self, img, t):
        a = sstep(*T["tin"], t) * (1 - sstep(T["line"] - 0.25, T["line"], t))
        if a <= 0:
            return
        f = font("serif_it", 110, 620)
        for word, cx, red, col, pr, gl, y in (("pesce", 300, (2, 3), SH, "PEH-sheh", "a fish", 520),
                                              ("pesche", 790, (2, 3, 4), EMPH, "PEH-skeh", "peaches", 520)):
            x = cx - f.getlength(word) / 2
            for i, ch in enumerate(word):
                wq = f.getlength(word[:i + 1]) - f.getlength(word[:i])
                text(img, ch, "serif_it", 110, col if i in red else NAVY, x + wq / 2, y, a=a, wght=620)
                x += wq
            text(img, pr, "black", 50, col, cx, y + 96, a=a)
            text(img, "= " + gl, "semi", 46, GREY, cx, y + 160, a=a)
        text(img, "vs", "serif_it", 70, GREY, 545, 530, a=a, wght=500)
        r = sstep(T["n2"] + 0.4, T["n2"] + 0.7, t) * a
        self.pill(img, "SC + E = SH", SH, 820, r, cx=300)
        self.pill(img, "SCH + E = SK", EMPH, 820, r, cx=790)

    def line(self, img, t):
        a = sstep(T["line"], T["line"] + 0.25, t) * (1 - sstep(T["cta"] - 0.25, T["cta"], t))
        if a <= 0:
            return
        y = 470 + 10 * (1 - a)
        _split(img, [("Sc", EMPH), ("usi, dov\u2019\u00e8", NAVY)], "serif_it", 104, 540, y, a, 620)
        a2 = sstep(T["cline"] + 0.95, T["cline"] + 1.15, t) * a
        _split(img, [("l\u2019u", NAVY), ("sc", SH), ("ita?", NAVY)], "serif_it", 104, 540, y + 118, a2, 620)
        a3 = sstep(T["cline"] + 0.4, T["cline"] + 0.7, t) * a
        _split(img, [("= Excuse me, where\u2019s the ", GREY), ("exit", NAVY), ("?", GREY)], "semi", 48, 540, y + 236, a3)
        a4 = sstep(T["cline"] + 1.6, T["cline"] + 1.9, t) * a
        self.pill(img, "sc + u = SK", EMPH, 820, a4, cx=330)
        self.pill(img, "sc + i = SH", SH, 820, a4, cx=750)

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
def clip(name, peak=0.7):
    x = S.load_wav(os.path.join(AUD, name))
    return x / (np.abs(x).max() + 1e-6) * peak


def sound():
    import music
    ev = [(boing(0.5), T["hop"], 0.4), (thud(3, 100) * 0.5, T["hop"] + 0.5, 0.35),
          (bell(1046.5, 1.0) * 0.5, T["w1"] - 0.05, 0.2),
          (whoosh(0.3, 4), T["drop"][0] - 0.05, 0.3), (thud(2, 90) * 0.6, T["drop"][1], 0.45),
          (whoosh(0.4, 6), T["swap"] - 0.04, 0.35),
          (sum(bell(f, 2.0, 0.1) for f in (523.25, 659.25, 783.99)) * 0.3, T["tin"][0], 0.3),
          (sum(bell(f, 2.0, 0.1) for f in (587.33, 739.99, 880.0)) * 0.25, T["line"] - 0.05, 0.25),
          (sum(bell(f, 2.2, 0.1) for f in (392.0, 523.25, 659.25)) * 0.3, T["cta"], 0.35),
          (whoosh(0.45, 8), T["reset"][0], 0.3), (thud(5, 95) * 0.4, T["reset"][1], 0.3)]
    for i, p in enumerate(T["pk"]):
        ev.append((pop(), p, 0.35))
        ev.append((pop() * 0.6, T["reset"][0] + 0.05 * i, 0.2))
    voices = [(S.load_wav(os.path.join(AUD, "pes_n1.wav")), T["n1"]),
              (clip("IBI-W05-044.wav"), T["c1"]),
              (clip("IBI-W05-045.wav"), T["c2"]),
              (S.load_wav(os.path.join(AUD, "pes_n2.wav")), T["n2"]),
              (clip("IBI-W05-048.wav"), T["cline"]),
              (S.load_wav(os.path.join(AUD, "cta.wav")), T["n3"])]
    mus = music.score(T["end"] + 1, mood="pop", seed=29).astype(np.float32)
    mus = mus / (np.abs(mus).max() + 1e-6)
    return voices, ev, mus, [(T["c1"] - 0.1, T["cta"], 0.5)]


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
    mp4 = os.path.join(out, "pesce_v1.mp4")
    S.encode(film.frame, T["end"], mp4, wav)
    I, tp = S.loudness(mp4)
    print(json.dumps({"lufs": I, "true_peak": tp, "probe": S.probe(mp4)}))


if __name__ == "__main__":
    main()
