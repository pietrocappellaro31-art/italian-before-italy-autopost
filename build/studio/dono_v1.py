"""NON DOVEVI! (Italian Before Italy, 25 Dec 2026). Christmas Day: someone gives you a gift, what do you say?
A green gift bag hops on the page, its tag reads "per te". Pietro says "Tieni, questo è per te!" and answers himself
"Per me? Non dovevi!": the tag flips from "per te" to "per me?" and the bag bursts with tissue and confetti on
"Non dovevi!". The key phrase, its pronunciation and meaning, the travel-buddy ending, and the loop.
python3 dono_v1.py OUT_DIR [--stills t1,t2,...]   (audio work files in $IBI_AUD, outside the repo)"""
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
import bag_art as B
import xmas_art as X
from natale_v3 import bell, pop, rustle, thud
from negozio_v1 import Film as _Shop

AUD = os.environ.get("IBI_AUD", "/home/claude/work/aud")
T = dict(n1=0.15, shrink=(2.0, 2.6), cA=2.35, perte=4.55, cB=5.2, flip=5.45, burst=6.75, key=(7.6, 8.0), n2=8.0,
         cta=10.0, n3=10.05, reset=(12.55, 13.05), flipback=12.6, end=13.3)
HOPS = [(0.04, 0.40, 64), (1.30, 0.32, 30)]
BW, BH = 520, 560


