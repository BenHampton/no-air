#!/usr/bin/env python3
"""Synthesises the placeholder sounds of the crash intro into assets/audio/intro/.

Standard library only. The output is deterministic (seeded), so re-running it
rewrites identical files:

    python3 tools/audio/make_intro_sounds.py

All sounds are mono 16-bit PCM at 22.05 kHz. hull_rumble.wav, klaxon.wav and
proximity_alarm.wav are seamless loops.
"""

import math
import random
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # keep __pycache__ out of the repo
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (  # noqa: E402
    AUDIO_DIR, SAMPLE_RATE, band_pass, fade_edges, low_pass, make_loop, mix_into, silence, thud, white_noise,
    write_wav,
)

RUMBLE_SECONDS = 3.0
RUMBLE_CROSSFADE = 0.5
RUMBLE_PEAK = 0.6
# (frequency, gain) of the tones under the rumble. Whole cycles per loop.
RUMBLE_PARTIALS = ((31.0, 1.0), (47.0, 0.5), (62.0, 0.35))
KLAXON_SECONDS = 1.0
KLAXON_WHOOP_SECONDS = 0.62
KLAXON_HZ = (430.0, 760.0)
KLAXON_PEAK = 0.55
PROXIMITY_SECONDS = 0.3
PROXIMITY_BEEP_SECONDS = 0.11
PROXIMITY_HZ = 1480.0
PROXIMITY_PEAK = 0.45
STRIKE_PEAK = 0.8
BREACH_SECONDS = 7.5
IMPACT_SECONDS = 5.0
OUT_DIR = AUDIO_DIR / "intro"


def hull_rumble(rng):
    """The ship shaking, heard through its frame: low noise over a few deep
    tones that swell slowly."""
    n = int(RUMBLE_SECONDS * SAMPLE_RATE)
    noise = make_loop(low_pass(white_noise(rng, RUMBLE_SECONDS + RUMBLE_CROSSFADE), 140.0), RUMBLE_CROSSFADE)
    out = []
    for i in range(n):
        t = i / SAMPLE_RATE
        tone = sum(gain * math.sin(2.0 * math.pi * hz * t) for hz, gain in RUMBLE_PARTIALS)
        # Whole cycles per loop, like the tones.
        swell = 1.0 + 0.25 * math.sin(2.0 * math.pi * t / RUMBLE_SECONDS)
        out.append(tone * 0.25 + noise[i] * 4.0 * swell)
    return out


def klaxon():
    """The cockpit master alarm: one harsh rising whoop, then a gap for the
    rest of the loop."""
    out = silence(KLAXON_SECONDS)
    whoop = []
    phase = 0.0
    for i in range(int(KLAXON_WHOOP_SECONDS * SAMPLE_RATE)):
        u = i / (KLAXON_WHOOP_SECONDS * SAMPLE_RATE)
        phase += 2.0 * math.pi * (KLAXON_HZ[0] + (KLAXON_HZ[1] - KLAXON_HZ[0]) * u) / SAMPLE_RATE
        # Odd harmonics make it a rough square, the sound of a horn driver.
        whoop.append(sum(math.sin(phase * k) / k for k in (1, 3, 5, 7)))
    mix_into(out, fade_edges(whoop, 0.01, 0.03))
    return out


def proximity_alarm():
    """The radar's collision warning: one short high beep and a shorter gap,
    over and over."""
    out = silence(PROXIMITY_SECONDS)
    beep = []
    for i in range(int(PROXIMITY_BEEP_SECONDS * SAMPLE_RATE)):
        t = i / SAMPLE_RATE
        beep.append(math.sin(2.0 * math.pi * PROXIMITY_HZ * t) + 0.3 * math.sin(2.0 * math.pi * PROXIMITY_HZ * 2.0 * t))
    mix_into(out, fade_edges(beep, 0.003, 0.006))
    return out


def hull_strike(rng):
    """Something hitting the hull a long way from the listener: a dull thump
    with the ring filtered off it."""
    out = silence(1.8)
    mix_into(out, thud(rng, 1.6, 48.0, 260.0, ring=0.1))
    mix_into(out, thud(rng, 0.9, 71.0, 320.0), 0.09, 0.5)
    return fade_edges(low_pass(out, 320.0), 0.0, 0.2)


