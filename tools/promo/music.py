"""A 46-second warm Indian-fusion promo track, synthesised: plucked guitar chords, bass, tabla-like drums, shaker
and a bansuri-like flute melody. 100 bpm so scene changes (every 8 beats) land on the beat."""
import sys
import numpy as np

SR = 44100
BPM = 100
BEAT = 60 / BPM
DUR = 50.4
N = int(SR * DUR)
rng = np.random.default_rng(3)
mix = np.zeros((N, 2))

def note_hz(n):  # MIDI note number to Hz
    return 440.0 * 2 ** ((n - 69) / 12)

def add(sig, start, pan=0.0, gain=1.0):
    i = int(start * SR)
    if i >= N:
        return
    sig = sig[: N - i] * gain
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    mix[i : i + len(sig), 0] += sig * l
    mix[i : i + len(sig), 1] += sig * r

def pluck(freq, dur=1.6, bright=0.5):
    """Karplus-Strong plucked string."""
    n = int(SR * dur)
    period = int(SR / freq)
    buf = rng.uniform(-1, 1, period)
    out = np.empty(n)
    for k in range(n):
        out[k] = buf[k % period]
        buf[k % period] = 0.5 * (buf[k % period] + buf[(k + 1) % period]) * (0.994 + 0.004 * bright)
    return out * np.exp(-np.linspace(0, 3.2, n))

def bass(freq, dur):
    t = np.arange(int(SR * dur)) / SR
    env = np.minimum(1, t / 0.01) * np.exp(-t * 2.2)
    return (np.sin(2 * np.pi * freq * t) + 0.25 * np.sin(4 * np.pi * freq * t)) * env

def dayan(pitch=520, dur=0.35):  # the bright tabla stroke "na"
    t = np.arange(int(SR * dur)) / SR
    tone = np.sin(2 * np.pi * pitch * t) + 0.5 * np.sin(2 * np.pi * pitch * 2.01 * t) + 0.3 * np.sin(2 * np.pi * pitch * 2.98 * t)
    click = rng.normal(0, 1, len(t)) * np.exp(-t * 180)
    return (tone * np.exp(-t * 14) + 0.4 * click) * 0.5

def bayan(dur=0.6):  # the deep tabla stroke "ge", with its pitch bend
    t = np.arange(int(SR * dur)) / SR
    f = 95 + 55 * np.exp(-t * 9)
    phase = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(phase) * np.exp(-t * 6.5) * 0.9

def shaker(dur=0.09):
    t = np.arange(int(SR * dur)) / SR
    noise = rng.normal(0, 1, len(t))
    noise = np.diff(noise, prepend=0)  # brighter
    return noise * np.exp(-t * 60) * 0.12

def flute(freq, dur):
    t = np.arange(int(SR * dur)) / SR
    vib = 1 + 0.006 * np.sin(2 * np.pi * 5.2 * t) * np.minimum(1, t / 0.4)
    phase = 2 * np.pi * np.cumsum(freq * vib) / SR
    tone = np.sin(phase) + 0.18 * np.sin(2 * phase) + 0.06 * np.sin(3 * phase)
    breath = rng.normal(0, 1, len(t)) * 0.035
    env = np.minimum(1, t / 0.08) * np.minimum(1, (dur - t) / 0.18).clip(0)
    return (tone + breath) * env * 0.32

# Chords: D  A  Bm  G (I V vi IV), two bars (8 beats) each
chords = [[62, 66, 69, 74], [61, 64, 69, 73], [62, 66, 71, 74], [62, 67, 71, 74]]
roots = [50, 45, 47, 43]
bar_beats = 8
total_beats = int(DUR / BEAT)