class Film:
    def __init__(self):
        self.body, self.gx = B.bag_body(BW, BH)
        self.inside = B.bag_inside(BW - 30, 60)
        self.rope_f, self.rpad = B.rope(self.gx[1] - self.gx[0], 190, 2, 1.0)
        self.rope_b, _ = B.rope(self.gx[1] - self.gx[0] - 30, 175, 3, 0.7)
        self.tissue = X.gift_open_top(BW - 40, 9)
        self.tag, self.tag_sh = B.small_tag(380, 170)
        self.shadow = X.halftone_shadow(700, 120)
        self.conf = X.confetti_sprites()
        rng = np.random.default_rng(25)
        self.cf = [dict(x=rng.uniform(-180, 180), vx=rng.uniform(-640, 640), vy=rng.uniform(-1750, -950),
                        r0=rng.uniform(0, 360), vr=rng.uniform(-700, 700), k=int(rng.integers(0, 5)),
                        sc=rng.uniform(0.8, 1.25), dl=rng.uniform(0, 0.08)) for _ in range(70)]
        bg = S.paper(H, W, 25, IVORY, 5)
        self.bg = np.clip(bg * S.vignette(H, W, 0.1), 0, 255)

    # ------------------------------------------------------------------ layout
    def pose(self, t):
        k = sstep(*T["shrink"], t) * (1 - sstep(*T["reset"], t))
        s, cy = lerp(1.0, 0.86, k), lerp(1110, 1240, k)
        rot, sy, hop = 0.0, 1.0, 0.0
        for a, d, hh in HOPS:
            if a <= t < a + d:
                u = (t - a) / d
                hop = -hh * 4 * u * (1 - u)
                rot = 2.5 * math.sin(u * math.pi * 2)
            if a + d <= t < a + d + 0.25:
                u = (t - a - d) / 0.25
                sy = 1 - 0.07 * hh / 64 * math.sin(u * math.pi) * (1 - u)
        b = t - T["burst"]
        if 0 < b < 0.6:                                     # the bag jolts when it bursts
            rot += 3.5 * math.sin(b * 30) * math.exp(-b * 6)
            sy *= 1 + 0.05 * math.exp(-b * 8)
        return 540.0, cy + hop, s, rot, sy

    def swing(self, t):
        a = 0.0
        for t0, amp in [(HOPS[0][0] + 0.2, 10), (HOPS[1][0] + 0.2, 6), (T["perte"], 5), (T["burst"], 9)]:
            if t > t0:
                u = t - t0
                a += amp * math.exp(-u * 2.4) * math.sin(u * 8)
        return a + 1.0 * math.sin(t * 1.4)

    def at(self, bx, by, g):
        """Bag coordinates (top-left origin) -> screen."""
        cx, cy, s, rot, sy = g
        dx, dy = (bx - BW / 2) * s, (by - BH / 2) * s * sy
        r = math.radians(rot)
        return cx + dx * math.cos(r) - dy * math.sin(r), cy + dx * math.sin(r) + dy * math.cos(r)

    # ------------------------------------------------------------------ drawing
    def frame(self, t):
        img = self.bg.copy()
        self.headline(img, t)
        g = self.pose(t)
        cx, cy, s, rot, sy = g
        blit(img, self.shadow, cx + 10, cy + BH / 2 * s * sy + 14 * s, sx=s, sy=s)
        sw = self.swing(t)
        # back handle, inside wall, tissue, body, front handle, tag
        self.draw_rope(img, self.rope_b, (self.gx[0] + self.gx[1]) / 2, 8, g, sw * 0.6 - 4, 0.93)
        blit(img, self.inside, *self.at(BW / 2, 6, g), rot=rot, sx=s, sy=s)
        b = t - T["burst"]
        puff = 1.0 + 0.55 * sstep(0, 0.18, b) * (1 - 0.4 * sstep(0.3, 1.2, b)) if b > 0 else 1.0
        puff = lerp(puff, 1.0, sstep(*T["reset"], t))
        th = self.tissue.shape[0]
        tx, ty = self.at(BW / 2, 22 - th / 2 * puff, g)
        blit(img, self.tissue, tx, ty, rot=rot, sx=s, sy=s * puff)
        self.confetti(img, t, cy - BH / 2 * s)
        blit(img, self.body, cx, cy, rot=rot, sx=s, sy=s * sy)
        self.draw_rope(img, self.rope_f, (self.gx[0] + self.gx[1]) / 2, 30, g, sw, 1.0)
        self.draw_tag(img, t, g, sw)
        self.bubbles(img, t)
        self.words(img, t)
        return img

    def draw_rope(self, img, spr, bx, by, g, sw, sc):
        cx, cy, s, rot, sy = g
        fx, fy = self.at(bx, by, g)
        hh = spr.shape[0] / 2 - self.rpad
        r = math.radians(rot + sw)
        blit(img, spr, fx + math.sin(r) * hh * s * sc, fy - math.cos(r) * hh * s * sc, rot=rot + sw, sx=s * sc,
             sy=s * sc)

    def tag_face(self, t):
        u = sstep(T["flip"], T["flip"] + 0.36, t) * (1 - sstep(T["flipback"], T["flipback"] + 0.36, t))
        return u, abs(math.cos(u * math.pi)) * 0.96 + 0.04

    def draw_tag(self, img, t, g, sw):
        cx, cy, s, rot, sy = g
        gx, gy = self.at(self.gx[0], 30, g)                 # string from the left grommet
        tr = rot - 7 + sw * 0.5
        hx, hy = self.at(self.gx[0] + 18, 236, g)           # the tag's hole
        hx += math.sin(math.radians(sw)) * 30 * s
        u, fsx = self.tag_face(t)
        r = math.radians(tr)
        L = (190 - 30) * s * fsx                            # hole -> tag centre
        tcx, tcy = hx + math.cos(r) * L, hy + math.sin(r) * L
        m = np.zeros((H, W), np.uint8)
        pts = [(lerp(gx, hx, q) - 26 * s * math.sin(q * math.pi), lerp(gy, hy, q)) for q in np.linspace(0, 1, 30)]
        cv2.polylines(m, [np.round(np.array(pts) * 4).astype(np.int32)], False, 255, max(4, int(4 * 4 * s)),
                      cv2.LINE_AA, 2)
        mf = m.astype(np.float32)[..., None] / 255
        img[:] = img * (1 - mf) + np.array(GOLD, np.float32) * mf
        blit(img, self.tag_sh, tcx, tcy, rot=tr, sx=s * fsx, sy=s)
        blit(img, self.tag, tcx, tcy, rot=tr, sx=s * fsx, sy=s)
        word = "per me?" if u >= 0.5 else "per te"
        pk = 1 + 0.12 * math.sin(min(1.0, max(0.0, t - T["perte"]) / 0.4) * math.pi) if T["perte"] < t < T["perte"] + 0.4 else 1
        ox = 16 * s * fsx                                    # text centred on the tag face, right of the hole
        text(img, word, "serif_it", 70, EMPH if u >= 0.5 else NAVY, tcx + math.cos(r) * ox, tcy + math.sin(r) * ox - 4 * s,
             sx=s * fsx * pk, sy=s * pk, rot=tr, wght=600)

    def confetti(self, img, t, top):
        p = t - T["burst"]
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

    def headline(self, img, t):
        k = sstep(*T["shrink"], t) * (1 - sstep(*T["reset"], t))
        y, sc = lerp(395, 300, k), lerp(1.0, 0.62, k)
        text(img, "Christmas Day:", "semi", 50, NAVY, 540, y - 96 * sc, sx=sc, sy=sc, a=1 - k)
        text(img, "A gift for you!", "serif_it", 128, EMPH, 540, y + 6 * sc, sx=sc, sy=sc, wght=640,
             shadow=(3, 5, 3, 0.08))
        text(img, "What do you say?", "bold", 54, NAVY, 540, y + 110, a=1 - k)

    def bubbles(self, img, t):
        fo = 1 - sstep(T["reset"][0] - 0.25, T["reset"][0] + 0.05, t)
        kk = sstep(*T["key"], t)
        aA = sstep(T["cA"] - 0.1, T["cA"] + 0.2, t) * fo * (1 - kk)
        aB = sstep(T["cB"] - 0.1, T["cB"] + 0.2, t) * fo
        _Shop.bubble(self, img, 70, 420 - 30 * kk, 780, 150, "Friend", "Tieni, questo è per te!",
                     "Here, this is for you!", aA, True, "per te!", sstep(T["perte"], T["perte"] + 0.3, t))
        _Shop.bubble(self, img, 240, lerp(620, 420, kk), 770, 150, "You", "Per me? Non dovevi!",
                     "For me? You shouldn't have!", aB, False, "Non dovevi!", sstep(T["burst"], T["burst"] + 0.3, t))

    def words(self, img, t):
        fo = 1 - sstep(T["reset"][0] - 0.25, T["reset"][0] + 0.05, t)
        kk = sstep(T["key"][1] - 0.1, T["key"][1] + 0.25, t) * (1 - sstep(T["cta"] - 0.25, T["cta"], t))
        if kk > 0:
            y = 700 + 14 * (1 - kk)
            pop_ = 1 + 0.06 * math.sin(min(1.0, (t - T["key"][1] + 0.1) / 0.4) * math.pi)
            text(img, "Non dovevi!", "serif_it", 118, EMPH, 540, y, a=kk, sx=pop_, sy=pop_, wght=640,
                 shadow=(3, 5, 3, 0.08))
            parts = [("nohn  doh-", "semi"), ("VEH", "black"), ("-vee", "semi")]
            ws = [font(fk, 56).getlength(q) for q, fk in parts]
            tot = sum(ws)
            x = 540 - tot / 2
            sweep = sstep(T["n2"] + 0.1, T["n2"] + 1.4, t)
            for (q, fk), wq in zip(parts, ws):
                text(img, q, fk, 56, EMPH if fk == "black" else (90, 88, 118), x + wq / 2, 808, a=kk)
                x += wq
            if sweep > 0:
                comp(img, np.ones((6, max(2, int(tot * sweep))), np.float32), GOLD, 540 - tot / 2, 846, kk)
        ck = sstep(T["cta"], T["cta"] + 0.35, t) * fo
        if ck > 0:
            yb = 680 + 14 * (1 - ck)
            text(img, "Send this to your future", "semi", 50, NAVY, 540, yb, a=ck)
            text(img, "Italy travel buddy.", "bold", 50, NAVY, 540, yb + 62, a=ck)
            f = font("bold", 50)
            ul = sstep(T["cta"] + 0.3, T["cta"] + 0.8, t)
            if ul > 0:
                bar = np.ones((5, max(2, int(f.getlength("travel buddy") * ul))), np.float32)
                comp(img, bar, EMPH, 540 - f.getlength("Italy travel buddy.") / 2 + f.getlength("Italy "), yb + 94, ck)


