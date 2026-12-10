"""Soundtrack for the invite videos, synthesized from scratch (no samples, no borrowed melody).

Built the way fantasy-RPG title screens and menus are: a slow piano arpeggio in a
minor key over a soft synth-choir pad with a faint ocean wash, and only three
UI-style sounds, each clean and short:

  card appears  a soft upward "menu open" shimmer
  flip          a quiet whoosh as it turns
  it lands      the "confirm": two crystal notes (B5 → E6) and a tiny glint

The chords move Em → Cmaj7 → G → D → Em, and the lift to G lands with the reveal.

    python3 sound.py        → out/sound.wav      (8 s cut: flip 2.8, fade out 6.7)
    python3 sound.py 10     → out/sound-10s.wav  (10 s cut: flip 3.4, fade out 8.6)
    STYLE=sparkle python3 sound.py 10 → out/sound-10s-sparkle.wav (other sets: crisp, sparkle, soft, gong, hum;
                                          the default, final, is the approved one)
"""
import os
import sys
import wave
import numpy as np

SR = 48000
LEN = 10 if sys.argv[1:] == ['10'] else 8
DUR = float(LEN)
FLIP = 3.4 if LEN == 10 else 2.8   # matches ad.html
OUT = 8.6 if LEN == 10 else 6.7
LAND = FLIP + 0.88                 # the card settles face up
N = int(SR * DUR)
t = np.arange(N) / SR
rng = np.random.default_rng(5)
here = os.path.dirname(os.path.abspath(__file__))

NAMES = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']


def hz(note):
    name, octave = note[:-1], int(note[-1])
    return 440.0 * 2 ** ((NAMES.index(name) + 12 * (octave + 1) - 69) / 12)


def env(a, b, x=t):
    v = np.clip((x - a) / (b - a), 0, 1)
    return v * v * (3 - 2 * v)


def band(sig, lo=None, hi=None):
    F = np.fft.rfft(sig)
    f = np.fft.rfftfreq(len(sig), 1 / SR)
    g = np.ones_like(f)
    if lo: g *= 1 / (1 + (lo / np.maximum(f, 1)) ** 4)
    if hi: g *= 1 / (1 + (f / hi) ** 4)
    return np.fft.irfft(F * g, len(sig))


def pan(sig, p):
    a = (p + 1) * np.pi / 4
    return np.stack([sig * np.cos(a), sig * np.sin(a)])


def note_at(at, length=None):
    """time since `at` (0 before it) and a mask."""
    x = t - at
    on = x >= 0
    if length is not None:
        on &= x < length
    return np.where(on, x, 0), on


def piano(at, note, vel=0.5):
    """Soft felt piano: a few slightly stretched partials, quick hammer, long decay."""
    f = hz(note)
    x, on = note_at(at, 4.0)
    s = np.zeros(N)
    for k, a in [(1, 1.0), (2, 0.42), (3, 0.18), (4, 0.09), (5, 0.04)]:
        fk = f * k * (1 + 0.0004 * k * k)
        s += a * np.sin(2 * np.pi * fk * x) * np.exp(-x * (0.9 + 0.55 * k) * (f / 300) ** 0.3)
    s *= np.minimum(1, x / 0.004)
    return np.where(on, s, 0) * vel * 0.16


def crystal(at, note, amp):
    """Clean glassy bell for the confirm: mostly the fundamental, a whisper of overtones."""
    f = hz(note)
    x, on = note_at(at, 3.0)
    s = (np.sin(2 * np.pi * f * x) * np.exp(-x / 0.9)
         + 0.22 * np.sin(2 * np.pi * f * 2 * x) * np.exp(-x / 0.35)
         + 0.07 * np.sin(2 * np.pi * f * 3.01 * x) * np.exp(-x / 0.18))
    s *= np.minimum(1, x / 0.0015)
    return np.where(on, s, 0) * amp


