"""Soundtrack for the invite videos, synthesized from scratch (no samples).

An ominous drone in D minor under the whole 8 s, plus magic-card sound effects
in the spirit of a fantasy RPG menu, timed to ad.html:
  0.0–1.1  fade in: rising whoosh, soft low boom as the card arrives
  1.1–2.8  hover: sparse high bell twinkles and air
  2.8–3.9  flip: whoosh up, a fast celesta arpeggio, a bright D-major chime as it lands
  3.9–6.7  the front: twinkles, the drone swells a little
  6.7–7.7  fade out: falling chimes and a whoosh down, everything to silence

    python3 sound.py            → out/sound.wav (48 kHz stereo, 8 s)
    python3 sound.py 10         → out/sound-10s.wav (the 10 s cut: flip at 3.4, fade out at 8.6)
"""
import os
import sys
import wave
import numpy as np

SR = 48000
LEN = 10 if sys.argv[1:] == ['10'] else 8
DUR = float(LEN)
# shifts against the 8 s timeline: the flip moves by FS, the fade out by OS (matches ad.html)
FS = 0.6 if LEN == 10 else 0.0
OS = 1.9 if LEN == 10 else 0.0
N = int(SR * DUR)
t = np.arange(N) / SR
rng = np.random.default_rng(11)
here = os.path.dirname(os.path.abspath(__file__))


def hz(note):
    """'D4' → Hz (sharps only)."""
    names = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
    name, octave = note[:-1], int(note[-1])
    return 440.0 * 2 ** ((names.index(name) + 12 * (octave + 1) - 69) / 12)


def env(a, b, x=t):
    """0 → 1 between a and b, smooth."""
    v = np.clip((x - a) / (b - a), 0, 1)
    return v * v * (3 - 2 * v)


def spectral_filter(sig, lo=None, hi=None):
    """Brick-ish band filter in the frequency domain, with soft edges."""
    F = np.fft.rfft(sig)
    f = np.fft.rfftfreq(len(sig), 1 / SR)
    g = np.ones_like(f)
    if lo: g *= 1 / (1 + (lo / np.maximum(f, 1)) ** 4)
    if hi: g *= 1 / (1 + (f / hi) ** 4)
    return np.fft.irfft(F * g, len(sig))


def sweep_noise(start, end, f0, f1, q=0.35):
    """Noise whose band sweeps from f0 to f1 over [start, end] (short-time slices)."""
    out = np.zeros(N)
    n0, n1 = int(start * SR), int(end * SR)
    seg = 2048
    win = np.hanning(seg * 2)
    for s in range(n0 - seg, n1, seg):
        if s < 0:
            continue
        x = (s + seg - n0) / max(1, n1 - n0)
        fc = f0 * (f1 / f0) ** np.clip(x, 0, 1)
        chunk = rng.standard_normal(seg * 2)
        chunk = spectral_filter(chunk, fc * (1 - q), fc * (1 + q)) * win
        e = min(len(out), s + seg * 2) - s
        out[s:s + e] += chunk[:e]
    shape = env(start, start + (end - start) * 0.6) * (1 - env(start + (end - start) * 0.6, end))
    return out * shape


def bell(at, note, amp=0.3, decay=1.6, bright=1.0):
    """Celesta / glockenspiel-like strike: a few inharmonic partials, fast attack."""
    f = hz(note) if isinstance(note, str) else note
    x = t - at
    on = x >= 0
    xs = np.where(on, x, 0)
    s = np.zeros(N)
    for ratio, a, d in [(1, 1.0, 1.0), (2.0, 0.35 * bright, 0.6), (2.76, 0.22 * bright, 0.45), (5.4, 0.12 * bright, 0.25), (8.93, 0.05 * bright, 0.15)]:
        s += a * np.sin(2 * np.pi * f * ratio * xs) * np.exp(-xs / (decay * d))
    s *= np.minimum(1, xs / 0.002)  # 2 ms attack
    return np.where(on, s, 0) * amp


