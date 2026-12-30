"""Italian Before Italy studio kit (rebuilt 22 Dec 2026). Shared helpers for editorial food animations:
fonts and text, smooth noise, lighting, sprites, paper, sound mixing and Rec.709 encoding.
Kept in /mnt/user-data/outputs/studio so it survives workspace resets."""
import json
import math
import os
import subprocess
import wave

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, SR = 1080, 1920, 30, 48000
IVORY = (247, 240, 225)
NAVY = (24, 36, 82)
INK = (26, 38, 92)
EMPH = (190, 34, 44)
GOLD = (196, 160, 84)
GREEN = (52, 116, 62)
GREY = (120, 108, 104)
LIGHT = np.array([-0.45, -0.6, 0.66], np.float32)
LIGHT /= np.linalg.norm(LIGHT)

FONTS = {
    "black": "/usr/share/fonts/opentype/inter/Inter-Black.otf",
    "bold": "/usr/share/fonts/opentype/inter/Inter-Bold.otf",
    "semi": "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf",
    "reg": "/usr/share/fonts/opentype/inter/Inter-Regular.otf",
    "serif_it": "/usr/share/fonts/truetype/google-fonts/Lora-Italic-Variable.ttf",
}
_fc = {}


def font(kind, px, wght=None):
    key = (kind, int(px), wght)
    if key not in _fc:
        f = ImageFont.truetype(FONTS[kind], int(px))
        if kind == "serif_it":
            try:
                f.set_variation_by_axes([wght or 480])
            except Exception:
                pass
        _fc[key] = f
    return _fc[key]


_mc = {}


def text_mask(s, kind, px, wght=None):
    """Mask of a line of text with a constant line box (so baselines agree between strings)."""
    key = (s, kind, int(px), wght)
    if key in _mc:
        return _mc[key]
    f = font(kind, px, wght)
    pad = int(px * 0.3)
    asc, desc = f.getmetrics()
    w = int(f.getlength(s)) + 2 * pad
    h = asc + desc + 2 * pad
    im = Image.new("L", (max(1, w), h), 0)
    ImageDraw.Draw(im).text((pad, pad), s, font=f, fill=255)
    m = np.asarray(im, np.float32) / 255
    _mc[key] = (m, pad, f.getlength(s))
    return _mc[key]


def comp(img, m, col, x, y, a=1.0):
    """Composite a coverage mask in one colour at integer-rounded position (x, y)."""
    if a <= 0:
        return
    x, y = int(round(x)), int(round(y))
    h, w = m.shape
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    mm = m[y0 - y:y1 - y, x0 - x:x1 - x][..., None] * a
    reg = img[y0:y1, x0:x1]
    reg[:] = reg * (1 - mm) + np.array(col, np.float32) * mm


def text(img, s, kind, px, col, cx, cy, a=1.0, sx=1.0, sy=1.0, rot=0.0, shadow=None, wght=None):
    m, pad, _ = text_mask(s, kind, px, wght)
    h, w = m.shape
    if sx == 1 and sy == 1 and rot == 0:
        if shadow:
            dx, dy, bl, sa = shadow
            comp(img, cv2.GaussianBlur(m, (0, 0), bl), (20, 14, 10), cx - w / 2 + dx, cy - h / 2 + dy, sa * a)
        comp(img, m, col, cx - w / 2, cy - h / 2, a)
        return
    M = affine(w, h, cx, cy, rot, sx, sy)
    if shadow:
        dx, dy, bl, sa = shadow
        Ms = M.copy()
        Ms[:, 2] += (dx, dy)
        sm = cv2.warpAffine(cv2.GaussianBlur(m, (0, 0), bl), Ms, (W, H))
        comp(img, sm, (20, 14, 10), 0, 0, sa * a)
    comp(img, cv2.warpAffine(m, M, (W, H)), col, 0, 0, a)


def affine(w, h, cx, cy, rot, sx, sy):
    """Sprite (w x h, centred) -> screen: scale, then rotate (degrees), then move to (cx, cy)."""
    r = math.radians(rot)
    c, s = math.cos(r), math.sin(r)
    A = np.array([[c * sx, -s * sy], [s * sx, c * sy]], np.float32)
    t = np.array([cx, cy], np.float32) - A @ np.array([w / 2, h / 2], np.float32)
    return np.hstack([A, t[:, None]]).astype(np.float32)


