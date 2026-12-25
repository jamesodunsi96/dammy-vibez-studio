
import numpy as np

from sample_engine import render_afrobeats_percussion
from melodic_engine import (
    load_melodic_sample,
    match_sample_tempo,
    MELODIC_SAMPLES,
    SR,
)


def fit_phrase(audio, target_length):
    if len(audio) == 0:
        raise ValueError("Melodic sample is empty.")

    repeats = int(np.ceil(target_length / len(audio)))
    return np.tile(audio, (repeats, 1))[:target_length].copy()


def add_layer(mix, audio, start, level):
    if start >= len(mix):
        return

    end = min(len(mix), start + len(audio))

    if end <= start:
        return

    count = end - start
    mix[start:end] += audio[:count] * level


def render_arrangement(duration=60, bpm=100):
    duration = float(duration)
    bpm = float(bpm)

    if not 8 <= duration <= 240:
        raise ValueError("Duration must be between 8 and 240 seconds.")

    if not 75 <= bpm <= 125:
        raise ValueError("BPM must be between 75 and 125.")

    total = int(duration * SR)

    mix = render_afrobeats_percussion(
        duration=duration,
        bpm=bpm,
        sample_rate=SR
    ).copy()

    beat_seconds = 60.0 / bpm
    bar_seconds = beat_seconds * 4
    phrase_seconds = bar_seconds * 4
    phrase_length = int(phrase_seconds * SR)

    layer_plan = {
        "guitar": 0.16,
        "piano": 0.12,
        "flute": 0.10,
        "sax": 0.09,
        "wah": 0.12,
        "bell": 0.08,
    }

    loaded = {}

    # Load and tempo-match each sample once.
    for name, level in layer_plan.items():
        filename, source_bpm = MELODIC_SAMPLES[name]

        audio = load_melodic_sample(filename)
        audio = match_sample_tempo(audio, source_bpm, bpm)

        loaded[name] = (
            fit_phrase(audio, phrase_length),
            level
        )

    # Each four-bar phrase has its own arrangement.
    phrase_count = int(np.ceil(duration / phrase_seconds))

    arrangements = [
        ["piano", "guitar"],

        ["guitar", "piano"],

        ["guitar", "piano", "wah"],

        ["guitar", "piano", "flute", "bell"],

        ["guitar", "piano", "flute", "bell"],

        ["piano", "sax"],

        ["guitar", "piano", "flute", "sax", "bell"],

        ["guitar", "piano"],
    ]

    for phrase_no in range(phrase_count):
        start = int(phrase_no * phrase_seconds * SR)

        section = phrase_no % len(arrangements)
        active_layers = arrangements[section]

        for name in active_layers:
            audio, base_level = loaded[name]

            level = base_level

            # Keep verse and bridge sections softer.
            if section in (1, 2, 5):
                level *= 0.75

            # Add subtle variation between phrases.
            variation = 0.92 + (
                0.04 * ((phrase_no + len(name)) % 3)
            )

            add_layer(
                mix,
                audio,
                start,
                level * variation
            )

    # Smooth beginning and ending.
    fade_length = min(int(SR * 1.5), total // 2)

    if fade_length > 0:
        fade_in = np.linspace(
            0, 1, fade_length, dtype=np.float32
        )
        mix[:fade_length] *= fade_in[:, None]
        mix[-fade_length:] *= fade_in[::-1, None]

    # Protect the final audio from clipping.
    peak = float(np.max(np.abs(mix)))

    if peak > 0.95:
        mix *= 0.95 / peak

    return np.clip(mix, -1, 1).astype(np.float32)
