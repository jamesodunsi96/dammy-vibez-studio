
"""
DAMMY VIBES — Professional Afrobeats Engine (experimental V1)

A deterministic procedural arrangement generator.
Uses NumPy only. Returns stereo float32 audio.
"""

from __future__ import annotations

import math
import numpy as np

SAMPLE_RATE = 22050
NOTE_NAMES = ("C", "C#", "D", "D#", "E", "F",
              "F#", "G", "G#", "A", "A#", "B")
MINOR_SCALE = (0, 2, 3, 5, 7, 8, 10)


def note_frequency(note):
    return 440.0 * (2.0 ** ((int(note) - 69) / 12.0))


def make_scale(key="A", octave=3):
    key = str(key).upper().replace("♯", "#")
    if key not in NOTE_NAMES:
        raise ValueError("Use a key such as A, C, F# or G#")
    root = 12 * (int(octave) + 1) + NOTE_NAMES.index(key)
    return [root + step for step in MINOR_SCALE]


def add_note(track, start, duration, frequency, amplitude,
             kind="pluck", pan=0.0):
    start_i = max(0, int(start * SAMPLE_RATE))
    count = min(int(duration * SAMPLE_RATE), len(track) - start_i)
    if count <= 0:
        return

    t = np.arange(count, dtype=np.float32) / SAMPLE_RATE
    phase = 2 * np.pi * frequency * t

    if kind == "bass":
        wave = np.sin(phase) + 0.18 * np.sin(phase * 2)
        envelope = np.exp(-5.2 * t) * np.minimum(t * 45 + 0.12, 1)
    elif kind == "pad":
        wave = (np.sin(phase) + 0.25 * np.sin(phase * 1.003)
                + 0.15 * np.sin(phase * 2))
        attack = np.minimum(t / 0.12, 1)
        release = np.minimum((duration - t) / 0.18, 1)
        envelope = np.maximum(0, np.minimum(attack, release))
    else:
        wave = (np.sin(phase) + 0.22 * np.sin(phase * 2.01)
                + 0.08 * np.sin(phase * 3))
        envelope = np.exp(-8 * t) * np.minimum(t * 90 + 0.08, 1)

    signal = (wave * envelope * amplitude).astype(np.float32)
    track[start_i:start_i + count, 0] += signal * np.sqrt(1 - pan)
    track[start_i:start_i + count, 1] += signal * np.sqrt(1 + pan)


def add_kick(track, start, rng):
    i = int(start * SAMPLE_RATE)
    n = min(int(0.24 * SAMPLE_RATE), len(track) - i)
    if n <= 0:
        return

    t = np.arange(n, dtype=np.float32) / SAMPLE_RATE
    freq = 48 + 95 * np.exp(-28 * t)
    phase = 2 * np.pi * np.cumsum(freq) / SAMPLE_RATE
    body = np.sin(phase) * np.exp(-17 * t)
    click = rng.normal(0, 0.025, n) * np.exp(-100 * t)
    signal = (body * 0.82 + click) * 0.9
    track[i:i+n, 0] += signal
    track[i:i+n, 1] += signal


def add_snare(track, start, rng):
    i = int(start * SAMPLE_RATE)
    n = min(int(0.19 * SAMPLE_RATE), len(track) - i)
    if n <= 0:
        return

    t = np.arange(n, dtype=np.float32) / SAMPLE_RATE
    noise = rng.normal(0, 1, n).astype(np.float32)
    noise *= np.exp(-22 * t)
    tone = np.sin(2 * np.pi * 185 * t) * np.exp(-24 * t)
    signal = noise * 0.13 + tone * 0.16
    track[i:i+n, 0] += signal * 0.92
    track[i:i+n, 1] += signal


def add_hat(track, start, rng, open_hat=False, pan=0):
    length = 0.13 if open_hat else 0.045
    i = int(start * SAMPLE_RATE)
    n = min(int(length * SAMPLE_RATE), len(track) - i)
    if n <= 0:
        return

    t = np.arange(n, dtype=np.float32) / SAMPLE_RATE
    noise = rng.normal(0, 1, n).astype(np.float32)
    noise = np.concatenate(([0.0], np.diff(noise)))
    signal = noise * np.exp(-25 * t)
    signal *= 0.055 if open_hat else 0.035
    track[i:i+n, 0] += signal * (1 - pan * 0.35)
    track[i:i+n, 1] += signal * (1 + pan * 0.35)


