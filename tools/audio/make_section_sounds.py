#!/usr/bin/env python3
"""Synthesises the sounds of the sealed ship sections into assets/audio/ship/:
the jammed door, the room behind it filling with air, the power coming back,
the keypad and the knocking from the locked room.

Standard library only. The output is deterministic (seeded), so re-running it
rewrites identical files:

    python3 tools/audio/make_section_sounds.py

All sounds are mono 16-bit PCM at 22.05 kHz. None of them loop.
"""

import math
import random
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # keep __pycache__ out of the repo
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (  # noqa: E402
    AUDIO_DIR, SAMPLE_RATE, band_pass, fade_edges, high_pass, low_pass, mix_into, silence, thud, white_noise,
    write_wav,
)

PRY_SECONDS = 2.5
PRY_CRACK_AT = 2.0
# (start, seconds, pulse rate from, pulse rate to, resonance in Hz, gain) of
# each creak. They get longer, higher and louder as the lever bears down.
PRY_CREAKS = (
    (0.08, 0.45, 38.0, 60.0, 520.0, 0.7),
    (0.68, 0.55, 55.0, 105.0, 680.0, 0.85),
    (1.36, 0.64, 80.0, 190.0, 860.0, 1.0),
)
GRIND_SECONDS = 2.0
GRIND_STOP_AT = 1.62
GRIND_PEAK = 0.7
RUSH_SECONDS = 3.0
RUSH_PEAK = 0.75
POWER_SECONDS = 2.5
POWER_HUM_AT = 0.12
POWER_HZ = 100.0
POWER_PEAK = 0.6
# (harmonic, gain) of the transformer hum.
POWER_PARTIALS = ((1.0, 1.0), (2.0, 0.6), (3.0, 0.45), (5.0, 0.22), (7.0, 0.1))
KEY_PEAK = 0.3
BEEP_SECONDS = 0.08
BEEP_HZ = 1240.0
DENY_SECONDS = 0.4
DENY_HZ = 196.0
DENY_TONE_SECONDS = 0.15
DENY_TONE_STARTS = (0.0, 0.21)
ACCEPT_SECONDS = 0.7
ACCEPT_HZ = 880.0
ACCEPT_TONE_SECONDS = 0.22
ACCEPT_BOLT_AT = 0.3
ACCEPT_PEAK = 0.8
KNOCK_PEAK = 0.6
# Everything above this is lost in the bulkhead between the room and the listener.
KNOCK_MUFFLE_HZ = 500.0
# Time constant of the extra decay that shortens the struck-panel ring of thud() to a tap.
KNOCK_DECAY = 0.12
# (seconds, start of each knock) of each knocking variant.
KNOCK_SLOW = (3.2, (0.15, 1.2, 2.25))
KNOCK_PAUSE = (4.0, (0.15, 0.95, 3.1))
KNOCK_SCRAPE = (4.0, (0.15,))
SCRAPE_AT = 1.35
SCRAPE_SECONDS = 2.3
SCRAPE_GAIN = 0.22
# Removes any offset the low noise beds leave behind.
DC_BLOCK_HZ = 20.0
OUT_DIR = AUDIO_DIR / "ship"


def click(rng, seconds, cutoff, decay):
    """A sharp tick: a very short burst of high-passed noise."""
    burst = high_pass(white_noise(rng, seconds), cutoff)
    return [x * math.exp(-(i / SAMPLE_RATE) / decay) for i, x in enumerate(burst)]


def normalised(samples):
    """Scales a layer to a peak of 1 so the gains it is mixed at are comparable."""
    peak = max(abs(x) for x in samples)
    return [x / peak for x in samples]


def dull_tone(seconds, hz):
    """A cheap piezo beeper: a square wave with the top taken off."""
    square = [1.0 if math.sin(2.0 * math.pi * hz * i / SAMPLE_RATE) >= 0.0 else -1.0
              for i in range(int(seconds * SAMPLE_RATE))]
    return fade_edges(low_pass(low_pass(square, hz * 1.6), hz * 1.6), 0.004, 0.012)


