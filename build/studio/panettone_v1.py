"""SONO PIENO! (Italian Before Italy, 24 Dec 2026). Christmas lunch: how do you say you're full?
A panettone and a plate. A slice lands on the plate; the host offers panettone, you say "No, grazie, sono pieno!",
the host insists "Dai, solo un pezzettino!" and a second slice drops on top anyway. Then the key phrase, its
pronunciation and meaning, the travel-buddy ending and the loop. All Italian in Pietro's new 24 Dec takes.
python3 panettone_v1.py OUT_DIR [--stills t1,t2,...]"""
import json
import math
import os
import sys

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, "/home/claude/xmas")
sys.path.insert(0, "/home/claude/italian-before-italy-autopost/build")
from ibi_studio import *  # noqa: F401,F403
import ibi_studio as S
import pan_art as A
from natale_v3 import bell, rustle, thud

AUD = os.path.join(HERE, "aud")
T = dict(n1=0.15, s1=(0.35, 0.95), shrink=(2.55, 3.2), bA=2.85, cA=2.95, bB=4.75, cB=4.85, pieno=6.4,
         bC=7.75, cC=7.85, s2=(9.05, 9.6), key=10.3, n2=10.4, cta=12.55, n3=12.6, reset=(14.4, 14.9), end=15.1)


