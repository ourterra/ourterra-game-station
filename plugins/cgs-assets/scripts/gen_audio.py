#!/usr/bin/env python3
"""Synthesize game sounds as 16-bit mono WAV: ambiences (seamless loops) and effects.

rain, wind: loops that repeat without a click. thunder, step_mud, step_leaves,
pickup, coin, jump, hit, explosion, ui_click, ui_confirm: one-shots.
Needs numpy.
"""
import argparse
import os
import sys
import wave

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ledger import record  # noqa: E402

RATE = 44100
LOOPS = {"rain", "wind"}


def seconds(t):
    return np.arange(int(RATE * t)) / RATE


def filtered_noise(rng, count, low, high, slope=4.0):
    """White noise shaped in the frequency domain; periodic, so it loops cleanly."""
    spectrum = np.fft.rfft(rng.standard_normal(count))
    freq = np.fft.rfftfreq(count, 1 / RATE)
    shape = 1 / (1 + (low / np.maximum(freq, 1.0)) ** slope) / (1 + (freq / high) ** slope)
    signal = np.fft.irfft(spectrum * shape, count)
    return signal / (np.abs(signal).max() + 1e-9)


def envelope(t, attack, decay):
    return np.minimum(1.0, t / max(attack, 1e-4)) * np.exp(-t / decay)


def tone(t, start_hz, end_hz, glide):
    freq = end_hz + (start_hz - end_hz) * np.exp(-t / glide)
    return np.sin(2 * np.pi * np.cumsum(freq) / RATE)


def rain(rng):
    count = int(RATE * 8)
    bed = 0.6 * filtered_noise(rng, count, 900, 7000, 2) + 0.25 * filtered_noise(rng, count, 150, 900)
    drops = np.zeros(count)
    for _ in range(900):
        length = int(rng.uniform(0.004, 0.018) * RATE)
        t = np.arange(length) / RATE
        ping = np.sin(2 * np.pi * rng.uniform(1800, 6000) * t) * np.exp(-t / (length / RATE / 4))
        positions = (rng.integers(count) + np.arange(length)) % count
        np.add.at(drops, positions, ping * rng.uniform(0.05, 0.4) ** 2 * 2)
    return bed + drops * 0.9


def wind(rng):
    length = 10
    count = RATE * length
    t = seconds(length)
    # Modulation uses whole cycles per loop, so the seam stays invisible.
    swell = 0.55 + 0.3 * np.sin(2 * np.pi * t * 2 / length) + 0.15 * np.sin(2 * np.pi * t * 5 / length + 1.7)
    body = filtered_noise(rng, count, 60, 420)
    whistle = filtered_noise(rng, count, 700, 1100, 8) * (0.5 + 0.5 * np.sin(2 * np.pi * t * 3 / length + 0.6)) ** 3
    return (body + 0.18 * whistle) * swell


def thunder(rng):
    t = seconds(4.5)
    count = len(t)
    rumble = filtered_noise(rng, count, 25, 140) * envelope(t, 0.25, 1.4)
    crack = filtered_noise(rng, count, 300, 3500, 2) * envelope(t, 0.005, 0.18) * 0.7
    rolls = np.zeros(count)
    for _ in range(6):
        start = rng.integers(int(RATE * 0.3), int(RATE * 2.5))
        burst = filtered_noise(rng, count - start, 30, 260) * envelope(t[: count - start], 0.08, 0.45)
        rolls[start:] += burst * rng.uniform(0.3, 0.8)
    return (rumble + crack + rolls) * np.minimum(1.0, (4.5 - t) / 0.6)


def step_mud(rng):
    t = seconds(0.34)
    thud = filtered_noise(rng, len(t), 40, 260) * envelope(t, 0.004, 0.05)
    squelch = filtered_noise(rng, len(t), 350, 1600, 3) * envelope(np.maximum(t - 0.05, 0), 0.03, 0.06) * (t > 0.05)
    bubble = tone(t, 260, 620, 0.12) * envelope(np.maximum(t - 0.09, 0), 0.01, 0.03) * (t > 0.09) * 0.25
    return thud + 0.55 * squelch + bubble