def boom(at, amp=0.5):
    x = t - at
    xs = np.clip(x, 0, None)
    f = 38 + 50 * np.exp(-xs / 0.12)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.where(x >= 0, np.sin(ph) * np.exp(-xs / 0.9) * np.minimum(1, xs / 0.01), 0) * amp


def pan(sig, p):
    """p in -1..1 → stereo (constant power)."""
    a = (p + 1) * np.pi / 4
    return np.stack([sig * np.cos(a), sig * np.sin(a)])


def reverb(st, seconds=2.8, wet=0.35):
    n = int(seconds * SR)
    out = []
    for ch in range(2):
        ir = rng.standard_normal(n) * np.exp(-np.arange(n) / SR / (seconds / 6.9))
        ir = spectral_filter(ir, 120, 7000)
        ir /= np.sqrt(np.sum(ir ** 2))
        L = N + n
        size = 1 << (L - 1).bit_length()
        y = np.fft.irfft(np.fft.rfft(st[ch], size) * np.fft.rfft(ir, size), size)[:N]
        out.append(st[ch] * (1 - wet) + y * wet * 1.6)
    return np.array(out)


# ---------- the drone (ominous, D minor) ----------
def saw(f, detune=0.0, harmonics=24):
    s = np.zeros(N)
    for k in range(1, harmonics + 1):
        if f * k > 6000:
            break
        s += np.sin(2 * np.pi * f * (1 + detune) * k * t + k) / k
    return s

drone = np.zeros((2, N))
for note, amp, det in [('D1', 0.55, 0), ('D2', 0.35, 0.0021), ('A2', 0.22, -0.0017), ('F2', 0.18, 0.0013), ('D3', 0.10, 0.003)]:
    f = hz(note)
    l = saw(f, det)
    r = saw(f, -det)
    drone += np.array([l, r]) * amp
# dark: keep it low, let it open slightly while the front is up
drone = np.array([spectral_filter(c, 25, 520) for c in drone])
breath = 0.75 + 0.25 * np.sin(2 * np.pi * 0.23 * t)
drone *= breath
# a slow, uneasy semitone rub (D# against D) that creeps in during the hover, then resolves at the flip
rub = saw(hz('D#2'), 0.001, 12)
rub = spectral_filter(rub, 40, 400) * 0.12 * env(1.0, 2.6 + FS) * (1 - env(2.8 + FS, 3.4 + FS))
drone += np.array([rub, rub])
sub = np.sin(2 * np.pi * hz('D1') * t) * 0.35
drone += np.array([sub, sub])
# wind
wind = spectral_filter(rng.standard_normal(N), 180, 900) * (0.06 + 0.04 * np.sin(2 * np.pi * 0.17 * t + 1))
wind2 = spectral_filter(rng.standard_normal(N), 180, 900) * (0.06 + 0.04 * np.sin(2 * np.pi * 0.13 * t))
drone += np.array([wind, wind2])
# high, distant "choir" pad: soft sines with vibrato on A4 / D5 / F5
for note, a, p in [('A4', 0.018, -0.4), ('D5', 0.014, 0.4), ('F5', 0.010, 0.0)]:
    f = hz(note)
    vib = 1 + 0.004 * np.sin(2 * np.pi * 5.2 * t + p)
    pad = np.sin(2 * np.pi * np.cumsum(f * vib) / SR) * a * env(0.6, 3.0)
    drone += pan(pad, p)
drone *= env(0.0, 1.2) * (1 - env(6.6 + OS, 7.8 + OS))

# ---------- sound effects ----------
fx = np.zeros((2, N))

# fade in: rising whoosh, then the card "arrives"
fx += pan(sweep_noise(0.0, 1.15, 300, 4200) * 0.10, -0.3)
fx += pan(boom(0.95, 0.42), 0)
fx += pan(bell(1.0, 'D6', 0.10, 2.2), 0.2) + pan(bell(1.06, 'A6', 0.07, 2.0), -0.2)