class Film:
    def __init__(self):
        self.pan = A.panettone()
        self.plate = A.plate()
        self.sl1 = A.slice_(seed=2)
        self.sl2 = A.slice_(seed=7)
        bg = S.paper(H, W, 23, IVORY, 5)
        self.bg = np.clip(bg * S.vignette(H, W, 0.1), 0, 255)
        sh = np.zeros((90, 1000), np.float32)
        yy, xx = np.mgrid[0:90, 0:1000].astype(np.float32)
        amt = np.clip(1 - ((xx - 500) / 500) ** 2 - ((yy - 45) / 45) ** 2, 0, 1) ** 0.8 * 0.6
        self.shadow = premul(np.zeros((90, 1000, 3), np.float32) + np.array(EMPH, np.float32), halftone(90, 1000, 16, amt) * 0.8)

    def pose(self, t):
        k = sstep(*T["shrink"], t) * (1 - sstep(*T["reset"], t))
        return 540.0, lerp(1080, 1300, k), lerp(1.0, 0.78, k)

    def frame(self, t):
        img = self.bg.copy()
        self.headline(img, t)
        gx, gy, s = self.pose(t)
        blit(img, self.shadow, gx - 20 * s, gy + 215 * s, sx=s, sy=s)
        blit(img, self.pan, gx - 150 * s, gy - 70 * s, sx=s, sy=s)
        px, py = gx + 110 * s, gy + 150 * s                           # plate in front, to the right
        shake = 0.0
        if T["pieno"] < t < T["pieno"] + 0.6:                         # "sono pieno": the plate shakes no
            u = (t - T["pieno"]) / 0.6
            shake = 14 * math.sin(u * math.pi * 6) * (1 - u)
        blit(img, self.plate, px + shake * s, py, sx=s, sy=s)
        r = sstep(*T["reset"], t)
        a, b = T["s1"]
        u = sstep(a, b, t)                                            # slice 1: lifts out of the panettone, lands
        if t > a:
            sx0, sy0 = gx - 150 * s + 90 * s, gy - 160 * s
            ex, ey = px + shake * s, py - 70 * s
            x = lerp(sx0, ex, u) if r == 0 else lerp(ex, sx0, r)
            y = (lerp(sy0, ey, u) - 220 * s * math.sin(u * math.pi)) if r == 0 else lerp(ey, sy0, r) - 160 * s * math.sin(r * math.pi)
            sq = 1 - 0.08 * math.sin(min(1.0, max(0.0, (t - b) / 0.25)) * math.pi) if t > b else 1
            blit(img, self.sl1, x, y, rot=lerp(-25, -6, u), sx=s * 0.78, sy=s * 0.78 * sq, alpha=1 - sstep(0.7, 1.0, r))
        a, b = T["s2"]
        if t > a:                                                     # slice 2: dropped on top anyway
            u = min(1.0, (t - a) / (b - a))
            bounce = abs(math.sin(min(1.0, max(0.0, (t - b) / 0.45)) * math.pi * 2)) * 30 * max(0.0, 1 - (t - b) / 0.45) if t > b else 0
            y = lerp(py - 900, py - 150 * s, u * u) - bounce * s
            blit(img, self.sl2, px + 18 * s + shake * s, y, rot=9, sx=s * 0.74, sy=s * 0.74,
                 alpha=1 - sstep(*T["reset"], t))
        self.bubbles(img, t)
        self.words(img, t)
        return img

    def headline(self, img, t):
        k = sstep(*T["shrink"], t) * (1 - sstep(*T["reset"], t))
        y, sc = lerp(395, 305, k), lerp(1.0, 0.66, k)
        text(img, "Christmas lunch in Italy:", "semi", 50, NAVY, 540, y - 92 * sc, sx=sc, sy=sc, a=1 - k)
        text(img, "How do you say", "bold", 58, NAVY, 540, y - 6 * sc, sx=sc, sy=sc, a=1 - k)
        text(img, "I'm full!", "serif_it", 132, EMPH, 540, y + 96 * (1 - k) - 20 * k, sx=sc, sy=sc, wght=640,
             shadow=(3, 5, 3, 0.08))

    def bubble(self, img, x0, y0, w, h, label, it, en, a, tail_left, hl=None, hlk=0.0):
        if a <= 0:
            return
        y0 += 16 * (1 - a)
        m = np.zeros((H, W), np.float32)
        sub = np.zeros((h + 60, w), np.float32)
        sub[:h] = _rr(h, w, 34)
        tx = 70 if tail_left else w - 110
        tri = np.array([[tx, h - 4], [tx + 40, h - 4], [tx + (0 if tail_left else 40), h + 36]], np.float32)
        cv2.fillPoly(sub, [np.round(tri * 4).astype(np.int32)], 1, cv2.LINE_AA, 2)
        ys, xs = int(y0), int(x0)
        m[ys:ys + h + 60, xs:xs + w] = sub[:H - ys, :W - xs]
        edge = np.clip(m - cv2.erode(m, np.ones((7, 7), np.uint8)), 0, 1)
        sh = cv2.warpAffine(cv2.GaussianBlur(m, (0, 0), 10), np.float32([[1, 0, 6], [0, 1, 10]]), (W, H)) * 0.18
        img[:] = img * (1 - sh[..., None] * a)
        img[:] = img * (1 - m[..., None] * a) + np.array((255, 252, 246), np.float32) * (m[..., None] * a)
        img[:] = img * (1 - edge[..., None] * a) + np.array(NAVY, np.float32) * (edge[..., None] * a)
        lw = font("bold", 30).getlength(label) + 36
        chip = _rr(50, int(lw), 25)
        cxl = x0 + 40 if tail_left else x0 + w - 40 - lw
        comp(img, chip, NAVY, cxl, y0 - 25, a)
        text(img, label, "bold", 30, (255, 255, 255), cxl + lw / 2, y0, a=a)
        cx = x0 + w / 2
        f = font("serif_it", 58, 560)
        if hl and hl in it and hlk > 0:
            pre = it.split(hl)[0]
            x = cx - f.getlength(it) / 2
            text(img, pre, "serif_it", 58, NAVY, x + f.getlength(pre) / 2, y0 + h * 0.4, a=a, wght=560)
            colr = tuple(np.array(NAVY, np.float32) * (1 - hlk) + np.array(EMPH, np.float32) * hlk)
            text(img, hl, "serif_it", 58, colr, x + f.getlength(pre) + f.getlength(hl) / 2, y0 + h * 0.4, a=a, wght=560)
        else:
            text(img, it, "serif_it", 58, NAVY, cx, y0 + h * 0.4, a=a, wght=560)
        text(img, en, "semi", 34, (96, 96, 120), cx, y0 + h * 0.76, a=a)

    def bubbles(self, img, t):
        fo = 1 - sstep(T["reset"][0] - 0.2, T["reset"][0] + 0.1, t)
        self.bubble(img, 70, 356, 760, 126, "Host", "E una fetta di panettone?", "And a slice of panettone?",
                    sstep(T["bA"], T["bA"] + 0.3, t) * fo, True)
        self.bubble(img, 250, 516, 760, 126, "You", "No, grazie, sono pieno!", "No thanks, I'm full!",
                    sstep(T["bB"], T["bB"] + 0.3, t) * fo, False, "sono pieno!", sstep(T["pieno"], T["pieno"] + 0.3, t))
        self.bubble(img, 70, 676, 760, 126, "Host", "Dai, solo un pezzettino!", "Come on, just a tiny piece!",
                    sstep(T["bC"], T["bC"] + 0.3, t) * fo, True)

    def words(self, img, t):
        fo = 1 - sstep(T["reset"][0] - 0.2, T["reset"][0] + 0.1, t)
        kk = sstep(T["key"], T["key"] + 0.35, t) * (1 - sstep(T["cta"] - 0.25, T["cta"], t))
        if kk > 0:
            text(img, "sono pieno = I'm full", "serif_it", 66, EMPH, 540, 880 + 14 * (1 - kk), a=kk, wght=580)
            parts = [("SOH", "black"), ("-noh  ", "semi"), ("PYEH", "black"), ("-noh", "semi")]
            ws = [font(fk, 50).getlength(q) for q, fk in parts]
            x = 540 - sum(ws) / 2
            for (q, fk), wq in zip(parts, ws):
                text(img, q, fk, 50, EMPH if fk == "black" else (90, 88, 118), x + wq / 2, 942, a=kk)
                x += wq
            text(img, "(a woman says: sono piena)", "semi", 34, (96, 96, 120), 540, 985, a=kk)
        ck = sstep(T["cta"], T["cta"] + 0.35, t) * fo
        if ck > 0:
            yb = 885 + 14 * (1 - ck)
            text(img, "Send this to your future", "semi", 48, NAVY, 540, yb, a=ck)
            text(img, "Italy travel buddy.", "bold", 48, NAVY, 540, yb + 58, a=ck)
            f = font("bold", 48)
            ul = sstep(T["cta"] + 0.3, T["cta"] + 0.8, t)
            if ul > 0:
                bar = np.ones((5, max(2, int(f.getlength("travel buddy") * ul))), np.float32)
                comp(img, bar, EMPH, 540 - f.getlength("Italy travel buddy.") / 2 + f.getlength("Italy "), yb + 88, ck)


