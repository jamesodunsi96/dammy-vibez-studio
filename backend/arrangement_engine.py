
from pathlib import Path

import numpy as np

from sample_engine import render_afrobeats_percussion
from melodic_engine import (
    load_melodic_sample,
    match_sample_tempo,
    MELODIC_SAMPLES,
    SR,
)

ASSETS = Path(__file__).parent / "assets"


def fit_phrase(audio, target_length):
    """Fit a musical phrase to an exact duration."""
    if len(audio) == 0:
        raise ValueError("Melodic sample is empty.")

    repeats = int(np.ceil(target_length / len(audio)))
    result = np.tile(audio, (repeats, 1))[:target_length].copy()

    return result


def add_layer(mix, audio, start, level=1.0):
    """Add a stereo layer safely to the arrangement."""
    if start >= len(mix):
        return

    end = min(len(mix), start + len(audio))

    if end <= start:
        return

    count = end - start
    mix[start:end] += audio[:count] * level


def render_arrangement(
    duration=60,
    bpm=100,
    key_shift=0
):
    """
    Create a sample-based Afrobeats arrangement.
    This is an instrumental test engine.
    """

    duration = float(duration)
    bpm = float(bpm)

    if not 8 <= duration <= 240:
        raise ValueError("Duration must be between 8 and 240 seconds.")

    if not 75 <= bpm <= 125:
        raise ValueError("BPM must be between 75 and 125.")

    if not -12 <= key_shift <= 12:
        raise ValueError("Key shift must be between -12 and 12.")

    total = int(duration * SR)

    mix = render_afrobeats_percussion(
        duration=duration,
        bpm=bpm,
        sample_rate=SR
    ).copy()

    beat_seconds = 60.0 / bpm
    bar_seconds = beat_seconds * 4
    phrase_seconds = bar_seconds * 4
    bars = int(np.ceil(duration / bar_seconds))

    # Musical arrangement layers.
    layer_plan = [
        ("guitar", 0.16),
        ("piano", 0.12),
        ("flute", 0.10),
        ("sax", 0.09),
        ("wah", 0.12),
        ("bell", 0.08),
    ]

    loaded = {}

    for name, level in layer_plan:
        if name not in MELODIC_SAMPLES:
            continue

        filename, source_bpm = MELODIC_SAMPLES[name]

        audio = load_melodic_sample(filename)
        audio = match_sample_tempo(audio, source_bpm, bpm)

        loaded[name] = (audio, level)

    phrase_length = int(phrase_seconds * SR)

    # Arrange instruments in changing sections.
    for bar_no in range(bars):
        bar_start = int(bar_no * bar_seconds * SR)
        phrase_no = bar_no // 4
        section = phrase_no % 8

        # Intro: gentle entrance.
        if section == 0:
            active = ["piano", "guitar"]

        # Verse: leave room for vocals.
        elif section in (1, 2):
            active = ["guitar", "piano"]

        # Chorus: fuller instrumental sound.
        elif section in (3, 4):
            active = ["guitar", "piano", "flute", "bell"]

        # Bridge: reduce the arrangement.
        elif section == 5:
            active = ["piano", "sax"]

        # Final chorus.
        elif section == 6:
            active = ["guitar", "piano", "flute", "sax", "bell"]

        # Outro.
        else:
            active = ["guitar", "piano"]

        for name in active:
            if name not in loaded:
                continue

            audio, base_level = loaded[name]

            # Four-bar phrase placement.
            phrase = fit_phrase(audio, phrase_length)

            # Small variation between repeated phrases.
            variation = 0.85 + 0.15 * (
                (bar_no + len(name)) % 3
            )

            level = base_level * variation

            # Softer backing during verse sections.
            if section in (1, 2, 5):
                level *= 0.70

            # Keep the instrumental arrangement controlled.
            add_layer(
                mix,
                phrase,
                bar_start,
                level
            )

    # Smooth beginning and ending.
    fade_length = min(int(SR * 1.5), total // 2)

    if fade_length > 0:
        fade_in = np.linspace(
            0, 1, fade_length, dtype=np.float32
        )
        fade_out = fade_in[::-1]

        mix[:fade_length] *= fade_in[:, None]
        mix[-fade_length:] *= fade_out[:, None]

    # Final peak protection.
    peak = float(np.max(np.abs(mix)))

    if peak > 0.95:
        mix *= 0.95 / peak

    return np.clip(mix, -1, 1).astype(np.float32)
