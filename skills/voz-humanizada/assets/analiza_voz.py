"""Measure pitch (median and range), brightness and band energy of voice clips.

Run with any Python that has numpy and soundfile.
Usage: python analiza_voz.py <name=file.wav> ...
Prints median pitch (Hz), pitch range (10th-90th percentile, semitones), spectral centroid (Hz)
and the energy of 6 bands relative to the total (dB), used to match EQ.
"""
import sys

import numpy as np
import soundfile as sf

BANDS = [(80, 250), (250, 600), (600, 1500), (1500, 3500), (3500, 7000), (7000, 12000)]


def load(path):
    x, sr = sf.read(path, always_2d=True)
    return x.mean(axis=1).astype(np.float64), sr


def pitch_track(x, sr, frame=0.04, hop=0.01, fmin=70, fmax=300):
    n, h = int(sr * frame), int(sr * hop)
    lo, hi = int(sr / fmax), int(sr / fmin)
    out = []
    rms_all = np.sqrt(np.mean(x ** 2)) + 1e-9
    for i in range(0, len(x) - n, h):
        f = x[i:i + n] * np.hanning(n)
        if np.sqrt(np.mean(f ** 2)) < 0.15 * rms_all:
            continue  # silence or breath
        ac = np.correlate(f, f, "full")[n - 1:]
        ac /= ac[0] + 1e-9
        lag = lo + int(np.argmax(ac[lo:hi]))
        if ac[lag] > 0.45:  # voiced frame
            out.append(sr / lag)
    return np.array(out)


for arg in sys.argv[1:]:
    name, path = arg.split("=", 1)
    x, sr = load(path)
    f0 = pitch_track(x, sr)
    spec = np.abs(np.fft.rfft(x * np.hanning(len(x)))) ** 2
    freqs = np.fft.rfftfreq(len(x), 1 / sr)
    centroid = float((freqs * spec).sum() / spec.sum())
    total = spec[(freqs >= 80) & (freqs < 12000)].sum()
    bands = [10 * np.log10(spec[(freqs >= a) & (freqs < b)].sum() / total + 1e-12) for a, b in BANDS]
    p10, p50, p90 = np.percentile(f0, [10, 50, 90]) if len(f0) else (0, 0, 0)
    rng = 12 * np.log2(p90 / p10) if p10 else 0
    print(f"{name:10} pitch {p50:6.1f} Hz | range {rng:4.1f} st | bright {centroid:6.0f} Hz | bands " +
          " ".join(f"{b:6.1f}" for b in bands))
