"""Original score for an Align manifesto reel, from the engine's cue list (numpy only).

    python3 -I score.py cues.json out.wav

cues.json = {"bpm", "total", "sections": [{t, m}], "cues": [{t, k, v}], "music": {...}}.
Sections (m) set what plays from t until the next section:
    silent   nothing
    intro    low drone, vinyl crackle, a far-off pad (no drums)
    build    half-time: kick, snare on three, 8th hats, 808 on the root, pad
    break    the drop-out: drone, filtered pad, a heartbeat
    riser    noise riser and a snare roll into whatever comes next
    drop     everything: four-on-the-floor, claps, 16th hats, 808, chord stabs, arp
    outro    pad and chimes, fading
The groove's bar grid starts at the first build/drop section, so cuts land on the beat.
Cue kinds (one-shots): tick, hit, glitch, whoosh, chime, burn, sub, boom, rev (reverse swell into t).
music: {"key": "F#m" | "Dm" | "Am" | "Em" | "Cm", "prog": "dark" | "dream" | "lift", "seed": n, "drop": "four" | "trap"}
"""
import json
import sys
import wave

import numpy as np

SR = 44100
rng = np.random.default_rng(7)

NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8, "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11}


def hz(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)


# ---------- dsp helpers ----------
def fft_filter(x, lo=None, hi=None, slope=6.0):
    """Static band/low/high-pass via FFT mask with soft edges (octaves * slope dB-ish)."""
    n = len(x)
    if n < 16:
        return x
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1 / SR)
    m = np.ones_like(f)
    if hi:
        m *= 1 / (1 + (f / hi) ** slope)
    if lo:
        m *= 1 / (1 + (lo / np.maximum(f, 1e-3)) ** slope)
    return np.fft.irfft(X * m, n)


def stft_sweep(x, cut_fn, kind="lp", win=2048):
    """Time-varying filter: cut_fn(t_seconds_array) -> cutoff Hz per frame."""
    hop = win // 4
    n = len(x)
    pad = np.concatenate([np.zeros(win), x, np.zeros(win)])
    frames = 1 + (len(pad) - win) // hop
    w = np.hanning(win)
    idx = np.arange(win)[None, :] + hop * np.arange(frames)[:, None]
    F = np.fft.rfft(pad[idx] * w, axis=1)
    f = np.fft.rfftfreq(win, 1 / SR)[None, :]
    tc = (np.arange(frames) * hop - win + win / 2) / SR
    c = np.maximum(cut_fn(tc), 20)[:, None]
    m = 1 / (1 + (f / c) ** 6) if kind == "lp" else 1 / (1 + (c / np.maximum(f, 1)) ** 6)
    y = np.fft.irfft(F * m, win, axis=1) * w
    out = np.zeros(len(pad))
    np.add.at(out, idx, y)
    norm = np.zeros(len(pad))
    np.add.at(norm, idx, np.broadcast_to(w * w, idx.shape))
    out /= np.maximum(norm, 1e-3)
    return out[win:win + n]


def env_exp(n, decay):
    t = np.arange(n) / SR
    return np.exp(-t / max(decay, 1e-4))


def saw(freq, n, phase=0.0):
    t = np.arange(n) / SR
    ph = (freq * t + phase) % 1.0
    # gentle band-limit by blending with a sine
    return (2 * ph - 1) * 0.85 + 0.15 * np.sin(2 * np.pi * freq * t)


def supersaw(freqs, n, detune=0.12, voices=5, seed=0):
    r = np.random.default_rng(seed)
    out = np.zeros(n)
    for fq in freqs:
        for v in range(voices):
            d = (v - (voices - 1) / 2) / ((voices - 1) / 2 or 1) * detune
            out += saw(fq * 2 ** (d / 12), n, r.random())
    return out / (len(freqs) * voices) ** 0.5


