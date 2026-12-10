#!/usr/bin/env python3
"""Original synthesized pad bed (numpy), ducked under narration.
Same recipe family as the Dec 8 brand promos, re-timed for FB Problem Series EP01."""
import json
import numpy as np
from scipy.io import wavfile

SR = 48000
DUR = 53.5
N = int(SR * DUR)
t = np.arange(N) / SR
bed = np.zeros(N)

CHORDS = [
    [110.00, 164.81, 261.63, 329.63],
    [87.31, 174.61, 220.00, 261.63],
    [130.81, 164.81, 196.00, 329.63],
    [98.00, 146.83, 246.94, 293.66],
    [110.00, 164.81, 261.63, 329.63],
    [87.31, 174.61, 220.00, 261.63],
    [130.81, 164.81, 196.00, 329.63],
    [110.00, 164.81, 220.00, 329.63],
]
SEG = DUR / len(CHORDS)

def smoothstep(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)

for ci, freqs in enumerate(CHORDS):
    t0 = ci * SEG
    start = max(0.0, t0 - 1.2); end = min(DUR, t0 + SEG + 1.2)
    i0, i1 = int(start * SR), int(end * SR)
    tt = t[i0:i1]
    env = smoothstep((tt - t0 + 1.2) / 1.6) * (1 - smoothstep((tt - (t0 + SEG - 0.4)) / 1.6))
    seg = np.zeros(i1 - i0)
    for k, f in enumerate(freqs):
        seg += (0.24 / (k + 1)) * np.sin(2 * np.pi * f * tt + 0.3 * k)
        seg += 0.05 * np.sin(2 * np.pi * f * 2 * tt)
    seg *= 0.85 + 0.15 * np.sin(2 * np.pi * 0.07 * tt + ci)
    bed[i0:i1] += seg * env

bed += 0.10 * np.sin(2 * np.pi * 55 * t) + 0.05 * np.sin(2 * np.pi * 110 * t)
shim = (t > 24) * (0.018 * np.sin(2 * np.pi * 523.25 * t) + 0.014 * np.sin(2 * np.pi * 659.25 * t))
bed += shim * (0.6 + 0.4 * np.sin(2 * np.pi * 0.11 * t))

words = json.load(open("display_words.json"))
END_T = words[99]["start"]   # "Follow this page..." (end card)

# ducking: -6 dB under speech
_sp = np.zeros(N)
for w in words:
    _sp[int(w["start"] * SR):int(min(w["end"], DUR) * SR)] = 1.0
_k = int(0.35 * SR)
_sm = np.convolve(_sp, np.ones(_k) / _k, mode="same")
_sm = np.clip(_sm * 1.6, 0, 1)
bed *= (1.0 - 0.5 * _sm)

rng = np.random.default_rng(7)
noise = rng.standard_normal(N)

# riser into the end card + soft impact
r0, r1 = int((END_T - 1.66) * SR), int(END_T * SR)
rt = t[r0:r1] - (END_T - 1.66)
rdur = 1.66
phase = 2 * np.pi * (180 * rt + (2600 - 180) * rt ** 2 / (2 * rdur))
bed[r0:r1] += np.sin(phase) * (rt / rdur) ** 2 * 0.30
bed[r0:r1] += np.convolve(noise[r0:r1], np.ones(12) / 12, mode="same") * (rt / rdur) ** 2 * 0.18
i0 = int(END_T * SR); i1 = int((END_T + 1.04) * SR)
it = t[i0:i1] - END_T
bed[i0:i1] += 0.85 * np.sin(2 * np.pi * 58 * it) * np.exp(-it * 5.5)
bed[i0:i1] += np.convolve(noise[i0:i1], np.ones(60) / 60, mode="same") * np.exp(-it * 11) * 0.5

bed *= smoothstep(t / 1.2)
bed *= 1 - smoothstep((t - (DUR - 1.6)) / 1.6)
peak = np.max(np.abs(bed))
bed = bed / peak * 0.55
stereo = np.stack([bed, bed], axis=1).astype(np.float32)
wavfile.write("music_bed.wav", SR, stereo)
print("bed written; END_T=%.2f peak=%.3f" % (END_T, peak))