_rrc = {}


def _rr(h, w, r):
    if (h, w, r) not in _rrc:
        sys.path.insert(0, "/home/claude/xmas")
        from xmas_art import _rrect
        _rrc[(h, w, r)] = _rrect(h, w, r)
    return _rrc[(h, w, r)]


# -------------------------------------------------------------------------------------------- sound
def sound():
    import music
    ev = [(rustle(0.3, 3) * 0.6, T["s1"][0], 0.3), (thud(4, 110) * 0.45, T["s1"][1], 0.3),
          (bell(1046.5, 1.0) * 0.6, T["bA"], 0.2), (bell(1318.5, 1.0) * 0.6, T["bB"], 0.2),
          (thud(5, 90) * 0.35, T["pieno"], 0.25), (bell(1174.66, 1.0) * 0.6, T["bC"], 0.2),
          (thud(6, 100) * 0.6, T["s2"][1], 0.4), (thud(7, 120) * 0.3, T["s2"][1] + 0.22, 0.25),
          (sum(bell(f, 2.0, 0.1) for f in (523.25, 659.25, 783.99)) * 0.3, T["key"], 0.35),
          (sum(bell(f, 2.2, 0.1) for f in (392.0, 523.25, 659.25)) * 0.3, T["cta"], 0.35)]
    voices = [(S.load_wav(os.path.join(AUD, "n1.wav")), T["n1"]),
              (S.load_wav(os.path.join(AUD, "IBI-W06-009.wav")), T["cA"]),
              (S.load_wav(os.path.join(AUD, "IBI-W06-010.wav")), T["cB"]),
              (S.load_wav(os.path.join(AUD, "IBI-W06-011.wav")), T["cC"]),
              (S.load_wav(os.path.join(AUD, "n2.wav")), T["n2"]),
              (S.load_wav(os.path.join(AUD, "n3.wav")), T["n3"])]
    mus = music.score(T["end"] + 1, mood="caffe", seed=44).astype(np.float32)
    mus = mus / (np.abs(mus).max() + 1e-6)
    return voices, ev, mus, [(T["cA"] - 0.1, T["cC"] + 2.3, 0.5)]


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
    mp4 = os.path.join(out, "panettone_v1.mp4")
    S.encode(film.frame, T["end"], mp4, wav)
    I, tp = S.loudness(mp4)
    print(json.dumps({"lufs": I, "true_peak": tp}))


if __name__ == "__main__":
    main()