def reverb(st, seconds, wet):
    n = int(seconds * SR)
    out = []
    for ch in range(2):
        ir = rng.standard_normal(n) * np.exp(-np.arange(n) / SR / (seconds / 6.9))
        ir = band(ir, 150, 6500)
        ir /= np.sqrt(np.sum(ir ** 2))
        size = 1 << (N + n - 1).bit_length()
        y = np.fft.irfft(np.fft.rfft(st[ch], size) * np.fft.rfft(ir, size), size)[:N]
        out.append(st[ch] * (1 - wet) + y * wet * 1.5)
    return np.array(out)


# ---------- music ----------
# chord changes: Em, Cmaj7 halfway to the landing, G on the landing, D halfway to the fade, Em to close
cuts = [0.0, LAND / 2, LAND, LAND + (OUT - LAND) / 2, OUT, DUR]
CHORDS = [
    ['E2', 'B2', 'E3', 'G3', 'B3', 'G3'],    # Em
    ['C2', 'G2', 'E3', 'G3', 'B3', 'G3'],    # Cmaj7
    ['G2', 'D3', 'G3', 'B3', 'D4', 'B3'],    # G
    ['D2', 'A2', 'F#3', 'A3', 'D4', 'A3'],   # D
    ['E2', 'B2', 'E3', 'G3', 'B3', 'G3'],    # Em
]
PADS = [['E3', 'B3', 'G4'], ['C3', 'G3', 'E4', 'B4'], ['G3', 'D4', 'B4'], ['D3', 'A3', 'F#4'], ['E3', 'B3', 'G4']]

music = np.zeros((2, N))
STEP = 0.34
for c, (a, b) in enumerate(zip(cuts[:-1], cuts[1:])):
    k = 0
    tt = a + 0.05
    while tt < b - 0.05:
        nt = CHORDS[c][k % len(CHORDS[c])]
        vel = 0.75 if k % len(CHORDS[c]) == 0 else 0.45 + 0.08 * rng.random()
        music += pan(piano(tt, nt, vel), -0.25 + 0.5 * ((k % 3) / 2))
        k += 1
        tt += STEP

# choir pad: stacked, slightly detuned sines, slow swell per chord, darker underneath
pad = np.zeros((2, N))
for c, (a, b) in enumerate(zip(cuts[:-1], cuts[1:])):
    shape = (1.0 if c == 0 else env(a - 0.25, a + 0.6)) * (1 - env(b - 0.2, b + 0.6))
    for i, nt in enumerate(PADS[c]):
        f = hz(nt)
        for side, det in ((0, -0.0025), (1, 0.0025)):
            vib = 1 + 0.003 * np.sin(2 * np.pi * (4.6 + i * 0.3) * t + i + side)
            ph = 2 * np.pi * np.cumsum(f * (1 + det) * vib) / SR
            pad[side] += (np.sin(ph) + 0.25 * np.sin(2 * ph) + 0.1 * np.sin(3 * ph)) * shape * 0.035
pad = np.array([band(ch, 90, 2200) for ch in pad])
music += pad

# ocean wash: filtered noise breathing on a slow swell
sea = []
for ch in range(2):
    n = band(rng.standard_normal(N), 250, 2400)
    swell = 0.5 + 0.5 * np.sin(2 * np.pi * t / 6.5 + ch * 0.7 - 1.2)
    sea.append(n * (0.012 + 0.03 * swell ** 2))
music += np.array(sea)

# no fade in or out: the music plays at its level from the first frame to the last

# ---------- three UI sounds ----------
# STYLE picks the sound set (same music under all three):
#   crisp    short bright menu sounds: a cursor "pip", a quick swish, a metallic "shing" confirm
#   sparkle  a crystal sweep, a swish, a fast four-note "bling" up the chord
#   soft     a gentle shimmer, a whoosh, two long crystal notes
#   gong     only one soft singing-bowl gong as the card lands, no music
#   hum      the gong over a faint warm hum
#   final    the faint hum underneath, the crisp pip / swish / shing, and the gong under the landing
STYLE = os.environ.get('STYLE', 'final')  # final is the approved sound
fx = np.zeros((2, N))


