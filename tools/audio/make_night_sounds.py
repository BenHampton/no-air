#!/usr/bin/env python3
"""Synthesises the placeholder night sounds into assets/audio/night/.

Standard library only. The output is deterministic (seeded), so re-running it
rewrites identical files:

    python3 tools/audio/make_night_sounds.py

All sounds are mono 16-bit PCM at 22.05 kHz.
"""

import math
import random
import struct
import wave
from pathlib import Path

SAMPLE_RATE = 22050
PEAK = 0.9
CALL_PEAK = 0.4
OUT_DIR = Path(__file__).resolve().parents[2] / "assets" / "audio" / "night"


def silence(seconds):
    return [0.0] * int(seconds * SAMPLE_RATE)


def low_pass(samples, cutoff):
    """One-pole low-pass filter."""
    a = 1.0 - math.exp(-2.0 * math.pi * cutoff / SAMPLE_RATE)
    out = []
    y = 0.0
    for x in samples:
        y += a * (x - y)
        out.append(y)
    return out


def band_pass(samples, center_at, q):
    """State-variable band-pass whose center frequency is center_at(t)."""
    out = []
    low = 0.0
    band = 0.0
    for i, x in enumerate(samples):
        f = 2.0 * math.sin(math.pi * center_at(i / SAMPLE_RATE) / SAMPLE_RATE)
        low += f * band
        high = x - low - band / q
        band += f * high
        out.append(band)
    return out


def mix_into(target, source, at_seconds=0.0, gain=1.0):
    start = int(at_seconds * SAMPLE_RATE)
    for i, x in enumerate(source):
        if start + i >= len(target):
            break
        target[start + i] += x * gain


def fade_edges(samples, attack, release):
    n = len(samples)
    a = int(attack * SAMPLE_RATE)
    r = int(release * SAMPLE_RATE)
    for i in range(min(a, n)):
        samples[i] *= i / a
    for i in range(min(r, n)):
        samples[n - 1 - i] *= i / r
    return samples


def thud(rng, seconds, pitch, noise_cutoff, ring=0.0):
    """A hit: a decaying low noise burst over a falling sine, with an optional
    metallic ring for hull strikes."""
    n = int(seconds * SAMPLE_RATE)
    noise = low_pass([rng.uniform(-1.0, 1.0) for _ in range(n)], noise_cutoff)
    out = []
    phase = 0.0
    for i in range(n):
        t = i / SAMPLE_RATE
        # The pitch drops quickly from 1.8x to 1x, like a struck panel settling.
        phase += 2.0 * math.pi * pitch * (1.0 + 0.8 * math.exp(-t / 0.03)) / SAMPLE_RATE
        body = math.sin(phase) * math.exp(-t / 0.22)
        burst = noise[i] * 9.0 * math.exp(-t / 0.07)
        metal = ring * math.exp(-t / 0.35) * (
            math.sin(2.0 * math.pi * pitch * 2.76 * t)
            + 0.6 * math.sin(2.0 * math.pi * pitch * 5.4 * t)
            + 0.35 * math.sin(2.0 * math.pi * pitch * 8.93 * t)
        )
        out.append(body + burst + metal)
    return fade_edges(out, 0.002, 0.05)


def scrape(rng, seconds, low_hz, high_hz, grain_hz):
    """Something dragged along metal: band-passed noise whose pitch and
    loudness wander, broken up by a stick-slip judder."""
    n = int(seconds * SAMPLE_RATE)
    noise = [rng.uniform(-1.0, 1.0) for _ in range(n)]
    p1, p2, p3 = (rng.uniform(0.0, math.tau) for _ in range(3))
    mid = (low_hz + high_hz) / 2.0
    span = (high_hz - low_hz) / 2.0

    def center(t):
        return mid + span * (0.6 * math.sin(1.9 * t + p1) + 0.4 * math.sin(4.3 * t + p2))

    filtered = band_pass(noise, center, 5.0)
    out = []
    for i, x in enumerate(filtered):
        t = i / SAMPLE_RATE
        swell = 0.55 + 0.45 * math.sin(2.7 * t + p3)
        judder = 0.6 + 0.4 * math.sin(2.0 * math.pi * grain_hz * t + 3.0 * math.sin(7.0 * t))
        out.append(x * swell * judder)
    return fade_edges(out, 0.15, 0.5)