def creak(rng, seconds, rate_from, rate_to, resonance):
    """Metal sticking and slipping: an irregular pulse train that speeds up,
    ringing through two resonances of the door."""
    n = int(seconds * SAMPLE_RATE)
    pulses = [0.0] * n
    at = 0.0
    while at < n:
        pulses[int(at)] = rng.uniform(0.4, 1.0)
        rate = rate_from + (rate_to - rate_from) * (at / n) ** 1.5
        at += SAMPLE_RATE / rate * rng.uniform(0.8, 1.2)
    low = band_pass(pulses, lambda t: resonance, 7.0)
    high = band_pass(pulses, lambda t: resonance * 2.37, 9.0)
    out = []
    for i in range(n):
        swell = math.sin(math.pi * (i / n) ** 1.4) ** 0.7
        out.append((low[i] + 0.6 * high[i]) * swell)
    return normalised(out)


def door_pry(rng):
    """A lever straining a jammed door: creaks that rise over a low groan,
    then a sharp crack as the jam gives and the panel shudders."""
    out = silence(PRY_SECONDS)
    for start, seconds, rate_from, rate_to, resonance, gain in PRY_CREAKS:
        mix_into(out, creak(rng, seconds, rate_from, rate_to, resonance), start, gain)

    groan = low_pass(white_noise(rng, PRY_CRACK_AT), 140.0)
    mix_into(out, normalised([x * (i / len(groan)) ** 2 for i, x in enumerate(groan)]), 0.0, 0.3)

    mix_into(out, normalised(click(rng, 0.03, 1500.0, 0.005)), PRY_CRACK_AT, 1.0)
    mix_into(out, normalised(thud(rng, PRY_SECONDS - PRY_CRACK_AT, 105.0, 2400.0, ring=0.45)), PRY_CRACK_AT, 1.3)
    return fade_edges(high_pass(out, DC_BLOCK_HZ), 0.01, 0.05)


def door_grind(rng):
    """A heavy pressure door dragged open on dry bearings: a chattering low
    rumble with a thin intermittent squeal, ending in a dull stop."""
    n = int(GRIND_STOP_AT * SAMPLE_RATE)
    rumble = low_pass(white_noise(rng, GRIND_STOP_AT), 260.0)
    grit = band_pass(white_noise(rng, GRIND_STOP_AT), lambda t: 520.0 + 90.0 * math.sin(2.0 * math.pi * 3.0 * t), 1.6)
    squeal = band_pass(white_noise(rng, GRIND_STOP_AT), lambda t: 1750.0 + 160.0 * math.sin(2.0 * math.pi * 1.7 * t), 22.0)
    drag = []
    chatter = 1.0
    hold = 0
    for i in range(n):
        if hold == 0:
            # The door judders forward in steps of 20 to 55 ms.
            hold = int(rng.uniform(0.02, 0.055) * SAMPLE_RATE)
            chatter = rng.uniform(0.35, 1.0)
        hold -= 1
        t = i / SAMPLE_RATE
        # The squeal comes and goes as the bearings bind.
        bind = max(0.0, math.sin(2.0 * math.pi * 1.3 * t + 0.6)) ** 2
        drag.append((rumble[i] * 4.5 + grit[i] * 0.9) * chatter + squeal[i] * 0.35 * bind)
    fade_edges(drag, 0.12, 0.03)

    out = silence(GRIND_SECONDS)
    mix_into(out, drag)
    stop = low_pass(thud(rng, GRIND_SECONDS - GRIND_STOP_AT, 52.0, 300.0, ring=0.1), 700.0)
    mix_into(out, normalised(stop), GRIND_STOP_AT, 1.3 * max(abs(x) for x in drag))
    return fade_edges(high_pass(out, DC_BLOCK_HZ), 0.0, 0.05)