# hover: twinkles in D minor pentatonic, high and sparse, panned around the card
TWINKLE = ['D6', 'F6', 'G6', 'A6', 'C7', 'D7', 'F7', 'A7']
for at in np.linspace(1.35, 2.55 + FS, 6 + round(FS / 0.24)):
    fx += pan(bell(at + rng.uniform(-0.03, 0.03), TWINKLE[rng.integers(len(TWINKLE))], 0.045, 0.9, 0.6), rng.uniform(-0.8, 0.8))
air = spectral_filter(rng.standard_normal(N), 5000, 12000) * 0.018 * env(1.1, 1.6) * (1 - env(6.5 + OS, 7.3 + OS))
fx += np.array([air, np.roll(air, 331)])

# flip: whoosh up, then a fast celesta arpeggio climbing as it turns
fx += pan(sweep_noise(2.72 + FS, 3.35 + FS, 500, 6500, 0.4) * 0.16, 0.25)
fx += pan(sweep_noise(2.76 + FS, 3.35 + FS, 380, 5200, 0.4) * 0.12, -0.25)
ARP = ['D5', 'F5', 'A5', 'D6', 'F6', 'A6', 'D7', 'F7', 'A7']
for i, note in enumerate(ARP):
    fx += pan(bell(2.84 + FS + i * 0.048, note, 0.085 - i * 0.004, 1.3), -0.6 + i * 0.15)
# glitter: a rush of tiny random pings
for k in range(26):
    at = 3.05 + FS + k * 0.022 + rng.uniform(0, 0.015)
    fx += pan(bell(at, hz('D7') * 2 ** (rng.integers(0, 12) / 12), 0.018, 0.35, 0.3), rng.uniform(-1, 1))
# it lands: a bright, warm D-major chime (the reveal lifts out of the minor drone)
for note, a, p in [('D5', 0.12, 0), ('F#5', 0.09, -0.35), ('A5', 0.09, 0.35), ('D6', 0.08, 0), ('A6', 0.05, 0.2)]:
    fx += pan(bell(3.72 + FS, note, a, 3.2, 0.8), p)
fx += pan(boom(3.7 + FS, 0.28), 0)

# the front: a few slow twinkles while it's read
FRONT = ['A6', 'F#6', 'D7', 'A6', 'F#6', 'D7', 'A6']
times = np.linspace(4.6 + FS, 6.4 + OS, 4 if LEN == 8 else 7)
for i, at in enumerate(times):
    fx += pan(bell(at, FRONT[i], 0.04, 1.2, 0.5), rng.uniform(-0.7, 0.7))

# fade out: three falling chimes and a whoosh down into the dark
for i, note in enumerate(['A6', 'F6', 'D6']):
    fx += pan(bell(6.75 + OS + i * 0.16, note, 0.07, 1.8), 0.4 - i * 0.4)
fx += pan(sweep_noise(6.7 + OS, 7.7 + OS, 5000, 250) * 0.09, 0)

# ---------- mix ----------
mix = reverb(drone, 3.5, 0.25) * 0.32 + reverb(fx, 2.6, 0.38) * 1.6
mix *= 1 - env(DUR - 0.25, DUR)  # last quarter second fully silent-ready
mix *= 0.89 / np.max(np.abs(mix))  # peak at about -1 dBFS

os.makedirs(os.path.join(here, 'out'), exist_ok=True)
pcm = (mix.T * 32767).astype('<i2')
with wave.open(os.path.join(here, 'out', 'sound.wav' if LEN == 8 else 'sound-10s.wav'), 'wb') as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(pcm.tobytes())
print('out/sound.wav' if LEN == 8 else 'out/sound-10s.wav', mix.shape, 'peak', float(np.max(np.abs(mix))))
