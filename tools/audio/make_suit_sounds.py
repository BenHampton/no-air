#!/usr/bin/env python3
"""Synthesises the placeholder suit sounds into assets/audio/suit/.

Standard library only. The output is deterministic (seeded), so re-running it
rewrites identical files:

    python3 tools/audio/make_suit_sounds.py

All sounds are mono 16-bit PCM at 22.05 kHz. radio_bed.wav is a seamless loop.
"""

import math
import random
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # keep __pycache__ out of the repo
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (  # noqa: E402
    AUDIO_DIR, SAMPLE_RATE, band_pass, fade_edges, high_pass, low_pass, make_loop, mix_into, silence, white_noise,
    write_wav,
)

BREATH_PEAK = 0.5
HEARTBEAT_PEAK = 0.8
RADIO_BED_SECONDS = 3.0
RADIO_BED_CROSSFADE = 0.3
RADIO_BED_PEAK = 0.35
RADIO_VOICE_PEAK = 0.6
# The pass band of a small suit radio speaker.
RADIO_LOW_HZ = 350.0
RADIO_HIGH_HZ = 2600.0
VOICE_HARMONICS = 12
OUT_DIR = AUDIO_DIR / "suit"


def breath(rng, seconds, start_hz, end_hz, peak_at):
    """One breath heard inside the helmet: muffled noise whose colour slides
    from start_hz to end_hz and whose loudness peaks at peak_at (0 to 1)."""
    n = int(seconds * SAMPLE_RATE)
    noise = white_noise(rng, seconds)
    air = low_pass(band_pass(noise, lambda t: start_hz + (end_hz - start_hz) * t / seconds, 1.3), 1500.0)
    # The helmet adds a boxy resonance under the air noise.
    shell = band_pass(noise, lambda _t: 260.0, 4.0)
    out = []
    for i in range(n):
        u = i / n
        if u < peak_at:
            envelope = math.sin(0.5 * math.pi * u / peak_at) ** 2
        else:
            envelope = math.cos(0.5 * math.pi * (u - peak_at) / (1.0 - peak_at)) ** 2
        out.append((air[i] + shell[i] * 0.25) * envelope)
    return fade_edges(out, 0.01, 0.02)


def heart_sound(seconds, pitch):
    """One valve closing: a very low sine that drops in pitch and dies fast."""
    out = []
    phase = 0.0
    for i in range(int(seconds * SAMPLE_RATE)):
        t = i / SAMPLE_RATE
        phase += 2.0 * math.pi * pitch * (1.0 + 0.6 * math.exp(-t / 0.02)) / SAMPLE_RATE
        out.append(math.sin(phase) * math.exp(-t / 0.045))
    return fade_edges(out, 0.004, 0.03)


def heartbeat():
    """One lub-dub."""
    out = silence(0.35)
    mix_into(out, heart_sound(0.2, 46.0))
    mix_into(out, heart_sound(0.2, 60.0), 0.14, 0.65)
    return fade_edges(low_pass(out, 180.0), 0.0, 0.03)


def radio_band(samples):
    return low_pass(high_pass(samples, RADIO_LOW_HZ), RADIO_HIGH_HZ)


def radio_bed(rng):
    """An open channel with nobody on it: band-limited static with a few
    crackles, drifting slowly in level."""
    seconds = RADIO_BED_SECONDS + RADIO_BED_CROSSFADE
    static = white_noise(rng, seconds)
    for _ in range(9):
        at = rng.uniform(0.0, seconds - 0.05)
        crackle = [x * math.exp(-(i / SAMPLE_RATE) / 0.004) for i, x in enumerate(white_noise(rng, 0.03))]
        mix_into(static, crackle, at, rng.uniform(1.0, 2.5))
    looped = make_loop(radio_band(static), RADIO_BED_CROSSFADE)
    out = []
    for i, x in enumerate(looped):
        t = i / SAMPLE_RATE
        # Whole cycles per loop (1 and 2), so the drift loops too.
        drift = 1.0 + 0.15 * math.sin(2.0 * math.pi * t / RADIO_BED_SECONDS) + 0.08 * math.sin(
            4.0 * math.pi * t / RADIO_BED_SECONDS + 1.0)
        out.append(x * drift)
    return out