def render_professional_afrobeats(
    duration=60,
    bpm=104,
    key="A",
    seed=7,
    energy="medium",
):
    """
    Create an experimental Afrobeats instrumental.

    Returns:
        Stereo float32 NumPy array.
        Sample rate: 22050 Hz.
    """

    duration = float(duration)
    bpm = int(bpm)
    energy = str(energy).lower()

    if not 8 <= duration <= 180:
        raise ValueError("Duration must be 8–180 seconds")
    if not 75 <= bpm <= 125:
        raise ValueError("BPM must be 75–125")
    if energy not in ("low", "medium", "high"):
        raise ValueError("Energy must be low, medium or high")

    scale = make_scale(key)
    chord_degrees = (0, 5, 2, 6)
    chords = []

    for degree in chord_degrees:
        chord = [
            scale[degree % 7] + (12 if degree + 2 >= 7 else 0),
            scale[(degree + 2) % 7] + (12 if degree + 2 >= 7 else 0),
            scale[(degree + 4) % 7] + (12 if degree + 4 >= 7 else 0),
        ]
        chords.append(chord)

    rng = np.random.default_rng(int(seed))
    mix = np.zeros((int(duration * SAMPLE_RATE), 2), dtype=np.float32)

    beat = 60 / bpm
    bar = beat * 4
    bars = math.ceil(duration / bar)
    gain = {"low": 0.78, "medium": 1.0, "high": 1.13}[energy]

    for bar_index in range(bars):
        start = bar_index * bar
        position = bar_index % 16

        if position < 2:
            section = "intro"
        elif position < 6:
            section = "groove"
        elif position < 8:
            section = "lift"
        elif position < 14:
            section = "hook"
        else:
            section = "breakdown"

        chord = chords[(bar_index // 2) % 4]

        if section != "breakdown":
            for j, note in enumerate(chord):
                add_note(
                    mix, start + 0.02, bar * 0.92,
                    note_frequency(note + 12),
                    0.045 if section == "intro" else 0.06,
                    kind="pad",
                    pan=(-0.22, 0, 0.22)[j],
                )

        # Dedicated bassline
        root = chord[0] - 12
        bass_positions = (0, 1.5, 2.75, 3.5)

        for j, pos in enumerate(bass_positions):
            if section == "intro" and j > 1:
                continue
            if section == "breakdown" and j not in (0, 2):
                continue

            note = root + (12 if j == 3 and bar_index % 2 else 0)
            add_note(
                mix, start + beat * pos, beat * 0.32,
                note_frequency(note), 0.16 * gain,
                kind="bass",
            )

        # Drums and rhythmic movement
        if section != "breakdown":
            kicks = (
                (0, 2) if section == "intro"
                else ((0, 1.5, 2.5) if bar_index % 2 == 0
                      else (0, 2, 3.5))
            )

            for pos in kicks:
                add_kick(mix, start + beat * pos, rng)

            if section in ("groove", "lift", "hook"):
                add_snare(mix, start + beat, rng)
                add_snare(mix, start + beat * 3, rng)

            for eighth in range(8):
                if section == "intro" and eighth % 2:
                    continue
                if section in ("lift", "hook") or eighth % 2 == 0:
                    add_hat(
                        mix,
                        start + beat * 0.5 * eighth,
                        rng,
                        open_hat=(section == "hook" and eighth == 7),
                        pan=(-0.25 if eighth % 2 == 0 else 0.25),
                    )

            for pos in (0.75, 2.25, 3.25):
                if rng.random() < (0.48 if section == "hook" else 0.30):
                    add_hat(mix, start + beat * pos, rng, pan=0.18)

        # A melodic hook using the same key as the chords
        if section in ("lift", "hook"):
            motif = (0, 2, 4, 2, 1, 2, 4, 6)

            for j, scale_index in enumerate(motif):
                if section == "lift" and j > 3:
                    continue

                note = scale[scale_index] + 12
                add_note(
                    mix,
                    start + beat * (j * 0.5),
                    beat * 0.22,
                    note_frequency(note),
                    0.055 * gain,
                    kind="pluck",
                    pan=(-0.28 if j % 2 else 0.28),
                )

        # End-of-four-bar drum fill
        if section in ("groove", "lift", "hook") and bar_index % 4 == 3:
            for pos in (3.0, 3.25, 3.5, 3.75):
                add_snare(mix, start + beat * pos, rng)

    # Fades and safe output level
    fade_in = min(int(0.035 * SAMPLE_RATE), len(mix))
    fade_out = min(int(0.22 * SAMPLE_RATE), len(mix))

    if fade_in:
        mix[:fade_in] *= np.linspace(
            0, 1, fade_in, dtype=np.float32
        )[:, None]

    if fade_out:
        mix[-fade_out:] *= np.linspace(
            1, 0, fade_out, dtype=np.float32
        )[:, None]

    mix = np.tanh(mix * 1.25).astype(np.float32)
    peak = float(np.max(np.abs(mix))) if mix.size else 0

    if peak > 0.96:
        mix *= 0.96 / peak

    return mix.astype(np.float32, copy=False)

