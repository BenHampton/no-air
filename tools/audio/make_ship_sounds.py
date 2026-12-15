#!/usr/bin/env python3
"""Synthesises the placeholder ship sounds into assets/audio/ship/.

Standard library only. The output is deterministic (seeded), so re-running it
rewrites identical files:

    python3 tools/audio/make_ship_sounds.py

All sounds are mono 16-bit PCM at 22.05 kHz. generator_hum.wav,
generator_alarm.wav and spark_buzz.wav are seamless loops.
"""

import math
import random
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # keep __pycache__ out of the repo
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (  # noqa: E402
    AUDIO_DIR, SAMPLE_RATE, band_pass, fade_edges, high_pass, low_pass, make_loop, mix_into, silence, thud,
    white_noise, write_wav,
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
# (seconds, band centre in Hz, number of clicks) of each spark fizz variant.
FIZZ_VARIANTS = ((0.28, 2600.0, 3), (0.42, 3100.0, 5), (0.55, 2300.0, 7))
FIZZ_PEAK = 0.8
BUZZ_SECONDS = 1.0
BUZZ_CROSSFADE = 0.2
BUZZ_PEAK = 0.4
# (frequency, gain) of each partial of the arcing buzz. Whole cycles per loop,
# like the hum.
BUZZ_PARTIALS = ((100.0, 1.0), (200.0, 0.55), (300.0, 0.6), (500.0, 0.35), (700.0, 0.2), (900.0, 0.12))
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


def spark_fizz(rng, seconds, center, clicks):
    """A short circuit arcing: band-passed noise chopped into a few irregular
    bursts that die away, with sharp clicks where the arc strikes."""
    n = int(seconds * SAMPLE_RATE)
    wobble = rng.uniform(300.0, 700.0)
    rate = rng.uniform(25.0, 45.0)
    noise = band_pass(white_noise(rng, seconds), lambda t: center + wobble * math.sin(2.0 * math.pi * rate * t), 2.5)
    out = []
    gate = 1.0
    hold = 0
    for i in range(n):
        if hold == 0:
            # Each crackle or gap lasts 3 to 22 ms.
            hold = int(rng.uniform(0.003, 0.022) * SAMPLE_RATE)
            gate = rng.choice((0.0, 0.25, 1.0, 1.0))
        hold -= 1
        t = i / SAMPLE_RATE
        out.append(noise[i] * gate * math.exp(-t / (seconds * 0.4)))

    click_length = int(0.004 * SAMPLE_RATE)
    for k in range(clicks):
        at = 0.0 if k == 0 else rng.uniform(0.01, seconds * 0.7)
        click = high_pass([rng.uniform(-1.0, 1.0) for _ in range(click_length)], 1800.0)
        click = [x * math.exp(-(i / SAMPLE_RATE) / 0.0012) for i, x in enumerate(click)]
        mix_into(out, click, at, rng.uniform(1.2, 2.4) * math.exp(-at / (seconds * 0.6)))
    return fade_edges(out, 0.0, 0.03)


def spark_buzz(rng):
    """A live fault arcing steadily: mains harmonics under noise that pulses
    at twice the mains rate."""
    n = int(BUZZ_SECONDS * SAMPLE_RATE)
    noise = make_loop(band_pass(white_noise(rng, BUZZ_SECONDS + BUZZ_CROSSFADE), lambda t: 2400.0, 1.5), BUZZ_CROSSFADE)
    out = []
    for i in range(n):
        t = i / SAMPLE_RATE
        tone = sum(gain * math.sin(2.0 * math.pi * hz * t) for hz, gain in BUZZ_PARTIALS)
        # 100 pulses a second, a whole number per loop.
        pulse = abs(math.sin(2.0 * math.pi * 50.0 * t)) ** 6
        out.append(tone * 0.5 + noise[i] * 3.0 * pulse)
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

    for i, (seconds, center, clicks) in enumerate(FIZZ_VARIANTS):
        rng = random.Random(30 + i)
        write_wav(OUT_DIR / f"spark_fizz_{i + 1}.wav", spark_fizz(rng, seconds, center, clicks), FIZZ_PEAK)

    rng = random.Random(34)
    write_wav(OUT_DIR / "spark_buzz.wav", spark_buzz(rng), BUZZ_PEAK)


if __name__ == "__main__":
    main()
