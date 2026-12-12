#!/usr/bin/env python3
"""Synthesises the placeholder night sounds into assets/audio/night/.

Standard library only. The output is deterministic (seeded), so re-running it
rewrites identical files:

    python3 tools/audio/make_night_sounds.py

All sounds are mono 16-bit PCM at 22.05 kHz.
"""

import math
import random
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # keep __pycache__ out of the repo
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (  # noqa: E402
    AUDIO_DIR, SAMPLE_RATE, band_pass, fade_edges, low_pass, mix_into, silence, thud, write_wav,
)

CALL_PEAK = 0.4
OUT_DIR = AUDIO_DIR / "night"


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


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    rng = random.Random(1)
    write_wav(OUT_DIR / "hull_bang_1.wav", thud(rng, 1.4, 86.0, 420.0, ring=0.12))

    rng = random.Random(2)
    double = silence(1.8)
    mix_into(double, thud(rng, 1.2, 104.0, 500.0, ring=0.15))
    mix_into(double, thud(rng, 1.2, 96.0, 500.0, ring=0.15), 0.31, 0.8)
    write_wav(OUT_DIR / "hull_bang_2.wav", double)

    rng = random.Random(3)
    write_wav(OUT_DIR / "hull_scrape_1.wav", scrape(rng, 2.6, 500.0, 1500.0, 31.0))

    rng = random.Random(4)
    write_wav(OUT_DIR / "hull_scrape_2.wav", scrape(rng, 3.4, 300.0, 900.0, 19.0))

    rng = random.Random(5)
    write_wav(OUT_DIR / "surface_call_1.wav", call(rng, 3.6, 78.0, 112.0, 70.0), CALL_PEAK)

    rng = random.Random(6)
    write_wav(OUT_DIR / "surface_call_2.wav", call(rng, 4.4, 96.0, 104.0, 52.0), CALL_PEAK)

    rng = random.Random(7)
    distant = silence(2.2)
    mix_into(distant, thud(rng, 1.6, 58.0, 260.0))
    mix_into(distant, thud(rng, 1.6, 52.0, 200.0), 0.42, 0.35)
    write_wav(OUT_DIR / "surface_thud_1.wav", distant)

    rng = random.Random(8)
    write_wav(OUT_DIR / "surface_skitter_1.wav", skitter(rng, 2.4, 14))


if __name__ == "__main__":
    main()