class Mix:
    def __init__(self, total):
        self.n = int((total + 2.5) * SR)
        self.L = np.zeros(self.n)
        self.R = np.zeros(self.n)
        self.send = np.zeros(self.n)  # reverb send (mono)
        self.duck = np.ones(self.n)   # sidechain from the kick
        self.bus = {k: np.zeros(self.n) for k in ("pad", "bass")}

    def add(self, t, sig, gain=1.0, pan=0.0, verb=0.0, bus=None):
        i = int(t * SR)
        if i >= self.n or i + len(sig) <= 0:
            return
        if i < 0:
            sig = sig[-i:]
            i = 0
        sig = sig[: self.n - i] * gain
        if bus:
            self.bus[bus][i:i + len(sig)] += sig
            return
        a = (pan + 1) * np.pi / 4
        self.L[i:i + len(sig)] += sig * np.cos(a)
        self.R[i:i + len(sig)] += sig * np.sin(a)
        if verb:
            self.send[i:i + len(sig)] += sig * verb


# ---------- instruments ----------
def kick(gain=1.0):
    n = int(0.5 * SR)
    t = np.arange(n) / SR
    f = 45 + 120 * np.exp(-t / 0.035)
    ph = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(ph) * np.exp(-t / 0.28)
    click = fft_filter(rng.standard_normal(n) * np.exp(-t / 0.004), lo=1500) * 0.4
    return np.tanh((body + click) * 1.6) * gain


def snare(gain=1.0, decay=0.16):
    n = int(0.45 * SR)
    t = np.arange(n) / SR
    noise = fft_filter(rng.standard_normal(n), lo=1200, hi=9000) * np.exp(-t / decay)
    tone = np.sin(2 * np.pi * 185 * t) * np.exp(-t / 0.05)
    return (noise * 0.8 + tone * 0.5) * gain


def clap(gain=1.0):
    n = int(0.4 * SR)
    out = np.zeros(n)
    for k, d in enumerate([0, 0.011, 0.022, 0.034]):
        i = int(d * SR)
        m = n - i
        tt = np.arange(m) / SR
        out[i:] += rng.standard_normal(m) * np.exp(-tt / (0.012 if k < 3 else 0.14))
    return fft_filter(out, lo=900, hi=7000) * 0.7 * gain


def hat(gain=1.0, open_=False):
    n = int((0.3 if open_ else 0.06) * SR)
    t = np.arange(n) / SR
    return fft_filter(rng.standard_normal(n), lo=7000) * np.exp(-t / (0.09 if open_ else 0.018)) * gain


def bass808(freq, dur, gain=1.0, glide_from=None):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = np.full(n, freq)
    if glide_from:
        f = freq + (glide_from - freq) * np.exp(-t / 0.06)
    ph = 2 * np.pi * np.cumsum(f) / SR
    e = np.minimum(1, t / 0.004) * np.exp(-t / max(dur * 0.9, 0.2))
    return np.tanh(np.sin(ph) * 2.2) * e * 0.8 * gain


def pad(freqs, dur, bright=1400, gain=1.0, seed=0, attack=0.35):
    n = int(dur * SR)
    t = np.arange(n) / SR
    s = supersaw(freqs, n, detune=0.16, voices=5, seed=seed)
    s = fft_filter(s, hi=bright, slope=4)
    e = np.minimum(1, t / attack) * np.minimum(1, (dur - t) / 0.25).clip(0, 1)
    return s * e * gain


def stab(freqs, gain=1.0, seed=0, bright=3800, dur=0.22):
    n = int(dur * SR)
    t = np.arange(n) / SR
    s = supersaw(freqs, n, detune=0.2, voices=7, seed=seed)
    s = fft_filter(s, hi=bright, slope=4)
    return s * np.minimum(1, t / 0.003) * np.exp(-t / (dur * 0.45)) * gain


def pluck(freq, gain=1.0, dur=0.22):
    n = int(dur * SR)
    t = np.arange(n) / SR
    s = np.sign(np.sin(2 * np.pi * freq * t)) * 0.5 + np.sin(2 * np.pi * freq * 2 * t) * 0.3
    s = fft_filter(s, hi=3200, slope=3)
    return s * np.exp(-t / 0.07) * gain