def air_rush(rng):
    """Air from the ship filling a room that was vacuum: a low thump as the
    seal breaks, then a loud hiss that falls in pitch and dies to nothing."""
    n = int(RUSH_SECONDS * SAMPLE_RATE)
    hiss = band_pass(white_noise(rng, RUSH_SECONDS), lambda t: 900.0 + 2900.0 * math.exp(-t / 1.1), 0.9)
    rumble = low_pass(white_noise(rng, RUSH_SECONDS), 130.0)
    out = []
    for i in range(n):
        t = i / SAMPLE_RATE
        # Full within 40 ms, then the pressure equalises.
        flow = min(1.0, t / 0.04) * math.exp(-t / 0.9) * (1.0 - t / RUSH_SECONDS)
        flutter = 1.0 + 0.1 * math.sin(2.0 * math.pi * 13.0 * t) * math.exp(-t / 0.5)
        out.append((hiss[i] * flutter + rumble[i] * 6.0) * flow)
    thump = normalised(thud(rng, 0.6, 58.0, 260.0))
    mix_into(out, thump, 0.0, 0.8 * max(abs(x) for x in out))
    return fade_edges(high_pass(out, DC_BLOCK_HZ), 0.002, 0.2)


def power_up(rng):
    """Power coming back to a section: a relay clunk, then a transformer hum
    that climbs, overshoots and settles with a flutter and a brief sag."""
    n = int(POWER_SECONDS * SAMPLE_RATE)
    buzz = band_pass(white_noise(rng, POWER_SECONDS), lambda t: 1900.0, 1.4)
    hum = []
    phase = 0.0
    for i in range(n):
        t = max(0.0, i / SAMPLE_RATE - POWER_HUM_AT)
        # Climbs from a third of the mains pitch, overshoots by a few hertz and settles.
        hz = POWER_HZ * (1.0 - 0.67 * math.exp(-t / 0.28)) + 9.0 * math.exp(-((t - 0.95) / 0.3) ** 2)
        phase += 2.0 * math.pi * hz / SAMPLE_RATE
        tone = sum(gain * math.sin(harmonic * phase) for harmonic, gain in POWER_PARTIALS)
        level = (1.0 - math.exp(-t / 0.35)) * (1.0 + 0.5 * math.exp(-((t - 0.9) / 0.35) ** 2))
        # A bad winding: an uneven flutter and one sag as the load comes on.
        flutter = 1.0 + 0.1 * math.sin(2.0 * math.pi * 6.3 * t) + 0.05 * math.sin(2.0 * math.pi * 17.0 * t)
        sag = 1.0 - 0.55 * math.exp(-((t - 1.45) / 0.05) ** 2)
        pulse = abs(math.sin(phase)) ** 6
        hum.append((tone + buzz[i] * 2.2 * pulse) * level * flutter * sag if t > 0.0 else 0.0)
    fade_edges(hum, 0.0, 0.35)

    out = silence(POWER_SECONDS)
    mix_into(out, hum)
    peak = max(abs(x) for x in hum)
    relay = thud(rng, 0.18, 130.0, 1600.0, ring=0.12)
    relay = normalised([x * math.exp(-(i / SAMPLE_RATE) / 0.04) for i, x in enumerate(relay)])
    mix_into(out, relay, 0.0, 1.3 * peak)
    mix_into(out, normalised(click(rng, 0.01, 1800.0, 0.002)), 0.0, 0.4 * peak)
    return high_pass(out, DC_BLOCK_HZ)


def keypad_beep():
    """One key press."""
    return dull_tone(BEEP_SECONDS, BEEP_HZ)


def keypad_deny():
    """A wrong code: the same low flat tone twice."""
    out = silence(DENY_SECONDS)
    for start in DENY_TONE_STARTS:
        mix_into(out, dull_tone(DENY_TONE_SECONDS, DENY_HZ), start)
    return out


