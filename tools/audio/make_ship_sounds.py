#!/usr/bin/env python3
"""Synthesises the placeholder ship sounds into assets/audio/ship/.

Standard library only. The output is deterministic (seeded), so re-running it
rewrites identical files:

    python3 tools/audio/make_ship_sounds.py

All sounds are mono 16-bit PCM at 22.05 kHz. generator_hum.wav and
generator_alarm.wav are seamless loops.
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

HUM_SECONDS = 2.0
HUM_CROSSFADE = 0.25
HUM_PEAK = 0.5
# (frequency, gain) of each partial. Every frequency is a multiple of
# 1 / HUM_SECONDS, so each sine completes whole cycles and the loop is seamless.
# The pairs half a hertz either side of 55 and 110 Hz beat slowly against them.
HUM_PARTIALS = (
    (55.0, 1.0), (54.5, 0.15), (55.5, 0.15),
    (110.0, 0.5), (110.5, 0.1),
    (165.0, 0.28),
    (220.0, 0.14),
)
ALARM_SECONDS = 1.0
ALARM_HZ = 880.0
ALARM_BEEP_SECONDS = 0.12
ALARM_BEEP_STARTS = (0.0, 0.2)
ALARM_PEAK = 0.5
AIRLOCK_SECONDS = 4.0
AIRLOCK_PEAK = 0.6
OUT_DIR = AUDIO_DIR / "ship"


def hum(rng):
    """The generator running: stacked mains-like harmonics that throb slowly,
    over a bed of low air noise."""
    n = int(HUM_SECONDS * SAMPLE_RATE)
    noise = make_loop(low_pass(white_noise(rng, HUM_SECONDS + HUM_CROSSFADE), 500.0), HUM_CROSSFADE)
    out = []
    for i in range(n):
        t = i / SAMPLE_RATE
        tone = sum(gain * math.sin(2.0 * math.pi * hz * t) for hz, gain in HUM_PARTIALS)
        # Both throb rates are also whole cycles per loop.
        throb = 1.0 + 0.12 * math.sin(2.0 * math.pi * 0.5 * t) + 0.06 * math.sin(2.0 * math.pi * 1.5 * t)
        out.append(tone * throb + noise[i] * 1.2)
    return out


def alarm():
    """Two short beeps, then silence for the rest of the loop."""
    out = silence(ALARM_SECONDS)
    beep = []
    for i in range(int(ALARM_BEEP_SECONDS * SAMPLE_RATE)):
        t = i / SAMPLE_RATE
        beep.append(math.sin(2.0 * math.pi * ALARM_HZ * t) + 0.25 * math.sin(2.0 * math.pi * ALARM_HZ * 3.0 * t))
    fade_edges(beep, 0.004, 0.008)
    for start in ALARM_BEEP_STARTS:
        mix_into(out, beep, start)
    return out


def pump(rng):
    """The pump button: a short dull clunk going down and a lighter one as it
    springs back."""
    out = silence(0.25)
    press = thud(rng, 0.2, 95.0, 700.0, ring=0.08)
    release = thud(rng, 0.12, 170.0, 1200.0, ring=0.05)
    mix_into(out, [x * math.exp(-(i / SAMPLE_RATE) / 0.05) for i, x in enumerate(press)])
    mix_into(out, [x * math.exp(-(i / SAMPLE_RATE) / 0.025) for i, x in enumerate(release)], 0.11, 0.4)
    return fade_edges(out, 0.0, 0.02)


def airlock_cycle(rng):
    """Air moving through the airlock valves: a hiss that swells and fades
    over a low rumble."""
    n = int(AIRLOCK_SECONDS * SAMPLE_RATE)

    def swell(t):
        # Rises quickly, peaks about a third of the way in and tails off to nothing.
        return math.sin(math.pi * (t / AIRLOCK_SECONDS) ** 0.6) ** 1.5

    hiss = band_pass(white_noise(rng, AIRLOCK_SECONDS), lambda t: 1100.0 + 2200.0 * swell(t), 1.1)
    rumble = low_pass(white_noise(rng, AIRLOCK_SECONDS), 110.0)
    out = []
    for i in range(n):
        t = i / SAMPLE_RATE
        flutter = 1.0 + 0.08 * math.sin(2.0 * math.pi * 11.0 * t)
        out.append((hiss[i] * flutter + rumble[i] * 5.0) * swell(t))
    return fade_edges(out, 0.02, 0.1)


def door_clunk(rng):
    """A heavy door seating in its frame, then the latch dropping."""
    out = silence(1.2)
    mix_into(out, thud(rng, 1.2, 62.0, 380.0, ring=0.22))
    mix_into(out, thud(rng, 0.6, 140.0, 900.0, ring=0.3), 0.13, 0.4)
    return out


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    rng = random.Random(21)
    write_wav(OUT_DIR / "generator_hum.wav", hum(rng), HUM_PEAK)

    write_wav(OUT_DIR / "generator_alarm.wav", alarm(), ALARM_PEAK)

    rng = random.Random(23)
    write_wav(OUT_DIR / "generator_pump.wav", pump(rng))

    rng = random.Random(24)
    write_wav(OUT_DIR / "airlock_cycle.wav", airlock_cycle(rng), AIRLOCK_PEAK)

    rng = random.Random(25)
    write_wav(OUT_DIR / "door_clunk.wav", door_clunk(rng))


if __name__ == "__main__":
    main()