def call(rng, seconds, start_hz, peak_hz, end_hz):
    """A distant call: a low tone that rises, wavers and falls away."""
    n = int(seconds * SAMPLE_RATE)
    breath = low_pass([rng.uniform(-1.0, 1.0) for _ in range(n)], 500.0)
    out = []
    phase = 0.0
    for i in range(n):
        t = i / SAMPLE_RATE
        u = t / seconds
        if u < 0.35:
            pitch = start_hz + (peak_hz - start_hz) * (u / 0.35)
        else:
            pitch = peak_hz + (end_hz - peak_hz) * ((u - 0.35) / 0.65) ** 1.5
        # The waver deepens as the call goes on.
        pitch *= 1.0 + (0.01 + 0.035 * u) * math.sin(2.0 * math.pi * 5.3 * t)
        phase += 2.0 * math.pi * pitch / SAMPLE_RATE
        tone = sum(math.sin(phase * h) / h ** 1.3 for h in range(1, 7))
        out.append(tone + breath[i] * 0.8)
    return fade_edges(low_pass(out, 900.0), 0.6, 1.2)


def skitter(rng, seconds, taps):
    """Loose rock knocked down a slope: irregular, quickening taps."""
    out = silence(seconds)
    t = 0.05
    gap = 0.3
    for _ in range(taps):
        n = int(0.09 * SAMPLE_RATE)
        center_hz = rng.uniform(700.0, 1900.0)
        tap = band_pass([rng.uniform(-1.0, 1.0) for _ in range(n)], lambda _t: center_hz, 6.0)
        tap = [x * math.exp(-(i / SAMPLE_RATE) / 0.015) for i, x in enumerate(tap)]
        mix_into(out, tap, t, rng.uniform(0.4, 1.0))
        t += gap * rng.uniform(0.6, 1.3)
        gap *= 0.82
        if t > seconds - 0.1:
            break
    return out


def write_wav(name, samples, level=PEAK):
    """level is the peak after normalising. Sustained sounds get a lower one so
    they are not louder than the short hits."""
    peak = max(abs(x) for x in samples)
    scale = level / peak * 32767.0
    frames = b"".join(struct.pack("<h", int(x * scale)) for x in samples)
    path = OUT_DIR / name
    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(SAMPLE_RATE)
        wav.writeframes(frames)
    print(f"{path.name}: {len(samples) / SAMPLE_RATE:.2f} s")


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    rng = random.Random(1)
    write_wav("hull_bang_1.wav", thud(rng, 1.4, 86.0, 420.0, ring=0.12))

    rng = random.Random(2)
    double = silence(1.8)
    mix_into(double, thud(rng, 1.2, 104.0, 500.0, ring=0.15))
    mix_into(double, thud(rng, 1.2, 96.0, 500.0, ring=0.15), 0.31, 0.8)
    write_wav("hull_bang_2.wav", double)

    rng = random.Random(3)
    write_wav("hull_scrape_1.wav", scrape(rng, 2.6, 500.0, 1500.0, 31.0))

    rng = random.Random(4)
    write_wav("hull_scrape_2.wav", scrape(rng, 3.4, 300.0, 900.0, 19.0))

    rng = random.Random(5)
    write_wav("surface_call_1.wav", call(rng, 3.6, 78.0, 112.0, 70.0), CALL_PEAK)

    rng = random.Random(6)
    write_wav("surface_call_2.wav", call(rng, 4.4, 96.0, 104.0, 52.0), CALL_PEAK)

    rng = random.Random(7)
    distant = silence(2.2)
    mix_into(distant, thud(rng, 1.6, 58.0, 260.0))
    mix_into(distant, thud(rng, 1.6, 52.0, 200.0), 0.42, 0.35)
    write_wav("surface_thud_1.wav", distant)

    rng = random.Random(8)
    write_wav("surface_skitter_1.wav", skitter(rng, 2.4, 14))


if __name__ == "__main__":
    main()
