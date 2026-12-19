"""Shared helpers for the sound generators in tools/audio/.

Standard library only. Not run on its own; the make_*_sounds.py scripts import it:

    python3 tools/audio/make_intro_sounds.py
    python3 tools/audio/make_night_sounds.py
    python3 tools/audio/make_section_sounds.py
    python3 tools/audio/make_ship_sounds.py
    python3 tools/audio/make_suit_sounds.py

A sound is a list of float samples at SAMPLE_RATE. write_wav() normalises it and
writes mono 16-bit PCM at 22.05 kHz.
"""

import math
import struct
import wave
from pathlib import Path

SAMPLE_RATE = 22050
PEAK = 0.9
AUDIO_DIR = Path(__file__).resolve().parents[2] / "assets" / "audio"


def silence(seconds):
    return [0.0] * int(seconds * SAMPLE_RATE)


def white_noise(rng, seconds):
    return [rng.uniform(-1.0, 1.0) for _ in range(int(seconds * SAMPLE_RATE))]


def low_pass(samples, cutoff):
    """One-pole low-pass filter."""
    a = 1.0 - math.exp(-2.0 * math.pi * cutoff / SAMPLE_RATE)
    out = []
    y = 0.0
    for x in samples:
        y += a * (x - y)
        out.append(y)
    return out


def high_pass(samples, cutoff):
    """One-pole high-pass filter: the input minus its low-passed copy."""
    return [x - low for x, low in zip(samples, low_pass(samples, cutoff))]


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


def make_loop(samples, crossfade_seconds):
    """Makes a seamless loop by folding the tail into the head with an
    equal-power crossfade. The result is crossfade_seconds shorter than the
    input, and its last sample runs straight on into its first."""
    fade = int(crossfade_seconds * SAMPLE_RATE)
    n = len(samples) - fade
    if fade <= 0 or n < fade:
        raise ValueError("the crossfade must be shorter than half the sound")
    out = samples[:n]
    for i in range(fade):
        angle = 0.5 * math.pi * i / fade
        out[i] = samples[i] * math.sin(angle) + samples[n + i] * math.cos(angle)
    return out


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


def write_wav(path, samples, level=PEAK):
    """level is the peak after normalising. Sustained sounds get a lower one so
    they are not louder than the short hits."""
    peak = max(abs(x) for x in samples)
    scale = level / peak * 32767.0
    frames = b"".join(struct.pack("<h", int(x * scale)) for x in samples)
    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(SAMPLE_RATE)
        wav.writeframes(frames)
    print(f"{path.name}: {len(samples) / SAMPLE_RATE:.2f} s")