def keypad_accept(rng):
    """The right code: one tone, then the solenoid throwing the bolt."""
    out = silence(ACCEPT_SECONDS)
    mix_into(out, normalised(dull_tone(ACCEPT_TONE_SECONDS, ACCEPT_HZ)), 0.0, 0.38)
    bolt = thud(rng, ACCEPT_SECONDS - ACCEPT_BOLT_AT, 150.0, 1900.0, ring=0.28)
    bolt = normalised([x * math.exp(-(i / SAMPLE_RATE) / 0.09) for i, x in enumerate(bolt)])
    mix_into(out, bolt, ACCEPT_BOLT_AT)
    mix_into(out, normalised(click(rng, 0.012, 1600.0, 0.002)), ACCEPT_BOLT_AT, 0.4)
    return fade_edges(high_pass(out, DC_BLOCK_HZ), 0.0, 0.03)


def knock(rng):
    """One light, deliberate tap on the far side of a metal door, with the top
    end lost in the bulkhead."""
    hit = thud(rng, 0.4, rng.uniform(150.0, 190.0), 300.0, ring=0.18)
    hit = [x * math.exp(-(i / SAMPLE_RATE) / KNOCK_DECAY) for i, x in enumerate(hit)]
    return normalised(low_pass(low_pass(hit, KNOCK_MUFFLE_HZ), KNOCK_MUFFLE_HZ))


def scrape(rng):
    """Something drawn slowly down the inside of the door: a faint, uneven
    low rasp that catches and lets go."""
    n = int(SCRAPE_SECONDS * SAMPLE_RATE)
    rasp = band_pass(white_noise(rng, SCRAPE_SECONDS), lambda t: 340.0 - 60.0 * t / SCRAPE_SECONDS, 2.2)
    rasp = low_pass(rasp, KNOCK_MUFFLE_HZ * 2.0)
    out = []
    catch = 1.0
    hold = 0
    for i in range(n):
        if hold == 0:
            # Catches on the metal every 30 to 110 ms.
            hold = int(rng.uniform(0.03, 0.11) * SAMPLE_RATE)
            catch = rng.uniform(0.45, 1.0)
        hold -= 1
        out.append(rasp[i] * catch * math.sin(math.pi * (i / n) ** 0.8) ** 0.8)
    # Smooths the steps between catches so they do not click.
    return normalised(low_pass(out, KNOCK_MUFFLE_HZ * 2.0))


def knocking(rng, seconds, starts, with_scrape=False):
    """Slow, deliberate knocks from the sealed room. Each one lands a little
    differently, the way a hand does."""
    out = silence(seconds)
    for start in starts:
        mix_into(out, knock(rng), start, rng.uniform(0.85, 1.0))
    if with_scrape:
        mix_into(out, scrape(rng), SCRAPE_AT, SCRAPE_GAIN)
    return fade_edges(high_pass(out, DC_BLOCK_HZ), 0.0, 0.1)


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    rng = random.Random(51)
    write_wav(OUT_DIR / "door_pry.wav", door_pry(rng))

    rng = random.Random(52)
    write_wav(OUT_DIR / "door_grind.wav", door_grind(rng), GRIND_PEAK)

    rng = random.Random(53)
    write_wav(OUT_DIR / "air_rush.wav", air_rush(rng), RUSH_PEAK)

    rng = random.Random(54)
    write_wav(OUT_DIR / "power_up.wav", power_up(rng), POWER_PEAK)

    write_wav(OUT_DIR / "keypad_beep.wav", keypad_beep(), KEY_PEAK)
    write_wav(OUT_DIR / "keypad_deny.wav", keypad_deny(), KEY_PEAK)

    rng = random.Random(57)
    write_wav(OUT_DIR / "keypad_accept.wav", keypad_accept(rng), ACCEPT_PEAK)

    rng = random.Random(61)
    write_wav(OUT_DIR / "knock_1.wav", knocking(rng, *KNOCK_SLOW), KNOCK_PEAK)

    rng = random.Random(62)
    write_wav(OUT_DIR / "knock_2.wav", knocking(rng, *KNOCK_PAUSE), KNOCK_PEAK)

    rng = random.Random(63)
    write_wav(OUT_DIR / "knock_3.wav", knocking(rng, *KNOCK_SCRAPE, with_scrape=True), KNOCK_PEAK)


if __name__ == "__main__":
    main()
