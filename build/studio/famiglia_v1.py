"""QUESTO O QUESTA? (Italian Before Italy, 25 Dec 2026). Introducing your family: him or her? Listen to the ending.
A gilded oval picture frame swings on its nail; its mat reads "padre". Pietro says "Questo è mio padre."; the frame
spins to "madre" and the sentence on screen changes letter by letter (the o's fall out, the a's drop in, p becomes m)
as Pietro says "Questa è mia madre.". Then the rule (questo, mio for him; questa, mia for her), the pronunciation,
the travel-buddy ending, and the loop back to the opening frame.
python3 famiglia_v1.py OUT_DIR [--stills t1,t2,...]   (audio work files in $IBI_AUD, outside the repo)"""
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
import frame_art as F
from natale_v3 import bell, rustle, thud

AUD = os.environ.get("IBI_AUD", "/home/claude/work/aud")
T = dict(n1=0.15, kick=0.02, shrink=(2.0, 2.5), c1=2.3, flip=3.75, morph=(3.8, 4.35), c2=4.1, sent_out=(5.95, 6.2),
         n2=6.3, r1=6.3, r2=8.05, cta=9.45, n3=9.5, reset=(12.1, 12.6), end=12.8)
SA, SB = "Questo è mio padre.", "Questa è mia madre."
EA, EB = "This is my father.", "This is my mother."
CHANGED = [i for i in range(len(SA)) if SA[i] != SB[i]]
NAIL = (540, 742)
FW, FH = 560, 700