# -------------------------------------------------------------------------------------------- sound
PENTA = [523.25, 587.33, 659.25, 783.99, 880.0, 1046.5, 1174.66, 1318.5, 1568.0, 1760.0]


def sound():
    import music
    ev = [(thud(1, 95) * 0.5, HOPS[0][0] + HOPS[0][1], 0.35), (thud(2, 105) * 0.35, HOPS[1][0] + HOPS[1][1], 0.3),
          (rustle(0.3, 4) * 0.7, T["flip"] - 0.05, 0.35), (bell(1318.5, 0.9) * 0.5, T["perte"], 0.2),
          (pop(), T["burst"], 0.8), (rustle(0.5, 6) * 0.6, T["burst"] + 0.02, 0.35),
          (bell(1046.5, 1.0) * 0.6, T["cA"] - 0.1, 0.2), (bell(1568.0, 1.0) * 0.5, T["cB"] - 0.1, 0.2),
          (sum(bell(f, 2.0, 0.1) for f in (523.25, 659.25, 783.99)) * 0.3, T["key"][1], 0.35),
          (sum(bell(f, 2.2, 0.1) for f in (392.0, 523.25, 659.25)) * 0.3, T["cta"], 0.35),
          (rustle(0.25, 9) * 0.5, T["flipback"] - 0.05, 0.3), (thud(3, 90) * 0.3, T["reset"][1], 0.25)]
    for i in range(8):
        ev.append((bell(PENTA[i + 1], 0.8), T["burst"] + 0.05 + i * 0.05, 0.2))
    voices = [(S.load_wav(os.path.join(AUD, "dono_n1.wav")), T["n1"]),
              (S.load_wav(os.path.join(AUD, "IBI-W06-001.wav")), T["cA"]),
              (S.load_wav(os.path.join(AUD, "IBI-W06-002.wav")), T["cB"]),
              (S.load_wav(os.path.join(AUD, "dono_n2.wav")), T["n2"]),
              (S.load_wav(os.path.join(AUD, "cta.wav")), T["n3"])]
    mus = music.score(T["end"] + 1, mood="piazza", seed=25).astype(np.float32)
    mus = mus / (np.abs(mus).max() + 1e-6)
    return voices, ev, mus, [(T["cA"] - 0.1, T["n2"] + 1.6, 0.5)]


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
    mp4 = os.path.join(out, "dono_v1.mp4")
    S.encode(film.frame, T["end"], mp4, wav)
    I, tp = S.loudness(mp4)
    print(json.dumps({"lufs": I, "true_peak": tp, "probe": S.probe(mp4)}))


if __name__ == "__main__":
    main()
