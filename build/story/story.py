"""Build a Fox story Reel (house standard, owner 30 Dec 2026). Guide: build/story/README.md

    bash build/setup_voice.sh && source ~/voice-tools/env.sh
    python3 build/story/story.py audio  EPISODE_DIR CLIPS_DIR WORK_DIR     voices, music, effects, timeline; prints every start and end
    python3 build/story/story.py stills EPISODE_DIR CLIPS_DIR WORK_DIR 0,1.5,3
    python3 build/story/story.py all    EPISODE_DIR CLIPS_DIR WORK_DIR     film, music-free copy, cover, contact sheet, checks

WORK_DIR must be outside the repo: it holds Pietro's recordings.
"""
import glob
import json
import os
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [HERE, os.path.dirname(HERE), os.path.join(os.path.dirname(HERE), "motion")]
import band  # noqa: E402
import music  # noqa: E402
import sfx  # noqa: E402
import voice  # noqa: E402

SR = 48000
voice.SPEED = 1.06                                   # the Fox speaks a little faster than the old narrator
voice.EXTRA_LEXICON.setdefault("wanted", "w ˈ ɑ n t ᵻ d")


def sh(*cmd, **k):
    return subprocess.run(cmd, check=True, **k)


def load(path, gain=1.0):
    raw = sh("ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-", capture_output=True).stdout
    x = np.frombuffer(raw, np.float32).copy()
    env = np.convolve(np.abs(x), np.ones(480) / 480, "same")
    i = np.where(env > 0.02 * env.max() + .001)[0]
    x = x[max(0, i[0] - 900):i[-1] + 1800]
    return np.clip(x * .16 / np.sqrt(np.mean(x[np.abs(x) > .02] ** 2)) * gain, -.95, .95)


def sound(name):
    def tone(parts, dec, length):
        q = np.arange(int(SR * length)) / SR
        return sum(a * np.sin(2 * np.pi * f * q) for f, a in parts) * np.exp(-q * dec)
    if name == "coin":
        return tone([(2093, .4), (2794, .24)], 13, .35)
    if name == "kaching":
        x = tone([(2637, .35), (3520, .25), (5274, .14)], 5, .9)
        m = int(.09 * SR)
        x[:m] += np.random.default_rng(2).normal(0, .35, m) * np.exp(-np.linspace(0, 5, m))
        return x
    if name == "rewind":
        q = np.arange(int(SR * .75)) / SR
        f = 500 + 1900 * np.abs(np.sin(q * 19))
        noise = np.random.default_rng(3).normal(0, 1, len(q))
        return (.14 * np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) + .12 * noise) * np.sin(np.pi * q / .75)
    table = {"boom": sfx.boom, "whoosh": lambda: sfx.whoosh(.45), "pop": lambda: music.sfx("pop"), "tick": sfx.tick,
             "ding": sfx.ding, "swoop_up": lambda: sfx.swoop(True), "swoop_down": lambda: sfx.swoop(False),
             "lock_click": sfx.lock_click, "chime": sfx.chime, "reveal": sfx.reveal}
    if name not in table:
        raise SystemExit(f"unknown effect {name}: use coin, kaching, rewind or {', '.join(table)}")
    return table[name]()


def when(expr, E):
    """'n2.end-0.1', 'c1+0.3' or '4.2' -> seconds."""
    m = re.fullmatch(r"([nc]\d+)(\.end)?([+-][\d.]+)?", expr)
    if not m:
        return float(expr)
    return E[m[1]][1 if m[2] else 0] + float(m[3] or 0)


def score(T, cfg, E):
    """Fallback only (see band.py). Original sneaky pizzicato and walking bass, synthesised here. Vary bpm (108 to 124) and semitones (-4 to 4) per episode."""
    n, b, k = int(T * SR), 60 / cfg.get("bpm", 116), 2 ** (cfg.get("semitones", 0) / 12)
    m, rng, cache = np.zeros(n + SR * 2), np.random.default_rng(4), {}
    late = when(cfg["drums_from"], E) if cfg.get("drums_from") else 0

    def pz(note, length):
        if (note, length) not in cache:
            x = music.pluck(music.hz(note) * k, length, .35, np.random.default_rng(1))
            cache[note, length] = x * np.exp(-np.linspace(0, 3, len(x)))
        return cache[note, length]

    def snap():
        q = np.arange(int(SR * .12)) / SR
        return np.diff(rng.normal(0, 1, len(q)), prepend=0) * np.exp(-q * 60) * .35 + np.sin(9425 * q) * np.exp(-q * 70) * .3
    bars = [(["A2", "C3", "E3", "D#3"], ["A4", "C5", "E5", "D#5"]), (["A2", "E3", "G3", "F#3"], ["C5", "A4", "E5", "G5"]),
            (["D3", "F3", "A3", "G#3"], ["D5", "F5", "A5", "G#5"]), (["E3", "G#3", "B3", "G#3"], ["E5", "D5", "B4", "G#4"])]
    t, j = 0.0, 0
    while t < T:
        lo, hi = bars[j % 4]
        for i in range(4):
            sfx.place(m, pz(lo[i], .55), t + i * b, .9)
            if i % 2:
                sfx.place(m, snap(), t + i * b, .5)
            if t > late:
                sfx.place(m, music.kick(), t + i * b, .45)
            sfx.place(m, music.hat(rng, vel=.6), t + (i + .66) * b, .45)
        for i, p in enumerate([0, 1, 2, 3] if j % 2 else [0, 2, 1]):
            sfx.place(m, pz(hi[p], .35), t + [.66, 1.66, 2.0, 3.66][i] * b, .55)
        t, j = t + 4 * b, j + 1
    m = m[:n] / np.abs(m).max()
    f = int(.6 * SR)
    m[-f:] *= np.linspace(1, 0, f)
    return m