def step_leaves(rng):
    t = seconds(0.26)
    crackle = filtered_noise(rng, len(t), 1500, 8000, 2)
    gate = np.repeat((rng.random(len(t) // 200 + 1) > 0.45).astype(float), 200)[: len(t)]
    return crackle * gate * envelope(t, 0.008, 0.07) + 0.4 * filtered_noise(rng, len(t), 60, 300) * envelope(t, 0.004, 0.04)


def pickup(rng):
    t = seconds(0.28)
    first = tone(t, 660, 660, 1) * envelope(t, 0.004, 0.06)
    second = tone(t, 990, 990, 1) * envelope(np.maximum(t - 0.07, 0), 0.004, 0.09) * (t > 0.07)
    return first + second


def coin(rng):
    t = seconds(0.45)
    notes = np.where(t < 0.08, 987.77, 1318.51)
    wave_shape = np.sign(np.sin(2 * np.pi * np.cumsum(notes) / RATE))
    return wave_shape * envelope(t, 0.002, 0.14) * 0.5


def jump(rng):
    t = seconds(0.22)
    return tone(t, 220, 700, 0.09) * envelope(t, 0.005, 0.08)


def hit(rng):
    t = seconds(0.2)
    return filtered_noise(rng, len(t), 120, 2400, 2) * envelope(t, 0.002, 0.035) + tone(t, 180, 60, 0.05) * envelope(t, 0.002, 0.06)


def explosion(rng):
    t = seconds(1.4)
    boom = filtered_noise(rng, len(t), 30, 500) * envelope(t, 0.004, 0.35)
    debris = filtered_noise(rng, len(t), 500, 4000, 2) * envelope(t, 0.002, 0.12) * 0.6
    return boom + debris + 0.7 * tone(t, 90, 35, 0.2) * envelope(t, 0.01, 0.3)


def ui_click(rng):
    t = seconds(0.05)
    return tone(t, 1600, 900, 0.01) * envelope(t, 0.001, 0.012)


def ui_confirm(rng):
    t = seconds(0.2)
    return tone(t, 520, 520, 1) * envelope(t, 0.003, 0.05) + tone(t, 780, 780, 1) * envelope(np.maximum(t - 0.06, 0), 0.003, 0.06) * (t > 0.06)


SOUNDS = {f.__name__: f for f in (rain, wind, thunder, step_mud, step_leaves, pickup, coin, jump, hit,
                                   explosion, ui_click, ui_confirm)}


def render(name, seed):
    signal = SOUNDS[name](np.random.default_rng(seed))
    peak = np.abs(signal).max() + 1e-9
    level = 0.5 if name in LOOPS else 0.89
    signal = signal / peak * level
    if name not in LOOPS:
        fade = int(RATE * 0.004)
        signal[-fade:] *= np.linspace(1, 0, fade)
    return signal


def write_wav(path, signal):
    data = (np.clip(signal, -1, 1) * 32767).astype("<i2").tobytes()
    with wave.open(path, "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(RATE)
        handle.writeframes(data)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("sounds", nargs="+", choices=sorted(SOUNDS) + ["all"])
    parser.add_argument("--out", default="assets/audio")
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--variants", type=int, default=1, help="number of variations of each one-shot")
    args = parser.parse_args(argv)
    names = sorted(SOUNDS) if "all" in args.sounds else args.sounds
    os.makedirs(args.out, exist_ok=True)
    written = []
    for name in names:
        count = 1 if name in LOOPS else max(1, args.variants)
        for variant in range(count):
            suffix = "_loop" if name in LOOPS else (f"_{variant + 1}" if count > 1 else "")
            path = os.path.join(args.out, f"{name}{suffix}.wav")
            write_wav(path, render(name, args.seed + variant))
            written.append(path)
    record(written, "generated: cgs-assets gen_audio.py", f"seed={args.seed}")
    print(f"Wrote {len(written)} sound(s) to {args.out}: " + ", ".join(os.path.basename(p) for p in written))
    return 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):  # Windows pipes default to a legacy code page
        stream.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