def lead(freq, dur, gain=1.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    vib = 1 + 0.004 * np.sin(2 * np.pi * 5.5 * t) * np.minimum(1, t / 0.15)
    ph = np.cumsum(freq * vib) / SR
    s = sum(((2 * ((ph * 2 ** (d / 1200) + o) % 1) - 1)) for d, o in ((-9, 0), (0, 0.3), (9, 0.6))) / 3
    s = fft_filter(s, hi=4200, slope=3)
    return s * np.minimum(1, t / 0.01) * np.minimum(1, (dur - t) / 0.05).clip(0, 1) * gain


def bell(freq, gain=1.0, dur=2.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    s = sum(a * np.sin(2 * np.pi * freq * m * t) * np.exp(-t / (dur * d)) for m, a, d in
            [(1, 1, 0.5), (2.76, 0.4, 0.25), (5.4, 0.2, 0.12), (8.9, 0.1, 0.06)])
    return s * np.minimum(1, t / 0.002) * gain


def noise_riser(dur, gain=1.0):
    n = int(dur * SR)
    x = rng.standard_normal(n)
    y = stft_sweep(x, lambda tc: 300 * (12000 / 300) ** np.clip(tc / dur, 0, 1), "lp")
    e = (np.arange(n) / n) ** 2
    return y * e * gain


def whoosh(dur=0.6, gain=1.0):
    n = int(dur * SR)
    x = rng.standard_normal(n)
    y = stft_sweep(x, lambda tc: 400 + 6000 * np.sin(np.pi * np.clip(tc / dur, 0, 1)), "lp")
    return y * np.sin(np.pi * np.arange(n) / n) * gain


def crackle(dur, density=30, gain=1.0):
    n = int(dur * SR)
    out = fft_filter(rng.standard_normal(n), lo=200, hi=3000) * 0.05
    k = int(density * dur)
    pos = rng.integers(0, n - 200, k)
    for p in pos:
        out[p:p + 60] += rng.standard_normal(60) * np.exp(-np.arange(60) / 8) * rng.uniform(0.2, 1)
    return out * gain


def glitch(gain=1.0):
    n = int(0.18 * SR)
    out = np.zeros(n)
    seg = int(0.012 * SR)
    src = np.sign(np.sin(2 * np.pi * 220 * np.arange(seg) / SR)) * 0.5 + rng.standard_normal(seg) * 0.5
    for k in range(0, n - seg, seg):
        if rng.random() < 0.7:
            out[k:k + seg] = src * rng.uniform(0.3, 1) * (1 if rng.random() < 0.5 else -1)
    crushed = np.round(out * 6) / 6
    return fft_filter(crushed, lo=300) * gain


def heartbeat(gain=1.0):
    n = int(0.6 * SR)
    t = np.arange(n) / SR
    def thump(t0, a):
        tt = np.clip(t - t0, 0, None)
        return np.sin(2 * np.pi * (48 + 30 * np.exp(-tt / 0.02)) * tt) * np.exp(-tt / 0.09) * (t >= t0) * a
    return np.tanh((thump(0, 1) + thump(0.22, 0.7)) * 1.5) * gain


def boom(gain=1.0):
    n = int(2.2 * SR)
    t = np.arange(n) / SR
    f = 38 + 60 * np.exp(-t / 0.08)
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.7)
    crash = fft_filter(rng.standard_normal(n), lo=2500) * np.exp(-t / 0.6) * 0.35
    return np.tanh((sub + crash) * 1.4) * gain


# ---------- harmony ----------
PROGS = {  # scale degrees (semitones from tonic) for each bar's chord, minor key
    "dark": [(0, "m"), (8, "M"), (3, "M"), (10, "M")],    # i VI III VII
    "dream": [(0, "m"), (5, "m"), (8, "M"), (7, "m")],    # i iv VI v
    "lift": [(8, "M"), (10, "M"), (0, "m"), (0, "m")],    # VI VII i i
}


def chord(root_midi, q):
    third = 3 if q == "m" else 4
    return [root_midi, root_midi + third, root_midi + 7]


def main():
    cues = json.load(open(sys.argv[1]))
    out = sys.argv[2]
    bpm = cues["bpm"]
    total = cues["total"]
    music = cues.get("music") or {}
    beat = 60 / bpm
    bar = beat * 4
    key = music.get("key", "F#m").rstrip("m")
    tonic = 48 + NOTE[key]  # around C3
    prog = PROGS[music.get("prog", "dark")]
    global rng
    rng = np.random.default_rng(music.get("seed", 7))
    M = Mix(total)

    secs = sorted(cues["sections"], key=lambda s: s["t"]) or [{"t": 0, "m": "build"}]
    bounds = [(s["t"], secs[i + 1]["t"] if i + 1 < len(secs) else total, s["m"]) for i, s in enumerate(secs)]
    grid0 = next((s["t"] for s in secs if s["m"] in ("build", "drop")), 0.0)
    # snap the grid origin: nothing to snap, sections come from beat-timed shots

    def chord_at(t):
        k = int(np.floor((t - grid0) / bar)) % len(prog)
        deg, q = prog[k]
        return tonic + deg, q

    for (a, b, m) in bounds:
        if b - a < 0.05 or m == "silent":
            continue
        if m in ("intro", "break", "outro"):
            # drone + pad, phrase by phrase
            n = int((b - a) * SR)
            t = np.arange(n) / SR
            drone = (np.sin(2 * np.pi * hz(tonic - 12) * t) * 0.5 + np.sin(2 * np.pi * hz(tonic - 5) * t * 1.002) * 0.2)
            fade = np.minimum(1, t / 0.6) * np.minimum(1, (b - a - t) / 0.3).clip(0, 1)
            M.add(a, drone * fade, 0.22 if m != "outro" else 0.15, verb=0.2)
            M.add(a, crackle(b - a, 25), 0.35, pan=0.2)
            # pad chords per bar (or one long one)
            tt = a
            while tt < b - 0.05:
                root, q = chord_at(tt) if m != "intro" else (tonic, "m")
                d = min(bar, b - tt)
                bright = {"intro": 700, "break": 500, "outro": 1600}[m]
                M.add(tt, pad([hz(x) for x in chord(root, q)], d + 0.3, bright=bright, seed=int(tt * 10)), 0.28, verb=0.5, bus="pad" if m == "outro" else None)
                tt += d
            if m == "break":
                hb = a + 0.1
                while hb < b - 0.3:
                    M.add(hb, heartbeat(), 0.55)
                    hb += beat * 2
            if m == "outro":
                for j, iv in enumerate([12, 19, 24, 31, 36]):
                    M.add(a + 0.2 + j * beat / 2, bell(hz(tonic + iv)), 0.12, pan=(j % 2) * 0.6 - 0.3, verb=0.6)
            continue
        if m == "riser":
            M.add(a, noise_riser(b - a), 0.35, verb=0.3)
            # snare roll accelerating
            tt, step = a, beat / 2
            while tt < b - 0.02:
                M.add(tt, snare(decay=0.08), 0.18 + 0.5 * (tt - a) / max(b - a, 0.1))
                step = max(beat / 8, step * 0.82)
                tt += step
            root, q = chord_at(a)
            M.add(a, pad([hz(x) for x in chord(root, q)], b - a, bright=900, attack=b - a), 0.3, verb=0.4)
            continue
        # groove sections: step through 16ths from the grid
        s16 = beat / 4
        k0 = int(np.ceil((a - grid0) / s16 - 1e-6))
        k1 = int(np.ceil((b - grid0) / s16 - 1e-6))
        drop = m == "drop"
        style = music.get("drop", "four")
        for k in range(k0, k1):
            t = grid0 + k * s16
            pos = k % 16
            root, q = chord_at(t)
            ch = chord(root, q)
            if drop:
                kicks = (0, 4, 8, 12) if style == "four" else (0, 7, 10)
                if pos in kicks:
                    M.add(t, kick(), 0.9)
                    i = int(t * SR)
                    d = int(0.28 * SR)
                    M.duck[i:i + d] = np.minimum(M.duck[i:i + d], 0.25 + 0.75 * (np.arange(min(d, M.n - i)) / d) ** 0.7)
                if pos in (4, 12):
                    M.add(t, clap(), 0.55, verb=0.15)
                M.add(t, hat(open_=pos % 4 == 2), 0.16 if pos % 4 == 2 else (0.1 if pos % 2 else 0.14), pan=0.25)
                if pos == 0:
                    M.add(t, bass808(hz(root - 24), bar * 0.95), 0.55, bus="bass")
                if pos in (2, 6, 10, 14):
                    M.add(t, stab([hz(x) for x in ch] + [hz(ch[0] + 12)], seed=k), 0.32, pan=0.0, verb=0.25)
                arp = [ch[0] + 12, ch[1] + 12, ch[2] + 12, ch[1] + 24]
                M.add(t, pluck(hz(arp[k % 4])), 0.1, pan=0.5 if k % 2 else -0.5, verb=0.3)
                if pos == 0:
                    M.add(t, pad([hz(x) for x in ch], bar, bright=2600, seed=k, attack=0.05), 0.2, bus="pad")
                # the hook: a simple topline over each two bars
                HOOK = {0: (2, 0.75), 3: (1, 0.5), 6: (2, 0.5), 8: (0, 1.0), 12: (1, 0.5), 14: (2, 0.5)}
                if pos in HOOK and (k // 16) % 2 == 0 or pos in (0, 6, 8) and (k // 16) % 2 == 1:
                    idx, ln = HOOK.get(pos, (0, 0.75))
                    note = ch[idx] + 24
                    M.add(t, lead(hz(note), beat * ln), 0.13, pan=0.1, verb=0.35)
            else:  # build: half-time trap
                if pos == 0:
                    M.add(t, kick(), 0.5)
                    i = int(t * SR)
                    d = int(0.3 * SR)
                    M.duck[i:i + d] = np.minimum(M.duck[i:i + d], 0.35 + 0.65 * (np.arange(min(d, M.n - i)) / d) ** 0.7)
                if pos == 8:
                    M.add(t, clap(), 0.35, verb=0.3)
                if pos % 2 == 0:
                    M.add(t, hat(), 0.11 if pos % 4 else 0.14, pan=0.3)
                if pos == 0:
                    M.add(t, fft_filter(bass808(hz(root - 12), beat * 2.4), hi=400), 0.25, bus="bass")
                if pos == 0:
                    M.add(t, pad([hz(x) for x in ch], bar, bright=1300, seed=k, attack=0.2), 0.22, bus="pad")
                if pos in (3, 11) and k % 32 >= 16:
                    M.add(t, pluck(hz(ch[2] + 12)), 0.08, pan=-0.4, verb=0.5)

    # one-shots
    for c in cues["cues"]:
        t, k, v = c["t"], c["k"], c.get("v", 1.0) or 1.0
        if k == "tick":
            n = int(0.04 * SR)
            tt = np.arange(n) / SR
            M.add(t, np.sin(2 * np.pi * 2200 * tt) * np.exp(-tt / 0.008) * 0.5 + hat() [:n] * 0.6, 0.25 * v, pan=0.1)
        elif k == "hit":
            M.add(t, boom()[: int(0.9 * SR)] * np.linspace(1, 0, int(0.9 * SR)), 0.4 * v, verb=0.35)
            M.add(t, kick(), 0.6 * v)
        elif k == "boom":
            M.add(t, boom(), 0.8 * v, verb=0.5)
        elif k == "glitch":
            M.add(t, glitch(), 0.35 * v, pan=rng.uniform(-0.5, 0.5))
        elif k == "whoosh":
            M.add(t - 0.3, whoosh(), 0.4 * v, verb=0.3)
        elif k == "chime":
            root = tonic + 24
            for j, iv in enumerate([0, 7, 12, 16, 19, 24]):
                M.add(t + j * 0.07, bell(hz(root + iv), dur=2.5), 0.1 * v, pan=(j % 3 - 1) * 0.5, verb=0.6)
        elif k == "burn":
            M.add(t, crackle(v if v > 0.5 else 2.0, density=120), 0.5, verb=0.1)
            M.add(t, fft_filter(rng.standard_normal(int(2 * SR)), hi=900) * np.linspace(0, 1, int(2 * SR)) ** 0.5 * 0.2, 0.6)
        elif k == "sub":
            M.add(t, bass808(hz(tonic - 24), 1.2, glide_from=hz(tonic - 12)), 0.7 * v)
        elif k == "rev":
            d = v if v > 0.3 else 1.2
            n = int(d * SR)
            x = fft_filter(rng.standard_normal(n), lo=2000) * np.exp(-np.arange(n)[::-1] / SR / 0.35)
            M.add(t - d, x, 0.3, verb=0.4)

    # buses with sidechain
    for name, g in (("pad", 1.0), ("bass", 1.0)):
        sig = M.bus[name] * M.duck * g
        M.L += sig * (0.9 if name == "pad" else 1)
        M.R += sig * (0.9 if name == "pad" else 1)
        if name == "pad":
            M.send += sig * 0.4

    # reverb: FFT convolution with decaying noise (stereo)
    ir_n = int(2.4 * SR)
    tt = np.arange(ir_n) / SR
    for ch, sd in ((M.L, 1), (M.R, 2)):
        ir = np.random.default_rng(sd).standard_normal(ir_n) * np.exp(-tt / 0.55)
        ir = fft_filter(ir, lo=200, hi=7000)
        ir /= np.sqrt((ir ** 2).sum())
        nfft = 1 << int(np.ceil(np.log2(M.n + ir_n)))
        wet = np.fft.irfft(np.fft.rfft(M.send, nfft) * np.fft.rfft(ir, nfft), nfft)[: M.n]
        ch += wet * 0.5

    # silent sections stay silent (cut the tails hard, like the reference's stops)
    for (a, b, m) in bounds:
        if m == "silent":
            i, j = int(a * SR), int(b * SR)
            fade = int(0.04 * SR)
            for ch in (M.L, M.R):
                ch[i:i + fade] *= np.linspace(1, 0, len(ch[i:i + fade]))
                ch[i + fade:j] = 0

    # section dynamics: the build sits back so the drop lands
    SG = {"intro": 0.55, "build": 0.55, "break": 0.5, "riser": 0.8, "drop": 1.0, "outro": 0.6, "silent": 1.0}
    g = np.ones(M.n)
    for (a, b, m) in bounds:
        i0, i1 = int(a * SR), int(b * SR)
        if m == "build":  # ramp up through the build so the drop lands
            g[i0:i1] = np.linspace(0.42, 0.72, max(0, min(i1, M.n) - i0))
        else:
            g[i0:i1] = SG.get(m, 1.0)
    k = int(0.03 * SR)
    g = np.convolve(g, np.ones(k) / k, mode="same")
    M.L *= g
    M.R *= g
    M.L = fft_filter(M.L, lo=32, slope=4)
    M.R = fft_filter(M.R, lo=32, slope=4)
    st = np.stack([M.L, M.R], 1)[: int(total * SR)]
    st /= max(1e-6, np.percentile(np.abs(st), 99.95))
    st = np.tanh(st * 1.1) * 0.89
    fo = int(0.05 * SR)
    st[-fo:] *= np.linspace(1, 0, fo)[:, None]
    pcm = (st * 32767).astype(np.int16)
    with wave.open(out, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


if __name__ == "__main__":
    main()