def swish(at, length=0.32, amp=0.06, f0=900, f1=6500):
    """quick noise swish whose band rises from f0 to f1"""
    out = np.zeros(N)
    n0 = int(at * SR)
    seg = 1024
    steps = max(1, int(length * SR / seg))
    for i in range(steps):
        fc = f0 * (f1 / f0) ** (i / steps)
        chunk = band(rng.standard_normal(seg * 2), fc * 0.6, fc * 1.5) * np.hanning(seg * 2)
        s0 = n0 + i * seg
        e = min(N, s0 + seg * 2) - s0
        if e > 0: out[s0:s0 + e] += chunk[:e] * np.sin(np.pi * (i + 0.5) / steps) ** 1.5
    return out * amp


def fm_bell(at, f, amp, decay=0.35, ratio=3.5, index=4.0, idx_decay=0.12):
    """FM bell: bright metallic attack that mellows fast, the classic menu 'shing'"""
    x, on = note_at(at, decay * 6)
    I = index * np.exp(-x / idx_decay)
    s = np.sin(2 * np.pi * f * x + I * np.sin(2 * np.pi * f * ratio * x))
    s *= np.exp(-x / decay) * np.minimum(1, x / 0.001)
    return np.where(on, s, 0) * amp


def pip(at, f, amp, length=0.07):
    """cursor blip: a soft triangle-ish tone, very short"""
    x, on = note_at(at, length * 3)
    s = np.sin(2 * np.pi * f * x) + np.sin(2 * np.pi * 3 * f * x) / 9 + np.sin(2 * np.pi * 5 * f * x) / 25
    s *= np.exp(-x / (length / 2.5)) * np.minimum(1, x / 0.002)
    return np.where(on, s, 0) * amp


def glint(at, amp=0.05, length=0.05):
    x, on = note_at(at, length)
    g = band(rng.standard_normal(N), 7000, 14000)
    return np.where(on, g * np.exp(-x / (length / 4)), 0) * amp


if STYLE in ('crisp', 'final'):
    fx += pan(pip(0.9, hz('B6'), 0.18), 0)
    fx += pan(swish(FLIP + 0.08, 0.3, 0.2 if STYLE == 'final' else 0.10), 0.1)
    fx += pan(fm_bell(LAND, hz('B6'), 0.24), -0.1)
    fx += pan(fm_bell(LAND + 0.045, hz('E7'), 0.15, decay=0.3, index=3.0), 0.1)
    fx += pan(glint(LAND, 0.08), 0)
if STYLE == 'sparkle':
    x, on = note_at(0.85, 0.6)
    f = hz('E6') * 2 ** np.clip(x / 0.15, 0, 1)
    ph = 2 * np.pi * np.cumsum(np.where(on, f, 0)) / SR
    fx += pan(np.where(on, np.sin(ph) * np.exp(-x / 0.18) * np.minimum(1, x / 0.01), 0) * 0.1, -0.1)
    fx += pan(swish(FLIP + 0.08, 0.3, 0.07), 0.1)
    for i, nt in enumerate(['E6', 'G6', 'B6', 'E7']):
        fx += pan(fm_bell(LAND + i * 0.032, hz(nt), 0.11, decay=0.4, ratio=2.0, index=1.5), -0.3 + i * 0.2)
    fx += pan(glint(LAND + 0.1, 0.05, 0.08), 0)