def blit(img, spr, cx, cy, rot=0.0, sx=1.0, sy=1.0, alpha=1.0):
    """Composite a premultiplied RGBA float sprite; only the touched region is warped."""
    if alpha <= 0:
        return
    h, w = spr.shape[:2]
    M = affine(w, h, cx, cy, rot, sx, sy)
    corners = np.array([[0, 0, 1], [w, 0, 1], [0, h, 1], [w, h, 1]], np.float32) @ M.T
    x0, y0 = np.floor(corners.min(0)).astype(int) - 2
    x1, y1 = np.ceil(corners.max(0)).astype(int) + 2
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    if x1 <= x0 or y1 <= y0:
        return
    M2 = M.copy()
    M2[:, 2] -= (x0, y0)
    out = cv2.warpAffine(spr, M2, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
    a = out[..., 3:4] * alpha
    reg = img[y0:y1, x0:x1]
    reg[:] = reg * (1 - a) + out[..., :3] * alpha


def noise2(shape, scale, seed):
    """Smooth value noise with unit standard deviation (feature size ~ scale px)."""
    h, w = shape
    rng = np.random.default_rng(seed)
    gh, gw = max(2, int(h / max(scale, 0.5)) + 2), max(2, int(w / max(scale, 0.5)) + 2)
    g = rng.standard_normal((gh, gw)).astype(np.float32)
    out = cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC)
    if scale < 2:
        out = rng.standard_normal((h, w)).astype(np.float32)
        out = cv2.GaussianBlur(out, (0, 0), max(0.3, scale * 0.5))
    return (out - out.mean()) / (out.std() + 1e-6)


def shade(height, col, amb=0.62, dif=0.45, spec=0.5, shin=40):
    gy, gx = np.gradient(cv2.GaussianBlur(height.astype(np.float32), (0, 0), 1.0))
    n = np.dstack([-gx, -gy, np.ones_like(gx)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    lam = np.clip(n @ LIGHT, 0, 1)
    half = LIGHT + np.array([0, 0, 1], np.float32)
    half /= np.linalg.norm(half)
    sp = np.clip(n @ half, 0, 1) ** shin * spec
    return np.clip(col * (amb + dif * lam)[..., None] + sp[..., None] * 200, 0, 255)


def premul(rgb, a):
    return np.dstack([rgb * a[..., None], a]).astype(np.float32)


def sstep(a, b, x):
    k = min(1.0, max(0.0, (x - a) / (b - a)))
    return k * k * (3 - 2 * k)


def lerp(a, b, k):
    return a + (b - a) * k


def ease_out_back(x, s=1.4):
    x = min(1.0, max(0.0, x)) - 1
    return 1 + x * x * ((s + 1) * x + s)


def paper(h, w, seed, tone=IVORY, fibre=5.0):
    base = np.zeros((h, w, 3), np.float32) + np.array(tone, np.float32)
    n1 = noise2((h, w), 220, seed) * 1.4
    n2 = noise2((h, w), 1.2, seed + 1) * 1.6
    fib = cv2.GaussianBlur(np.random.default_rng(seed + 2).standard_normal((h, w)).astype(np.float32), (0, 0), 0.6)
    fib = cv2.blur(fib, (9, 1)) * fibre
    return np.clip(base + (n1 + n2 + fib)[..., None], 0, 255)


def vignette(h, w, k=0.1):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = ((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2
    return (1 - k * d)[..., None]


def halftone(h, w, cell, amount):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cx = (xx % cell) - cell / 2
    cy = ((yy + (xx // cell % 2) * cell / 2) % cell) - cell / 2
    r = np.sqrt(cx * cx + cy * cy)
    rad = cell * 0.48 * np.sqrt(np.clip(amount, 0, 1))
    return np.clip(rad - r + 0.5, 0, 1)


# ----------------------------------------------------------------------------------------------- sound
def load_wav(path):
    with wave.open(str(path)) as w:
        sr, n, ch = w.getframerate(), w.getnframes(), w.getnchannels()
        x = np.frombuffer(w.readframes(n), np.int16).astype(np.float32) / 32768
    if ch == 2:
        x = x.reshape(-1, 2).mean(1)
    if sr != SR:
        x = np.interp(np.arange(int(len(x) * SR / sr)) * sr / SR, np.arange(len(x)), x).astype(np.float32)
    return x


def place(track, snd, at, gain=1.0):
    i = int(at * SR)
    if i >= len(track) or i + len(snd) <= 0:
        return
    j = min(len(track), i + len(snd))
    track[max(0, i):j] += snd[max(0, -i):j - i] * gain


def noise_burst(n, seed, lo, hi):
    x = np.random.default_rng(seed).standard_normal(n).astype(np.float32)
    f = np.fft.rfft(x)
    fr = np.fft.rfftfreq(n, 1 / SR)
    f[(fr < lo) | (fr > hi)] = 0
    y = np.fft.irfft(f, n).astype(np.float32)
    return y / (np.abs(y).max() + 1e-6)


def env(n, a, d, k):
    t = np.arange(n) / SR
    return (np.minimum(1, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) * k)).astype(np.float32)


def mix(total, voices, events, music, duck, out_wav):
    """voices: [(array, t)], events: [(array, t, gain)], music: array. Ducks music under voices and in `duck`
    windows; two-pass loudnorm to -14 LUFS, true peak -1.5 dBTP. Also writes <out_wav>.nomusic.wav, the same mix without
    the music, for the copy Instagram's own track goes on (encode() makes it; docs/instagram-music.md)."""
    n = int(total * SR)
    bed = np.zeros(n, np.float32)
    bed[:min(n, len(music))] = music[:n]
    vo = np.zeros(n, np.float32)
    for x, t in voices:
        place(vo, x, t)
    fx = np.zeros(n, np.float32)
    for x, t, g in events:
        place(fx, x, t, g)
    env_ = np.abs(vo)
    env_ = np.convolve(env_, np.ones(4800) / 4800, mode="same")
    g = 1 - 0.55 * np.clip(env_ * 12, 0, 1)
    for a, b, depth in duck:
        i, j = int(a * SR), int(b * SR)
        g[i:j] = np.minimum(g[i:j], 1 - depth)
    g = np.convolve(g, np.ones(2400) / 2400, mode="same")
    fade = np.ones(n, np.float32)
    fade[:int(0.05 * SR)] = np.linspace(0, 1, int(0.05 * SR))
    fade[-int(0.25 * SR):] = np.linspace(1, 0.35, int(0.25 * SR))
    _master(vo * 0.9 + fx * 0.5, out_wav + ".nomusic.wav")
    return _master(bed * 0.30 * g * fade + vo * 0.9 + fx * 0.5, out_wav)


def _master(y, out_wav):
    y = y / (np.abs(y).max() + 1e-6) * 0.6
    raw = out_wav + ".raw.wav"
    st = np.stack([y, y], 1)
    with wave.open(raw, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(st, -1, 1) * 32767).astype(np.int16).tobytes())
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", raw, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json",
                        "-f", "null", "-"], capture_output=True, text=True).stderr
    js = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
    af = ("loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={input_i}:measured_TP={input_tp}:measured_LRA={input_lra}:"
          "measured_thresh={input_thresh}:offset={target_offset}:linear=true,aresample=48000").format(**js)
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", raw, "-af", af, "-ar", "48000", out_wav],
                   check=True)
    return out_wav


def encode(frame_fn, total, out, wav):
    n = int(round(total * FPS))
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-i", wav, "-map", "0:v", "-map", "1:a",
           "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
           "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-color_primaries", "bt709", "-color_trc", "bt709",
           "-colorspace", "bt709", "-color_range", "tv", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
           "-shortest", "-movflags", "+faststart", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    grain = np.random.default_rng(3).standard_normal((4, H, W, 1)).astype(np.float32) * 1.6
    for i in range(n):
        f = frame_fn(i / FPS) + grain[i % 4]
        p.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes())
    p.stdin.close()
    p.wait()
    if os.path.exists(wav + ".nomusic.wav"):     # <out>-clean.mp4: same picture, voice and effects only
        subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", out, "-i", wav + ".nomusic.wav", "-map", "0:v",
                        "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-shortest",
                        "-movflags", "+faststart", out[:-4] + "-clean.mp4"], check=True)


def probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                        "stream=codec_name,width,height,r_frame_rate,color_space,color_primaries,color_transfer,"
                        "sample_rate,channels:format=duration", "-of", "json", path], capture_output=True, text=True)
    return json.loads(r.stdout)


def loudness(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "loudnorm=print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    js = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
    return float(js["input_i"]), float(js["input_tp"])


# ----------------------------------------------------------------------------------------------- delivery safety
LEDGER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "deliveries.json")


def sha256(path):
    import hashlib
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def register_delivery(path, production, version, source):
    """Refuse a file that matches any earlier delivery; stamp version metadata; record it in the ledger."""
    led = json.load(open(LEDGER)) if os.path.exists(LEDGER) else []
    tmp = path + ".tag.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", path, "-map", "0", "-c", "copy",
                    "-metadata", f"title={production} {version}", "-metadata", f"comment=source {os.path.basename(source)}",
                    "-movflags", "+faststart", tmp], check=True)
    os.replace(tmp, path)
    digest = sha256(path)
    for e in led:
        if e["sha256"] == digest:
            raise SystemExit(f"REFUSED: {path} is identical to delivered {e['version']}")
        if e["version"] == version and e["production"] == production:
            raise SystemExit(f"REFUSED: {production} {version} was already delivered")
    led.append({"production": production, "version": version, "sha256": digest, "source": os.path.basename(source)})
    json.dump(led, open(LEDGER, "w"), indent=1)
    return digest