class Film:
    def __init__(self):
        self.fA = F.oval_frame("padre", set())
        self.fB = F.oval_frame("madre", {0})
        self.eye = F.screw_eye()
        self.nail = F.nail()
        self.sh = F.frame_shadow(FW, FH)
        bg = S.paper(H, W, 33, IVORY, 5)
        self.bg = np.clip(bg * S.vignette(H, W, 0.1), 0, 255)
        f = font("serif_it", 92, 580)
        self.xa = [540 - f.getlength(SA) / 2 + f.getlength(SA[:i]) for i in range(len(SA))]
        self.xb = [540 - f.getlength(SB) / 2 + f.getlength(SB[:i]) for i in range(len(SB))]
        self.wa = [f.getlength(SA[:i + 1]) - f.getlength(SA[:i]) for i in range(len(SA))]
        self.wb = [f.getlength(SB[:i + 1]) - f.getlength(SB[:i]) for i in range(len(SB))]

    # ------------------------------------------------------------------ frame state
    def face(self, t):
        """0 = padre, 1 = madre; returns (u in 0..1 of the current spin, which face, horizontal squash)."""
        spins = [(T["flip"], 1), (T["r1"], 0), (T["r2"], 1), (T["reset"][0], 0)]
        prev, cur, u = 0, 0, 1.0
        for t0, target in spins:
            if t >= t0:
                u = sstep(t0, t0 + 0.4, t)
                prev, cur = cur, target
        show = cur if u >= 0.5 else prev
        return show, abs(math.cos(u * math.pi)) * 0.96 + 0.04

    def swing(self, t):
        a = 0.0
        for t0, amp in [(T["kick"], 7), (T["flip"], 5), (T["r1"], 4), (T["r2"], 4), (T["reset"][0], 4)]:
            if t > t0:
                u = t - t0
                a += amp * math.exp(-u * 2.2) * math.sin(u * 6.5)
        return a

    # ------------------------------------------------------------------ drawing
    def frame(self, t):
        img = self.bg.copy()
        self.headline(img, t)
        rot = self.swing(t)
        r = math.radians(rot)
        s = 1.0
        L = 398                                              # nail -> frame centre
        cx, cy = NAIL[0] - math.sin(r) * L, NAIL[1] + math.cos(r) * L
        show, fsx = self.face(t)
        blit(img, self.sh, cx + 24, cy + 30, rot=rot, sx=s * (0.6 + 0.4 * fsx), sy=s)
        # wire from the nail to the two screw eyes
        eyes = []
        for side in (-1, 1):
            ex, ey = side * 150 * fsx, -FH / 2 + 70
            eyes.append((cx + ex * math.cos(r) - ey * math.sin(r), cy + ex * math.sin(r) + ey * math.cos(r)))
        m = np.zeros((H, W), np.uint8)
        for ex, ey in eyes:
            cv2.line(m, (int(NAIL[0] * 4), int(NAIL[1] * 4)), (int(ex * 4), int(ey * 4)), 255, 12, cv2.LINE_AA, 2)
        mf = m.astype(np.float32)[..., None] / 255 * 0.9
        img[:] = img * (1 - mf) + np.array((120, 104, 84), np.float32) * mf
        blit(img, self.fB if show else self.fA, cx, cy, rot=rot, sx=s * fsx, sy=s)
        for ex, ey in eyes:
            blit(img, self.eye, ex, ey)
        blit(img, self.nail, *NAIL)
        self.sentence(img, t)
        self.rule(img, t)
        self.cta(img, t)
        return img

    def headline(self, img, t):
        k = sstep(*T["shrink"], t) * (1 - sstep(*T["reset"], t))
        y, sc = lerp(360, 300, k), lerp(1.0, 0.7, k)
        text(img, "Questo or questa?", "serif_it", 116, EMPH, 540, y, sx=sc, sy=sc, wght=640, shadow=(3, 5, 3, 0.08))
        text(img, "Him or her? Listen to the ending.", "bold", 50, NAVY, 540, y + 102, a=1 - k)

    def sentence(self, t_img, t=None):
        img, t = t_img, t
        a = sstep(T["c1"] - 0.1, T["c1"] + 0.2, t) * (1 - sstep(*T["sent_out"], t))
        if a <= 0:
            return
        m = sstep(*T["morph"], t)
        y = 520
        for i in range(len(SA)):
            x = lerp(self.xa[i] + self.wa[i] / 2, self.xb[i] + self.wb[i] / 2, m)
            if i not in CHANGED:
                text(img, SA[i], "serif_it", 92, NAVY, x, y, a=a, wght=580)
                continue
            j = CHANGED.index(i)
            p = (t - T["morph"][0] - j * 0.08)
            if p < 0:
                text(img, SA[i], "serif_it", 92, EMPH, x, y, a=a, wght=580)
                continue
            # the old letter falls and spins away; the new one drops in with a little bounce
            fall = min(p, 0.6)
            text(img, SA[i], "serif_it", 92, EMPH, x + 30 * fall, y + 900 * fall * fall, a=a * (1 - sstep(0.25, 0.55, p)),
                 rot=120 * fall, wght=580)
            q = ease_out_back(min(1.0, max(0.0, (p - 0.12) / 0.35)), 2.0)
            if p > 0.12:
                text(img, SB[i], "serif_it", 92, EMPH, x, lerp(y - 150, y, q), a=a * min(1.0, (p - 0.12) / 0.12), wght=580)
        ea = a * (1 - sstep(T["morph"][0] - 0.1, T["morph"][0] + 0.1, t))
        eb = a * sstep(T["morph"][1] - 0.1, T["morph"][1] + 0.15, t)
        text(img, EA, "semi", 44, (96, 96, 120), 540, y + 88, a=ea)
        text(img, EB, "semi", 44, (96, 96, 120), 540, y + 88, a=eb)

    def coloured(self, img, parts, px, y, a):
        """parts: [(string, colour, kind)] laid out centred on one line."""
        fs = [font(k, px, 580 if k == "serif_it" else None) for _, _, k in parts]
        ws = [f.getlength(s) for (s, _, _), f in zip(parts, fs)]
        x = 540 - sum(ws) / 2
        for (s, c, k), wq in zip(parts, ws):
            text(img, s, k, px, c, x + wq / 2, y, a=a, wght=580 if k == "serif_it" else None)
            x += wq

    def rule(self, img, t):
        out = 1 - sstep(T["cta"] - 0.25, T["cta"], t)
        a1 = sstep(T["r1"], T["r1"] + 0.3, t) * out
        a2 = sstep(T["r2"], T["r2"] + 0.3, t) * out
        G = (96, 96, 120)
        if a1 > 0:
            self.coloured(img, [("quest", NAVY, "serif_it"), ("o", EMPH, "serif_it"), (", mi", NAVY, "serif_it"),
                                ("o", EMPH, "serif_it"), ("   for him", G, "semi")], 84, 470 + 12 * (1 - a1), a1)
            self.coloured(img, [("KWEH", EMPH, "black"), ("-stoh", G, "semi")], 46, 540, a1)
        if a2 > 0:
            self.coloured(img, [("quest", NAVY, "serif_it"), ("a", EMPH, "serif_it"), (", mi", NAVY, "serif_it"),
                                ("a", EMPH, "serif_it"), ("   for her", G, "semi")], 84, 615 + 12 * (1 - a2), a2)
            self.coloured(img, [("KWEH", EMPH, "black"), ("-stah", G, "semi")], 46, 686, a2)

    def cta(self, img, t):
        ck = sstep(T["cta"], T["cta"] + 0.35, t) * (1 - sstep(T["reset"][0] - 0.25, T["reset"][0] + 0.05, t))
        if ck <= 0:
            return
        yb = 540 + 14 * (1 - ck)
        text(img, "Send this to your future", "semi", 50, NAVY, 540, yb, a=ck)
        text(img, "Italy travel buddy.", "bold", 50, NAVY, 540, yb + 62, a=ck)
        f = font("bold", 50)
        ul = sstep(T["cta"] + 0.3, T["cta"] + 0.8, t)
        if ul > 0:
            bar = np.ones((5, max(2, int(f.getlength("travel buddy") * ul))), np.float32)
            comp(img, bar, EMPH, 540 - f.getlength("Italy travel buddy.") / 2 + f.getlength("Italy "), yb + 94, ck)


