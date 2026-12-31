"""The band: original film music for a Fox story (owner, 31 Dec 2026: "maybe music can be improved").

Every tune, chord and rhythm here is ours. The instruments are played by fluidsynth with the FluidR3 GM sound bank (MIT licence), installed by
build/setup_voice.sh; nothing of it is stored in the repo.

The music follows the story: hook (the whole band at once), a comic sting and silence on TOO OBVIOUS, a sneaky minor part that grows bar by
bar under the trick, then a bright major part from "drums_from" (HOW TO BEAT ME) and a clean final chord. Each part is stretched a little so
that it starts and ends exactly on the cuts. The tune rests while Pietro speaks.

Styles: tiptoe (sneaky swing), tarantella (6/8 party), spy (60s twang), mambo (latin brass). Never the same style twice in a day.
"""
import os
import re
import shutil
import struct
import subprocess

import numpy as np

SR = 48000
FONT = "/usr/share/sounds/sf2/FluidR3_GM.sf2"
N = {n: i for i, n in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"])}
Q = {"m": (0, 3, 7), "m6": (0, 3, 7, 9), "7": (0, 4, 7, 10), "": (0, 4, 7), "6": (0, 4, 7, 9)}
KICK, STICK, SNARE, CLAP, HAT, TAMB, CRASH, RIDE, BONGO_H, BONGO_L, CONGA_S, CONGA_H, CONGA_L, SHAKER = 36, 37, 38, 39, 42, 54, 49, 51, 60, 61, 62, 63, 64, 70

# instruments: channel -> (GM program, volume 0-127, pan 0-127, reverb send)
STYLES = {
    "tiptoe": dict(
        bpm=116, off=.66, kit=40, inst={0: (32, 112, 64, 20), 1: (45, 100, 40, 45), 2: (71, 96, 84, 50), 3: (21, 62, 30, 40), 4: (24, 84, 98, 30), 5: (59, 92, 64, 50)},
        sneak=[("A", "m6"), ("D", "m"), ("E", "7"), ("A", "m")], win=[("C", "6"), ("A", "7"), ("D", "m"), ("G", "7")],
        tune=["0 A4 .4,.66 B4 .3,1 C5 .8,2 E5 .4,2.66 D#5 .3,3 E5 .8", "0 F5 .8,1 D5 .4,1.66 C5 .3,2 D5 .8,3 A4 .6",
              "0 G#4 .4,.66 A4 .3,1 B4 .8,2 D5 .4,2.66 C5 .3,3 B4 .8", "0 C5 .4,.66 B4 .3,1 A4 .8,2 E4 .4,2.66 G#4 .3,3 A4 .5"],
        glad=["0 E5 .8,1 G5 .4,1.66 E5 .3,2 C5 .8,3 D5 .4,3.66 E5 .3", "0 E5 .4,.66 C#5 .3,1 A4 .8,2 G5 .8,3 E5 .8",
              "0 F5 .8,1 A5 .4,1.66 F5 .3,2 D5 .8,3 E5 .4,3.66 F5 .3", "0 D5 .4,.66 F5 .3,1 B4 .8,2 D5 .8,3 G4 .4,3.66 B4 .3"]),
    "tarantella": dict(
        bpm=124, off=2 / 3, kit=0, inst={0: (32, 112, 64, 20), 1: (45, 92, 40, 45), 2: (25, 104, 82, 45), 3: (21, 78, 34, 40), 4: (24, 88, 98, 30), 5: (59, 92, 64, 50)},
        sneak=[("A", "m"), ("D", "m"), ("E", "7"), ("A", "m")], win=[("A", ""), ("D", ""), ("E", "7"), ("A", "")],
        tune=["T E5 F5 E5 D#5 E5 C5 A4 C5 E5 A5 - E5", "T F5 G5 F5 E5 F5 D5 A4 D5 F5 A5 - F5", "T E5 F5 E5 D5 E5 B4 G#4 B4 D5 E5 - D5", "T C5 D5 C5 B4 C5 A4 E5 - E4 A4 - -"],
        glad=["T C#5 D5 E5 E5 F#5 E5 A5 - E5 C#5 - E5", "T F#5 G#5 A5 A5 F#5 D5 F#5 - D5 A4 - D5", "T B4 C#5 D5 D5 E5 D5 G#5 - E5 B4 - D5", "T C#5 D5 C#5 B4 C#5 B4 A4 - E5 A5 - -"]),
    "spy": dict(
        bpm=118, off=.5, kit=0, inst={0: (33, 110, 64, 15), 1: (28, 96, 36, 40), 2: (27, 104, 80, 70), 3: (16, 58, 28, 35), 4: (11, 88, 98, 55), 5: (61, 84, 64, 50)},
        sneak=[("E", "m"), ("E", "m"), ("A", "m"), ("B", "7")], win=[("G", ""), ("E", "m"), ("C", ""), ("D", "7")],
        tune=["0 B4 .9,1 E5 .4,1.5 F#5 .4,2 G5 1.4,3.5 F#5 .4", "0 E5 .9,1 D#5 .4,1.5 E5 .4,2 B4 1.6", "0 C5 .9,1 E5 .4,1.5 A5 .4,2 G5 .9,3 E5 .9", "0 F#5 .9,1 D#5 .4,1.5 C5 .4,2 B4 1.6"],
        glad=["0 D5 .4,.5 G5 .4,1 B5 .9,2 A5 .4,2.5 G5 .4,3 D5 .9", "0 E5 .4,.5 G5 .4,1 B5 .9,2 G5 .9,3 E5 .9", "0 E5 .4,.5 G5 .4,1 C6 .9,2 B5 .4,2.5 A5 .4,3 G5 .9", "0 F#5 .4,.5 A5 .4,1 C6 .9,2 A5 .9,3 F#5 .4,3.5 D5 .4"]),
    "mambo": dict(
        bpm=120, off=.5, kit=0, inst={0: (32, 112, 64, 15), 1: (0, 92, 40, 30), 2: (73, 98, 82, 50), 3: (12, 80, 30, 40), 4: (24, 80, 98, 30), 5: (61, 88, 64, 50)},
        sneak=[("D", "m"), ("G", "m"), ("A", "7"), ("D", "m")], win=[("F", "6"), ("D", "m"), ("G", "m"), ("C", "7")],
        tune=[".5 D5 .4,1 F5 .4,1.5 A5 .9,2.5 G5 .4,3 F5 .8", ".5 G5 .4,1 A#5 .4,1.5 A5 .4,2 G5 .8,3 D5 .8", ".5 E5 .4,1 G5 .4,1.5 A5 .9,2.5 G5 .4,3 C#5 .8", ".5 F5 .4,1 E5 .4,1.5 D5 1.4"],
        glad=[".5 C5 .4,1 F5 .4,1.5 A5 .9,2.5 G5 .4,3 F5 .8", ".5 D5 .4,1 F5 .4,1.5 A5 .9,2.5 F5 .4,3 D5 .8", ".5 D5 .4,1 G5 .4,1.5 A#5 .9,2.5 A5 .4,3 G5 .8", ".5 E5 .4,1 G5 .4,1.5 A#5 .9,2.5 G5 .4,3 E5 .8"]),
}


def ready():
    return bool(shutil.which("fluidsynth")) and os.path.exists(FONT)


def midi(name):
    p, o = re.fullmatch(r"([A-G]#?)(\d)", name).groups()
    return N[p] + 12 * (int(o) + 1)


def tune_notes(line):
    """-> [(beat, length, midi)] of one 4-beat bar. 'T' lines are twelve triplet steps, '-' holds or rests."""
    if line[0] == "T":
        s = line[1:].split()
        return [(i / 3, (.55 if i + 1 < 12 and s[i + 1] == "-" else .3), midi(x)) for i, x in enumerate(s) if x != "-"]
    return [(float(b), float(d), midi(x)) for b, x, d in (q.split() for q in line.split(","))]


class Band:
    def __init__(self, name, bpm, key, quiet):
        self.name, self.st, self.key, self.quiet, self.ev = name, STYLES[name], key, quiet, []
        self.bpm, self.rng = bpm or self.st["bpm"], np.random.default_rng(5)

    def note(self, ch, t, d, m, v):
        t = max(0, t + self.rng.normal(0, .004))
        v = int(np.clip(v + self.rng.normal(0, 4), 1, 127))
        m = m if ch == 9 else m + self.key
        self.ev += [(t, 1, bytes([0x90 | ch, m, v])), (t + max(.04, d), 0, bytes([0x80 | ch, m, 0]))]

    def part(self, a, b, prog, tune, level, grow=False, bright=False):
        """Bars from a to b, stretched so that a whole number of beats fits. level 0 to 3 = how many players."""
        s, off = self.st, self.st["off"]
        beats = max(2, round((b - a) * self.bpm / 60))
        k, trip = (b - a) / beats, s["tune"][0][0] == "T"
        for i in range(beats):
            t, q, bar = a + i * k, i % 4, i // 4
            root, kind = prog[bar % 4]
            r, iv = N[root], Q[kind]
            lv = min(3, level + (bar if grow else 0))
            lo = 36 + r if r >= 4 else 48 + r                                       # bass notes from E2 up
            tones = sorted(60 + (r + x) % 12 for x in iv[:4])                        # close chord around middle C
            nxt = N[prog[(bar + 1) % 4][0]]
            last = i >= beats - 2
            v = 84 + 6 * lv
            # bass
            if self.name == "tarantella":
                self.note(0, t, k * .5, lo + (0 if q % 2 == 0 else -5 if lo > 40 else 7), v + 8)
            elif self.name == "spy" and not bright:
                for x, y in {0: [(0, 0)], 1: [(0, 3 if kind == "m" else 4), (.5, 0)], 2: [(0, 5 if kind == "m" else 7), (.5, 6 if kind == "m" else 7)], 3: [(0, 7), (.5, 10)]}[q]:
                    self.note(0, t + x * k, k * .4, lo + y, v + 6)
            elif self.name == "mambo":
                for x, y in {0: [(0, 0)], 1: [(.5, 7)], 2: [], 3: [(0, 12 if lo < 44 else 0)]}[q]:
                    self.note(0, t + x * k, k * .8, lo + y, v + 8)
            else:
                up = lo + iv[1] if q == 1 else lo + 7 if q == 2 else None
                n4 = (36 + nxt if nxt >= 4 else 48 + nxt)
                self.note(0, t, k * (.75 if lv else .45), lo if q == 0 else up if up else n4 + (1 if n4 < lo + 7 else -1), v + 6)
            # chords
            if self.name == "tarantella":
                for x in (1 / 3, 2 / 3):
                    for m in tones[:3]:
                        self.note(4 if lv < 2 else 3, t + x * k, k * .22, m, 60 + 6 * lv - (6 if x > .5 else 0))
                if lv >= 2:
                    for m in tones[:3]:
                        self.note(4, t + k / 3, k * .2, m, 58)
            elif self.name == "spy":
                for x in (0, .5):
                    self.note(1, t + x * k, k * .25, 48 + (r + iv[(i + int(x * 2)) % 3]) % 12, 66 + 6 * lv)
                if lv >= 2 and q % 2:
                    for m in tones[:3]:
                        self.note(3, t + (.5 if q == 3 else 0) * k, k * .3, m, 74)
            elif self.name == "mambo":
                for x, y in ((0, 0), (.5, 1)) if q % 2 == 0 else ((.5, 2), ):
                    self.note(1, t + x * k, k * .35, tones[y % len(tones)] + 12, 66 + 5 * lv)
                    self.note(1, t + x * k, k * .35, tones[y % len(tones)], 60 + 5 * lv)
                if lv >= 2 and q in (1, 3):
                    for m in tones[:3]:
                        self.note(3, t, k * .3, m, 64)
            else:
                if q % 2:
                    for m in tones:
                        self.note(1 if lv < 2 else 4, t, k * .3, m, 62 + 5 * lv)
                if lv >= 2 and q % 2:
                    for m in tones[:3]:
                        self.note(3, t, k * .35, m + (12 if m < 62 else 0), 66)
                if lv < 2:
                    self.note(1, t + off * k, k * .2, tones[(i * 2 + 1) % len(tones)] + 12, 58)
            # drums
            if s["kit"] == 40:
                self.note(9, t, .1, RIDE if lv >= 2 else HAT, 54 + 6 * lv)
                if q % 2:
                    self.note(9, t + off * k, .1, RIDE if lv >= 2 else HAT, 46 + 5 * lv)
                    self.note(9, t, .1, SNARE if lv >= 2 else STICK, 70 + 6 * lv)
                if lv >= 2:
                    self.note(9, t, .1, KICK, 62 + 6 * lv)
            elif trip:
                for j in range(3):
                    self.note(9, t + j * k / 3, .1, TAMB, (84 if j == 0 else 50 if j == 1 else 62) - (14 if lv < 2 else 0))
                if lv >= 1:
                    self.note(9, t, .1, KICK, 78 + 5 * lv)
                if lv >= 2 and q % 2:
                    self.note(9, t, .1, CLAP, 84)
            elif self.name == "spy":
                self.note(9, t, .1, BONGO_L if q % 2 else BONGO_H, 82)
                self.note(9, t + .5 * k, .1, BONGO_H, 60)
                if q == 3:
                    self.note(9, t + .75 * k, .1, BONGO_H, 66)
                if lv >= 1:
                    self.note(9, t, .1, HAT, 62), self.note(9, t + .5 * k, .1, HAT, 48)
                if lv >= 2:
                    self.note(9, t, .1, SNARE if q % 2 else KICK, 92)
                    if q == 2:
                        self.note(9, t + .5 * k, .1, KICK, 80)
                if bright:
                    self.note(9, t + (.5 * k), .1, TAMB, 60)
            else:
                self.note(9, t, .1, SHAKER, 74), self.note(9, t + .5 * k, .1, SHAKER, 54)
                for x, d, w in {0: [(0, CONGA_S, 66)], 1: [(0, CONGA_H, 84)], 2: [(0, CONGA_S, 60)], 3: [(0, CONGA_L, 88), (.5, CONGA_L, 82)]}[q]:
                    self.note(9, t + x * k, .1, d, w)
                if lv >= 2:
                    self.note(9, t, .1, KICK, 80)
                    if q in (1, 3):
                        self.note(9, t + .5 * k, .1, 56, 58)
            if last and lv >= 2 and not bright:                                       # a fill into the next part
                for j in range(3 if trip else 4):
                    self.note(9, t + j * k / (3 if trip else 4), .1, SNARE, 62 + 8 * j + (12 if i == beats - 1 else 0))
            # tune
            if q == 0 and lv >= 1:
                for x, d, m in tune_notes(tune[bar % 4]):
                    at = t + x * k
                    if at >= b - .05 or any(p - .12 < at < z for p, z in self.quiet):
                        continue
                    self.note(2, at, d * k, m, 88 + 5 * lv)
                    if lv >= 3 and bright:                                            # doubled an octave lower or in sixths by a friend
                        self.note({"tiptoe": 3, "tarantella": 3, "spy": 4, "mambo": 5}[self.name], at, d * k, m - 12, 70)

    def sting(self, t):
        """TOO OBVIOUS: two falling muted notes and a thud, then nothing."""
        r = N[self.st["sneak"][0][0]]
        for i, x in enumerate((6, 5)):
            for y in (0, -3):
                self.note(5, t + i * .2, .16 if i == 0 else .4, 60 + r % 12 + x + y - (12 if r > 7 else 0), 104 - i * 6)
        self.note(0, t + .2, .4, 36 + r if r >= 4 else 48 + r, 110)

    def button(self, t, prog):
        """The last chord, together, and let it ring."""
        r, iv = N[prog[0][0]], Q[prog[0][1]]
        lo = 36 + r if r >= 4 else 48 + r
        self.note(0, t, .9, lo, 118)
        for ch in (1, 3, 4):
            for x in iv[:3]:
                self.note(ch, t, .5, 60 + (r + x) % 12, 86)
        self.note(2, t, .5, 72 + r - (12 if r > 7 else 0), 104)
        self.note(9, t, .3, KICK, 112), self.note(9, t, .3, CRASH, 74)

    def save(self, path):
        tpq, us = 960, 500000
        tick = lambda s: int(round(s * tpq * 2))
        head = [(0, 0, b"\xff\x51\x03" + struct.pack(">I", us)[1:]), (0, 0, bytes([0xC9, self.st["kit"]])), (0, 0, bytes([0xB9, 91, 25]))]
        for ch, (prog, vol, pan, rev) in self.st["inst"].items():
            head += [(0, 0, bytes([0xC0 | ch, prog]))] + [(0, 0, bytes([0xB0 | ch, c, v])) for c, v in ((7, vol), (10, pan), (91, rev))]
        out, now = b"", 0
        for t, _, msg in head + sorted(self.ev, key=lambda e: (tick(e[0]), e[1])):
            d, now = max(0, tick(t) - now), max(now, tick(t))
            q = [d & 127]
            while d > 127:
                d >>= 7
                q.insert(0, d & 127 | 128)
            out += bytes(q) + msg
        out += b"\x00\xff\x2f\x00"
        open(path, "wb").write(b"MThd" + struct.pack(">IHHH", 6, 0, 1, tpq) + b"MTrk" + struct.pack(">I", len(out)) + out)


def play(T, cfg, E, when, work):
    """-> stereo float array (n, 2), average loudness 0.14."""
    name = cfg.get("style", "tiptoe")
    if name not in STYLES:
        raise SystemExit(f"unknown music style {name}: use {', '.join(STYLES)}")
    st = STYLES[name]
    b = Band(name, cfg.get("bpm"), int(cfg.get("semitones", 0)), [v for k, v in E.items() if k[0] == "c"])
    end = T - 1.05
    stops = [(when(x, E), when(y, E)) for x, y in cfg.get("stops", [])]
    win = when(cfg["drums_from"], E) if cfg.get("drums_from") else end * .6
    t = 0.0
    if stops:
        b.part(0, stops[0][0], st["sneak"], st["tune"], 3)
        b.sting(stops[0][0] + .06)
        t = stops[0][1]
    b.part(t, win, st["sneak"], st["tune"], 0, grow=True)
    b.part(win, end, st["win"], st["glad"], 3, bright=True)
    b.button(end, st["win"])
    b.save(f"{work}/band.mid")
    subprocess.run(["fluidsynth", "-ni", "-q", "-g", "0.5", "-r", str(SR), "-O", "s16", "-T", "wav", "-F", f"{work}/band.wav", FONT, f"{work}/band.mid"], check=True, stdout=subprocess.DEVNULL)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{work}/band.wav", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], check=True, capture_output=True).stdout
    x = np.frombuffer(raw, np.float32).reshape(-1, 2).astype(float)
    n = int(T * SR)
    x = np.vstack([x[:n], np.zeros((max(0, n - len(x)), 2))])
    f = int(.12 * SR)
    x[-f:] *= np.linspace(1, 0, f)[:, None]
    fr = np.fft.rfftfreq(n, 1 / SR)                                                  # phone speakers: less bass, so that the tune carries
    cut = np.interp(np.log2(np.maximum(fr, 10)), np.log2([10, 45, 70, 200, 320, 24000]), [0, .1, .45, .55, 1, 1])
    x = np.fft.irfft(np.fft.rfft(x, axis=0) * cut[:, None], n, axis=0)
    return x * .14 / np.sqrt(np.mean(x ** 2))


def under_voice(x, voc):
    """Room for the words: the whole band dips a little, the band of frequencies that carries speech dips more."""
    w = int(.16 * SR)
    a = np.clip(np.convolve(np.abs(voc), np.ones(w) / w, "same") / .045, 0, 1)
    s = int(.06 * SR)
    a = np.convolve(a, np.ones(s) / s, "same")[:, None]
    f = np.fft.rfftfreq(len(x), 1 / SR)
    lf = np.log2(np.maximum(f, 20))
    mask = np.clip((lf - np.log2(500)) * 1.5, 0, 1) * np.clip((np.log2(6500) - lf) * 1.5, 0, 1)
    mid = np.fft.irfft(np.fft.rfft(x, axis=0) * mask[:, None], len(x), axis=0)
    return (x - mid) * (1 - .38 * a) + mid * (1 - .68 * a)