def measure(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-vn", "-af", "loudnorm=print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    js = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
    return float(js["input_i"]), float(js["input_tp"])


MUSIC = 1.35                                         # loudness of the band against the voices


def level(x):
    """Loudness of the spoken parts."""
    y = x[np.abs(x) > .02]
    return float(np.sqrt(np.mean(y ** 2)))


def master(x, out):
    """-14 LUFS with true peak under -1 dBTP: gain and an oversampled limiter, repeated until it lands. x is mono or (n, 2) stereo."""
    x.astype(np.float32).tofile(out + ".f32")
    gain = 0.0
    for _ in range(6):
        sh("ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", str(x.ndim), "-i", out + ".f32", "-af",
           f"volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.8:attack=2:release=60:level=false,aresample=48000",
           "-ac", "2", out)
        lufs, _tp = measure(out)
        if abs(lufs + 14) < .15:
            break
        gain += -14 - lufs
    os.remove(out + ".f32")


def audio(ep, clips, work):
    cfg = json.load(open(f"{ep}/episode.json", encoding="utf-8"))
    voice.lexicon_path()
    os.makedirs(f"{work}/v", exist_ok=True)

    def say(item):
        k, text = item
        note = f"{work}/v/{k}.txt"
        if not os.path.exists(note) or open(note).read() != text:
            voice.narrate(text, f"{work}/v/{k}.wav")
            open(note, "w").write(text)
    with ThreadPoolExecutor(2) as ex:
        list(ex.map(say, cfg["narration"].items()))
    V = {k: load(f"{work}/v/{k}.wav") for k in cfg["narration"]}
    V.update({k: load(f"{clips}/{c}.flac", 1.12) for k, c in cfg["clips"].items()})
    if sorted(V) != sorted(k for k, _ in cfg["order"]):
        raise SystemExit("order must list every narration line and clip exactly once")
    t, E = 0.0, {}
    for k, gap in cfg["order"]:
        t += gap
        E[k] = [round(t, 3), round(t + len(V[k]) / SR, 3)]
        t = E[k][1]
    T = round(t + cfg.get("tail", 1.5), 2)
    n = int(T * SR)
    voc, fx = np.zeros(n), np.zeros(n)
    for k in E:
        i = int(E[k][0] * SR)
        voc[i:i + len(V[k])] += V[k][:n - i]
    for name, at, gain in cfg["sfx"]:
        sfx.place(fx, sound(name), when(at, E), gain)
    w = int(.12 * SR)
    g = 1 - .5 * np.clip(np.convolve(np.abs(voc), np.ones(w) / w, "same") / .05, 0, 1)
    for a, b in cfg["music"].get("stops", []):
        g[int(when(a, E) * SR):int(when(b, E) * SR)] *= .05
    g = np.convolve(g, np.ones(1200) / 1200, "same")
    if band.ready():                                 # real instruments that follow the story (band.py)
        m = band.under_voice(band.play(T, cfg["music"], E, when, work), voc) * level(voc) * MUSIC
        master((voc + fx * .75)[:, None] + m, f"{work}/mix.wav")
    else:
        print("WARNING: fluidsynth is missing (run build/setup_voice.sh), so this film gets the old, plainer music")
        master(voc + fx * .75 + score(T, cfg["music"], E) * g * .34, f"{work}/mix.wav")
    master(voc + fx * .75, f"{work}/mix-clean.wav")
    mouth = {}
    for k in cfg["clips"]:
        x, h = np.abs(V[k]), SR // 30
        y = [float(x[i:i + h].mean()) for i in range(0, len(x), h)]
        mouth[k] = [round(min(1, q / np.percentile(y, 92)), 2) for q in y]
    json.dump({"T": T, "E": E, "mouth": mouth}, open(f"{work}/tl.json", "w"))
    for k, (a, b) in E.items():
        print(f"{k:4} {a:6.2f} {b:6.2f}  {cfg['narration'].get(k) or cfg['clips'][k]}")
    print(f"total {T}s")


def render(ep, work, out, mode):
    shutil.rmtree(out, ignore_errors=True)
    sh("node", f"{HERE}/render.js", f"{work}/tl.json", ep, out, mode)


def sheet(src, out, vf):
    sh("ffmpeg", "-v", "error", "-y", *src, "-vf", vf, "-frames:v", "1", out)


def film(work):
    for wav, name in (("mix.wav", "reel.mp4"), ("mix-clean.wav", "reel-clean.mp4")):
        video = (["-framerate", "30", "-i", f"{work}/f/%05d.jpg"] if name == "reel.mp4" else ["-i", f"{work}/reel.mp4"])
        codec = (["-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-crf", "18", "-preset",
                  "medium", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv"]
                 if name == "reel.mp4" else ["-c:v", "copy"])
        sh("ffmpeg", "-v", "error", "-y", *video, "-i", f"{work}/{wav}", "-map", "0:v", "-map", "1:a", *codec, "-c:a", "aac",
           "-b:a", "192k", "-ar", "48000", "-ac", "2", "-shortest", "-movflags", "+faststart", f"{work}/{name}")


def check(ep, work, manifest):
    """Mechanical checks only. Looking at the sheet and scoring the Reel is still your job."""
    cfg, tl, bad = json.load(open(f"{ep}/episode.json", encoding="utf-8")), json.load(open(f"{work}/tl.json")), []
    js = open(f"{ep}/shots.js", encoding="utf-8").read()
    if cfg.get("look") != "3d":
        bad.append('every new Reel is real 3D: set "look": "3d" in episode.json and draw with kit3d.js (owner 31 Dec 2026)')
    if cfg["music"].get("style") not in band.STYLES:
        bad.append(f"music needs a style: {', '.join(band.STYLES)} (README, episode.json)")
    if not 24 <= tl["T"] <= 42:
        bad.append(f"length {tl['T']}s, must be 24 to 42")
    if tl["E"][cfg["order"][0][0]][0] > .2:
        bad.append("the first line must start within 0.2 s")
    ends = sorted(tl["E"].values())
    for (a, b), (x, _) in zip(ends, ends[1:]):
        if x - b > 1.7:
            bad.append(f"{x - b:.1f}s without a voice at {b:.1f}s, at most 1.7")
    if os.path.exists(manifest):
        m = json.load(open(manifest, encoding="utf-8"))["clips"]
        m = m if isinstance(m, dict) else {c["id"]: c for c in m}
        flat = js.replace("*", "")
        for k, c in cfg["clips"].items():
            if c not in m:
                bad.append(f"{c} is not an approved clip")
            elif json.dumps(m[c]["text"], ensure_ascii=False)[1:-1] not in flat and m[c]["text"].replace("'", "\\'") not in flat:
                bad.append(f"{c}: the bubble must show exactly: {m[c]['text']}")
            elif m[c].get("cut_confidence") == "low":
                print(f"NOTE {c} has cut_confidence low: check its start and end")
    else:
        bad.append(f"no clip manifest at {manifest}")
    for name in ("reel.mp4", "reel-clean.mp4"):
        lufs, tp = measure(f"{work}/{name}")
        print(f"{name}: {lufs:.1f} LUFS, true peak {tp:.1f} dBTP, {os.path.getsize(f'{work}/{name}') / 1e6:.1f} MB")
        if abs(lufs + 14) > .7 or tp > -1:
            bad.append(f"{name} loudness out of range")
    for b in bad:
        print("FAIL", b)
    print("checks passed" if not bad else f"{len(bad)} problem(s)")
    return not bad


def main():
    if len(sys.argv) < 5:
        raise SystemExit(__doc__)
    cmd, ep, clips, work = sys.argv[1], sys.argv[2].rstrip("/"), sys.argv[3].rstrip("/"), os.path.abspath(sys.argv[4])
    if os.path.commonpath([work, REPO]) == REPO:
        raise SystemExit("WORK_DIR must be outside the repo: it holds Pietro's recordings")
    if cmd in ("audio", "all"):
        audio(ep, clips, work)
    if cmd == "stills":
        render(ep, work, f"{work}/st", sys.argv[5])
        n = len(glob.glob(f"{work}/st/*.jpg"))
        sheet(["-i", f"{work}/st/%05d.jpg"], f"{work}/stills.jpg", f"scale=400:-1,tile={min(n, 5)}x{-(-n // 5)}")
        print(f"look at {work}/stills.jpg and {work}/st/")
    if cmd == "all":
        render(ep, work, f"{work}/cov", "cover")
        shutil.copy(f"{work}/cov/00000.jpg", f"{work}/cover.jpg")
        render(ep, work, f"{work}/f", "all")
        film(work)
        sheet(["-i", f"{work}/reel.mp4"], f"{work}/sheet.jpg", "fps=2,scale=200:-1,tile=12x7")
        sheet(["-i", f"{work}/cover.jpg"], f"{work}/cover-1x1.jpg", "crop=1080:1080:0:420")
        ok = check(ep, work, os.path.join(os.path.dirname(clips), "clip-manifest.json"))
        print(f"{work}/reel.mp4, reel-clean.mp4, cover.jpg; look at sheet.jpg and cover-1x1.jpg")
        sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
