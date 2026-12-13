"""Procedural sound effects for the motion standard (one sound per on-screen event, never one generic tick).

All synthesized here (filtered noise sweeps, sine/FM partials with envelopes): no samples, no licences needed.
48 kHz mono float32 in [-1, 1]. Kept subtle: the voice is king (the mixer puts this bus at about -6 dB).
"""
import numpy as np

SR = 48000
_rng = np.random.default_rng(1310)


def _t(d):
    return np.arange(int(SR * d)) / SR


def _env(n, a, r, curve=4.0):
    """Attack (s) then exponential release over the rest."""
    x = np.ones(n)
    na = max(1, int(SR * a))
    x[:na] = np.linspace(0, 1, na) ** 0.6
    rest = n - na
    if rest > 0:
        x[na:] = np.exp(-curve * np.linspace(0, 1, rest)) * (1 - np.linspace(0, 1, rest) ** 6)
    return x


def _lowpass(x, cutoff):
    """One-pole low-pass; cutoff may be an array (sweep)."""
    cutoff = np.broadcast_to(np.asarray(cutoff, dtype=float), x.shape)
    a = np.exp(-2 * np.pi * cutoff / SR)
    y = np.empty_like(x)
    s = 0.0
    for i in range(len(x)):            # short sounds only, fine in Python
        s = (1 - a[i]) * x[i] + a[i] * s
        y[i] = s
    return y


def _norm(x, peak):
    m = np.max(np.abs(x)) or 1.0
    return (x / m * peak).astype(np.float32)


def boom():
    """Low cinematic hit: sub sine drop + filtered noise thump."""
    t = _t(1.6)
    f = 70 * np.exp(-t * 2.2) + 32
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(len(t), 0.004, 0, 3.2)
    thump = _lowpass(_rng.standard_normal(len(t)), 900 * np.exp(-t * 9) + 80) * _env(len(t), 0.002, 0, 9)
    return _norm(sub + 0.8 * thump, 0.9)


def ding(pitch=1568.0, length=0.9):
    """Message ding: two bright FM partials."""
    t = _t(length)
    mod = np.sin(2 * np.pi * pitch * 2.01 * t) * 0.6 * np.exp(-t * 8)
    x = np.sin(2 * np.pi * pitch * t + mod) + 0.45 * np.sin(2 * np.pi * pitch * 2.0 * t) * np.exp(-t * 6)
    return _norm(x * _env(len(t), 0.003, 0, 5.5), 0.55)


def swoop(up=True, length=0.42):
    """'Sent' swoop / avatar jump: band-passed noise sweeping in pitch."""
    t = _t(length)
    sweep = (600 + 5200 * (t / length) ** 1.4) if up else (5800 - 5200 * (t / length) ** 0.8)
    n = _rng.standard_normal(len(t))
    x = _lowpass(n, sweep) - _lowpass(n, sweep * 0.35)
    shape = np.sin(np.pi * np.clip(t / length, 0, 1)) ** 1.5
    return _norm(x * shape, 0.5)


def pen_tick():
    """Pen tick for a checked list item: a short scratch + a tiny click."""
    t = _t(0.16)
    scratch = (_rng.standard_normal(len(t)) - _lowpass(_rng.standard_normal(len(t)), 2500)) * _env(len(t), 0.002, 0, 14)
    click = np.sin(2 * np.pi * 3100 * t) * np.exp(-t * 90)
    return _norm(0.7 * scratch + click, 0.45)


def zip_():
    """Zip for arrows starting: fast rising buzzy sweep."""
    t = _t(0.3)
    f = 300 + 2600 * (t / 0.3) ** 2
    saw = 2 * ((np.cumsum(f) / SR) % 1.0) - 1
    x = _lowpass(saw, 4000) * np.sin(np.pi * t / 0.3) ** 0.8
    return _norm(x, 0.35)


def swell(up=True, length=0.9):
    """Swell: rising (closing) or falling (opening) pad with noise air."""
    t = _t(length)
    base = 220 if up else 330
    f = base * (1 + (0.5 if up else -0.33) * (t / length))
    x = sum(np.sin(2 * np.pi * np.cumsum(f * k) / SR) / k for k in (1, 2, 3))
    air = _lowpass(_rng.standard_normal(len(t)), 1800) * 0.25
    shape = (t / length) ** 1.6 if up else (1 - t / length) ** 1.3
    shape = shape * np.minimum(1, (length - t) / 0.06)
    return _norm((x + air) * shape, 0.45)


def lock_click():
    """Signature end scene locking: two metallic clicks with a low body."""
    t = _t(0.35)
    c1 = np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 160)
    c2 = np.zeros_like(t)
    off = int(SR * 0.045)
    c2[off:] = np.sin(2 * np.pi * 1800 * t[:-off]) * np.exp(-t[:-off] * 120)
    body = np.sin(2 * np.pi * 140 * t) * np.exp(-t * 18)
    noise = _rng.standard_normal(len(t)) * np.exp(-t * 300) * 0.6
    return _norm(c1 + 0.8 * c2 + 0.7 * body + noise, 0.7)


def click():
    """Outro tap click."""
    t = _t(0.09)
    x = np.sin(2 * np.pi * 1200 * t) * np.exp(-t * 140) + _rng.standard_normal(len(t)) * np.exp(-t * 400) * 0.5
    return _norm(x, 0.5)


def whoosh(length=0.6):
    """Screen fill whoosh: wide noise swell, low-passed sweep."""
    t = _t(length)
    n = _rng.standard_normal(len(t))
    x = _lowpass(n, 300 + 5000 * np.sin(np.pi * t / length) ** 2)
    shape = np.sin(np.pi * t / length) ** 2
    return _norm(x * shape, 0.5)


def chime():
    """Final chime: three soft bell partials (major triad)."""
    t = _t(1.8)
    x = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) / (i + 1) for i, (f, d) in
            enumerate([(1046.5, 2.2), (1318.5, 2.6), (1568.0, 3.0), (2093.0, 4.0)]))
    return _norm(x * _env(len(t), 0.005, 0, 2.2), 0.5)


def soft_swell():
    return swell(True, 0.5)


def place(track, sound, at, gain=1.0):
    i = int(at * SR)
    if i < 0:
        sound, i = sound[-i:], 0
    j = min(len(track), i + len(sound))
    if j > i:
        track[i:j] += sound[: j - i] * gain


def tick():
    """Quiz countdown: a soft wooden tick."""
    t = _t(0.08)
    x = np.sin(2 * np.pi * 1700 * t) * np.exp(-t * 90) + 0.4 * np.sin(2 * np.pi * 900 * t) * np.exp(-t * 60)
    return _norm(x, 0.35)


def reveal():
    """Quiz answer revealed: bright pluck up a fifth."""
    t = _t(0.7)
    x = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, d in ((880, 6), (1318.5, 5), (1760, 7)))
    return _norm(x * _env(len(t), 0.004, 0, 4), 0.5)


def card_in():
    """Listen card arriving: short airy swell."""
    return swell(True, 0.35)