# -------------------------------------------------------------------------------------------- sound
def tick(seed):
    n = int(0.08 * SR)
    return (S.noise_burst(n, seed, 2000, 9000) * S.env(n, 0.001, 0.01, 60) * 0.7).astype(np.float32)


def sound():
    import music
    ev = [(thud(5, 120) * 0.25, T["kick"] + 0.05, 0.25), (rustle(0.3, 3) * 0.6, T["flip"], 0.35),
          (rustle(0.3, 5) * 0.5, T["r1"], 0.3), (rustle(0.3, 7) * 0.5, T["r2"], 0.3),
          (rustle(0.3, 8) * 0.5, T["reset"][0], 0.3),
          (bell(1046.5, 1.0) * 0.5, T["c1"] - 0.08, 0.2),
          (sum(bell(f, 2.0, 0.1) for f in (523.25, 659.25, 783.99)) * 0.3, T["r1"] + 0.05, 0.3),
          (sum(bell(f, 2.2, 0.1) for f in (392.0, 523.25, 659.25)) * 0.3, T["cta"], 0.35)]
    for j in range(len(CHANGED)):
        ev.append((tick(10 + j), T["morph"][0] + j * 0.08 + 0.4, 0.4))
        ev.append((bell([1318.5, 1568.0, 1760.0][j], 0.7) * 0.5, T["morph"][0] + j * 0.08 + 0.3, 0.2))
    voices = [(S.load_wav(os.path.join(AUD, "fam_n1.wav")), T["n1"]),
              (S.load_wav(os.path.join(AUD, "IBI-W06-013.wav")), T["c1"]),
              (S.load_wav(os.path.join(AUD, "IBI-W06-014.wav")), T["c2"]),
              (S.load_wav(os.path.join(AUD, "fam_n2.wav")), T["n2"]),
              (S.load_wav(os.path.join(AUD, "cta.wav")), T["n3"])]
    mus = music.score(T["end"] + 1, mood="piano2", seed=40).astype(np.float32)
    mus = mus / (np.abs(mus).max() + 1e-6)
    return voices, ev, mus, [(T["c1"] - 0.1, T["c2"] + 2.0, 0.5)]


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
    mp4 = os.path.join(out, "famiglia_v1.mp4")
    S.encode(film.frame, T["end"], mp4, wav)
    I, tp = S.loudness(mp4)
    print(json.dumps({"lufs": I, "true_peak": tp, "probe": S.probe(mp4)}))


if __name__ == "__main__":
    main()