def breach(rng):
    """The hull tearing open and the cabin air leaving through it: a bang,
    then a roar that thins to a hiss and to nothing."""
    out = silence(BREACH_SECONDS)
    mix_into(out, thud(rng, 1.4, 58.0, 900.0, ring=0.35), 0.0, 1.4)
    mix_into(out, thud(rng, 0.7, 120.0, 1800.0, ring=0.3), 0.06, 0.7)

    # The roar narrows and rises as the pressure falls, the way a leak does.
    roar = band_pass(white_noise(rng, BREACH_SECONDS), lambda t: 500.0 + 2600.0 * min(t / 6.0, 1.0), 0.9)
    low = low_pass(white_noise(rng, BREACH_SECONDS), 180.0)
    for i in range(len(out)):
        t = i / SAMPLE_RATE
        flutter = 1.0 + 0.2 * math.sin(2.0 * math.pi * 17.0 * t) * math.exp(-t / 1.5)
        out[i] += (roar[i] * 1.6 * math.exp(-t / 2.6) + low[i] * 9.0 * math.exp(-t / 1.6)) * flutter
    return fade_edges(out, 0.0, 1.0)


def tearing(rng, seconds):
    """Metal dragged and torn: band-passed noise with a wandering pitch,
    broken up by a judder."""
    p1, p2 = rng.uniform(0.0, math.tau), rng.uniform(0.0, math.tau)
    filtered = band_pass(
        white_noise(rng, seconds),
        lambda t: 700.0 + 350.0 * math.sin(2.3 * t + p1) + 200.0 * math.sin(5.1 * t + p2),
        4.0,
    )
    out = []
    for i, x in enumerate(filtered):
        t = i / SAMPLE_RATE
        judder = 0.55 + 0.45 * math.sin(2.0 * math.pi * 23.0 * t + 4.0 * math.sin(6.0 * t))
        out.append(x * judder * math.exp(-t / (seconds * 0.45)))
    return fade_edges(out, 0.01, 0.3)


def impact(rng):
    """The ship hitting the ground, heard from inside it: one huge blow, more
    behind it as the hull ploughs on, metal tearing, and a long low tail."""
    out = silence(IMPACT_SECONDS)
    mix_into(out, thud(rng, 2.2, 38.0, 600.0, ring=0.3), 0.0, 1.6)
    mix_into(out, thud(rng, 1.2, 64.0, 1400.0, ring=0.4), 0.03, 0.9)
    for at, pitch, gain in ((0.42, 52.0, 0.7), (0.95, 44.0, 0.5), (1.7, 58.0, 0.3), (2.3, 41.0, 0.18)):
        mix_into(out, thud(rng, 1.4, pitch, 500.0, ring=0.2), at, gain)
    mix_into(out, tearing(rng, 2.6), 0.25, 0.9)

    tail = low_pass(white_noise(rng, IMPACT_SECONDS), 120.0)
    for i in range(len(out)):
        t = i / SAMPLE_RATE
        out[i] += tail[i] * 6.0 * math.exp(-t / 1.3)
    return fade_edges(out, 0.0, 1.2)


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    rng = random.Random(60)
    write_wav(OUT_DIR / "hull_rumble.wav", hull_rumble(rng), RUMBLE_PEAK)

    write_wav(OUT_DIR / "klaxon.wav", klaxon(), KLAXON_PEAK)

    write_wav(OUT_DIR / "proximity_alarm.wav", proximity_alarm(), PROXIMITY_PEAK)

    rng = random.Random(62)
    write_wav(OUT_DIR / "hull_strike.wav", hull_strike(rng), STRIKE_PEAK)

    rng = random.Random(63)
    write_wav(OUT_DIR / "breach.wav", breach(rng))

    rng = random.Random(64)
    write_wav(OUT_DIR / "impact.wav", impact(rng))


if __name__ == "__main__":
    main()