if STYLE in ('gong', 'hum', 'final'):
    # one soft singing-bowl gong as the card lands: inharmonic bowl partials, each a beating pair, felt-mallet attack
    x, on = note_at(LAND - 0.02, 7.0)
    f0 = hz('E3')
    g = np.zeros(N)
    for ratio, a, d in [(1.0, 1.0, 3.6), (2.71, 0.42, 2.4), (5.02, 0.16, 1.4), (7.9, 0.06, 0.8)]:
        for det in (-0.35, 0.35):  # two close tones per partial → the slow shimmer of a bowl
            g += a * np.sin(2 * np.pi * (f0 * ratio + det) * x) * np.exp(-x / d)
    g *= np.minimum(1, x / 0.012)
    g = band(np.where(on, g, 0), 60, 3000) * 0.11
    fx += pan(g, 0)
    if STYLE in ('hum', 'final'):
        # a faint warm hum under everything: E2 and B2, softly beating
        hum = sum(np.sin(2 * np.pi * (hz(nt) + d) * t) for nt in ('E2', 'B2') for d in (-0.2, 0.25))
        hum = band(hum, 50, 400) * (0.02 if STYLE == 'final' else 0.012) * (1 + 0.15 * np.sin(2 * np.pi * 0.2 * t))
        fx += pan(hum, 0)
if STYLE == 'soft':
    x, on = note_at(0.85, 0.9)
    f = hz('E5') * 2 ** np.clip(x / 0.22, 0, 1)
    ph = 2 * np.pi * np.cumsum(np.where(on, f, 0)) / SR
    fx += pan(np.where(on, (np.sin(ph) + 0.3 * np.sin(2 * ph)) * np.exp(-x / 0.32) * np.minimum(1, x / 0.02), 0) * 0.09, -0.1)
    x, on = note_at(FLIP + 0.05, 0.6)
    w = band(rng.standard_normal(N), 700, 5200)
    fx += pan(np.where(on, w * np.sin(np.pi * np.clip(x / 0.5, 0, 1)) ** 2, 0) * 0.055, 0.15)
    fx += pan(crystal(LAND, 'B5', 0.16), -0.12)
    fx += pan(crystal(LAND + 0.065, 'E6', 0.15), 0.12)
    fx += pan(glint(LAND, 0.05), 0)

# ---------- mix ----------
MUSIC = 0.0 if STYLE in ('gong', 'hum', 'final') else 0.22  # gong and hum: no music at all
mix = reverb(music, 3.2, 0.32) * MUSIC + reverb(fx, 2.2, 0.3)  # music well under the sounds: subtle
mix *= np.minimum(1, t / 0.01) * np.minimum(1, (DUR - t) / 0.03)  # declick only
mix *= 0.89 / np.max(np.abs(mix))  # provisional; set to TARGET loudness below
TARGET = -22.0 if STYLE == 'final' else -24.0 if STYLE in ('gong', 'hum') else -19.0  # LUFS: quiet and subtle; most ad audio sits around -14

name = ('sound' if LEN == 8 else 'sound-10s') + ('' if STYLE == 'final' else f'-{STYLE}') + '.wav'
os.makedirs(os.path.join(here, 'out'), exist_ok=True)
with wave.open(os.path.join(here, 'out', name), 'wb') as wv:
    wv.setnchannels(2)
    wv.setsampwidth(2)
    wv.setframerate(SR)
    wv.writeframes((mix.T * 32767).astype('<i2').tobytes())
# measure with ffmpeg's EBU R128 meter and scale the whole track to TARGET
import re, subprocess
path = os.path.join(here, 'out', name)
meas = subprocess.run(['ffmpeg', '-nostats', '-i', path, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
lufs = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', meas)[-1])
mix *= 10 ** ((TARGET - lufs) / 20)
with wave.open(path, 'wb') as wv:
    wv.setnchannels(2)
    wv.setsampwidth(2)
    wv.setframerate(SR)
    wv.writeframes((np.clip(mix, -1, 1).T * 32767).astype('<i2').tobytes())
print('out/' + name, f'{TARGET} LUFS, peak {20 * np.log10(np.max(np.abs(mix))):.1f} dBFS')