def syllable(rng, seconds, pitch):
    """A buzz at the pitch of a voice, shaped by two formants that glide
    between random vowels. It sounds spoken without being any word."""
    n = int(seconds * SAMPLE_RATE)
    bend = rng.uniform(-0.15, 0.1)
    f1_from, f1_to = rng.uniform(300.0, 800.0), rng.uniform(300.0, 800.0)
    f2_from, f2_to = rng.uniform(900.0, 2300.0), rng.uniform(900.0, 2300.0)
    buzz = []
    phase = 0.0
    for i in range(n):
        u = i / n
        phase += 2.0 * math.pi * pitch * (1.0 + bend * u) / SAMPLE_RATE
        buzz.append(sum(math.sin(phase * h) / h for h in range(1, VOICE_HARMONICS + 1)) + rng.uniform(-0.3, 0.3))
    low = band_pass(buzz, lambda t: f1_from + (f1_to - f1_from) * t / seconds, 7.0)
    high = band_pass(buzz, lambda t: f2_from + (f2_to - f2_from) * t / seconds, 9.0)
    return fade_edges([a + b * 0.7 for a, b in zip(low, high)], 0.03, 0.06)


def radio_voice(rng, seconds, pitch):
    """A garbled transmission: a run of syllables in uneven phrases, squeezed
    through the radio band, overdriven, cut by dropouts and laid on static."""
    speech = silence(seconds)
    t = rng.uniform(0.05, 0.15)
    while True:
        length = rng.uniform(0.11, 0.28)
        if t + length > seconds - 0.1:
            break
        mix_into(speech, syllable(rng, length, pitch * rng.uniform(0.85, 1.2)), t, rng.uniform(0.6, 1.0))
        # Most syllables run together; now and then the speaker pauses.
        t += length * 0.85 + (rng.uniform(0.18, 0.3) if rng.random() < 0.2 else rng.uniform(0.0, 0.05))

    speech = radio_band(speech)
    peak = max(abs(x) for x in speech)
    speech = [math.tanh(2.5 * x / peak) for x in speech]
    for _ in range(3):
        start = int(rng.uniform(0.2, seconds - 0.3) * SAMPLE_RATE)
        for i in range(start, start + int(rng.uniform(0.03, 0.09) * SAMPLE_RATE)):
            speech[i] *= 0.08
    static = radio_band(white_noise(rng, seconds))
    return fade_edges([x + s * 0.35 for x, s in zip(speech, static)], 0.02, 0.06)


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    rng = random.Random(31)
    write_wav(OUT_DIR / "breath_in.wav", breath(rng, 0.5, 700.0, 1300.0, 0.6), BREATH_PEAK)

    rng = random.Random(32)
    write_wav(OUT_DIR / "breath_out.wav", breath(rng, 0.7, 800.0, 450.0, 0.25), BREATH_PEAK)

    write_wav(OUT_DIR / "heartbeat.wav", heartbeat(), HEARTBEAT_PEAK)

    rng = random.Random(34)
    write_wav(OUT_DIR / "radio_bed.wav", radio_bed(rng), RADIO_BED_PEAK)

    rng = random.Random(35)
    write_wav(OUT_DIR / "radio_voice_1.wav", radio_voice(rng, 2.2, 118.0), RADIO_VOICE_PEAK)

    rng = random.Random(36)
    write_wav(OUT_DIR / "radio_voice_2.wav", radio_voice(rng, 2.8, 132.0), RADIO_VOICE_PEAK)

    rng = random.Random(37)
    write_wav(OUT_DIR / "radio_voice_3.wav", radio_voice(rng, 2.5, 104.0), RADIO_VOICE_PEAK)


if __name__ == "__main__":
    main()