for b in range(total_beats):
    t0 = b * BEAT
    ci = (b // bar_beats) % 4
    chord = chords[ci]
    ending = t0 >= 48.6
    if ending:
        break
    # guitar: arpeggio on 8ths
    for h in range(2):
        n = chord[(b * 2 + h) % 4]
        add(pluck(note_hz(n), 1.4, 0.6), t0 + h * BEAT / 2, pan=-0.35, gain=0.22)
    # bass from 4.8 s
    if t0 >= 4.8 and b % 2 == 0:
        add(bass(note_hz(roots[ci]), BEAT * 1.9), t0, gain=0.45)
    # drums from 9.0 s (scene B), lighter in the owner scene's first bar
    if t0 >= 8.99:
        beat_in_bar = b % 4
        if beat_in_bar in (0, 2):
            add(bayan(), t0, pan=0.1, gain=0.55)
        add(dayan(560 if beat_in_bar % 2 else 520), t0 + BEAT / 2, pan=0.25, gain=0.35)
        if beat_in_bar == 3:
            add(dayan(640, 0.2), t0 + BEAT * 0.75, pan=0.3, gain=0.25)
        for s in range(4):
            add(shaker(), t0 + s * BEAT / 4, pan=0.5, gain=1.0 if s % 2 else 0.6)

# Flute melody: an intro phrase, a phrase over the steps, and a lift for the ending
mel = [
    # (start beat, midi, length in beats)
    (2, 74, 2), (4, 76, 1), (5, 78, 1), (6, 81, 3), (9.5, 78, 1), (10.5, 76, 2.5),
    (16, 78, 1.5), (17.5, 76, 0.5), (18, 74, 2), (20, 73, 1), (21, 74, 1), (22, 76, 3),
    (32, 81, 1.5), (33.5, 79, 0.5), (34, 78, 2), (36, 76, 1), (37, 78, 1), (38, 74, 3),
    (48, 78, 1), (49, 81, 1), (50, 83, 2), (52, 81, 1), (53, 78, 1), (54, 76, 3),
    (68, 74, 1), (69, 76, 1), (70, 78, 2), (72, 81, 2), (74, 83, 1.5), (75.5, 81, 2.5),
]
for start, n, length in mel:
    add(flute(note_hz(n), length * BEAT), start * BEAT, pan=0.2, gain=1.0)

# final chord, ringing out
END = 48.6
for n in [50, 62, 66, 69, 74, 78]:
    add(pluck(note_hz(n), 3.0, 0.8), END + (n % 5) * 0.025, pan=-0.2, gain=0.24)
add(bayan(1.0), END, gain=0.6)
add(flute(note_hz(86), 1.6), END, gain=0.8)

# ---- sound effects, timed to the picture ----
def whoosh(dur=0.9):
    t = np.arange(int(SR * dur)) / SR
    noise = rng.normal(0, 1, len(t))
    # sweep a simple one-pole low-pass from dark to bright and back
    cut = 0.02 + 0.5 * np.sin(np.pi * t / dur) ** 2
    out = np.zeros_like(noise); y = 0.0
    for i in range(len(noise)):
        y += cut[i] * (noise[i] - y); out[i] = y
    return out * np.sin(np.pi * t / dur) ** 2 * 0.5

def click():
    t = np.arange(int(SR * 0.03)) / SR
    return (np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 400) + rng.normal(0, 1, len(t)) * np.exp(-t * 900) * 0.3) * 0.35

def ding():
    out = np.zeros(int(SR * 1.4))
    for k, (f, d) in enumerate([(1318.5, 0.0), (1760.0, 0.14)]):
        t = np.arange(int(SR * 1.2)) / SR
        tone = (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 8)) * np.exp(-t * 3.5)
        i = int(d * SR); out[i:i + len(t)] += tone[: len(out) - i]
    return out * 0.35

def chime():
    out = np.zeros(int(SR * 1.6))
    for k, n in enumerate([74, 78, 81, 86]):
        t = np.arange(int(SR * 1.2)) / SR
        tone = np.sin(2 * np.pi * note_hz(n) * t) * np.exp(-t * 4) + 0.2 * np.sin(4 * np.pi * note_hz(n) * t) * np.exp(-t * 9)
        i = int(k * 0.07 * SR); out[i:i + len(t)] += tone[: len(out) - i]
    return out * 0.22

for at in [7.3, 28.7, 37.5, 42.9]:
    add(whoosh(), at, pan=0.0, gain=0.9)
for at in [12.8, 15.0, 16.0, 17.5, 22.3, 32.2, 34.8]:
    add(click(), at, pan=0.3, gain=1.0)
add(ding(), 30.6, pan=0.25, gain=1.0)
add(ding(), 31.35, pan=0.25, gain=0.7)
for at in [20.2, 35.0]:
    add(chime(), at, pan=0.1, gain=1.0)

# simple room reverb (a few decaying echoes) and gentle compression
wet = np.zeros_like(mix)
for d, g in [(0.031, 0.35), (0.047, 0.3), (0.071, 0.22), (0.113, 0.16), (0.173, 0.1)]:
    k = int(d * SR)
    wet[k:] += mix[:-k] * g
mix = mix + wet * 0.5
mix = np.tanh(mix * 1.4) / np.tanh(1.4)
fade_in = np.minimum(1, np.arange(N) / (SR * 0.4))
fade_out = np.clip((DUR - np.arange(N) / SR) / 0.7, 0, 1)
mix *= (fade_in * fade_out)[:, None]
mix /= np.max(np.abs(mix)) / 0.9
pcm = (mix * 32767).astype(np.int16)

import wave
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('wrote', sys.argv[1], round(N / SR, 1), 's')
