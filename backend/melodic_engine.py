
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

from sample_engine import render_afrobeats_percussion

ASSETS = Path(__file__).parent / "assets"
SR = 44100

MELODIC_SAMPLES = {
    "guitar": "UBUSUKU_115BPM_Bm_Guitar.wav",
    "wah": "JOMO1_111_Am_WahWah_Guitar.wav",
    "electric": "Ignite_99BPM_Dbm_Electric Guitar Riff.wav",
    "sax": "JOMO3_115_Fm_Saxophone1.wav",
    "bell": "VENUS_Em_140_BELL.wav",
    "piano": "VENUS_Fm_170_PIANO.wav",
    "flute": "VINUS_Am_120_FLUTE.wav",
}


def load_melodic_sample(filename):
    path = ASSETS / filename

    if not path.exists():
        raise FileNotFoundError(f"Missing sample: {filename}")

    audio, rate = sf.read(path, dtype="float32")

    if audio.ndim == 1:
        audio = np.column_stack((audio, audio))

    if rate != SR:
        audio = resample_poly(audio, SR, rate, axis=0)

    peak = float(np.max(np.abs(audio)))

    if peak > 0:
        audio /= peak

    return audio.astype(np.float32)


def make_phrase(sample, phrase_length):
    """Fit a sample phrase to a musical section without pitch shifting."""
    target = int(phrase_length * SR)

    if target <= 0:
        return np.zeros((0, 2), dtype=np.float32)

    if len(sample) == 0:
        return np.zeros((target, 2), dtype=np.float32)

    # Repeat the original sample at its original pitch.
    repeats = int(np.ceil(target / len(sample)))
    repeated = np.tile(sample, (repeats, 1))[:target].copy()

    # Smooth the joins between repetitions.
    crossfade = min(int(SR * 0.035), len(sample) // 4)

    if crossfade > 0 and len(sample) > crossfade:
        for position in range(len(sample), target, len(sample)):
            start = position - crossfade
            end = min(position, target)

            if start < 0 or end <= start:
                continue

            count = end - start
            fade = np.linspace(0, 1, count, dtype=np.float32)

            previous = repeated[start:end].copy()
            incoming = sample[:count]

            repeated[start:end] = (
                previous * (1 - fade[:, None])
                + incoming * fade[:, None]
            )

    return repeated


def render_melodic_test(duration=16, bpm=100, layer="guitar"):
    duration = float(duration)
    bpm = float(bpm)

    if not 8 <= duration <= 60:
        raise ValueError("Duration must be between 8 and 60 seconds.")

    if not 75 <= bpm <= 125:
        raise ValueError("BPM must be between 75 and 125.")

    if layer not in MELODIC_SAMPLES:
        raise ValueError("Unknown melodic layer.")

    total = int(duration * SR)
    beat_seconds = 60.0 / bpm
    bar_seconds = beat_seconds * 4
    phrase_seconds = bar_seconds * 4

    mix = render_afrobeats_percussion(
        duration=duration,
        bpm=bpm,
        sample_rate=SR
    ).copy()

    melody = load_melodic_sample(MELODIC_SAMPLES[layer])

    # Divide the song into 4-bar phrases.
    phrase = make_phrase(melody, phrase_seconds)
    phrase_length = len(phrase)

    if phrase_length == 0:
        raise ValueError("The selected melodic sample is empty.")

    # Add the melody in changing musical sections.
    position = 0
    phrase_number = 0

    while position < total:
        end = min(position + phrase_length, total)
        count = end - position

        section = phrase_number % 8

        # Intro: gentle melody.
        # Verse: restrained melody.
        # Chorus: fuller melody.
        if section == 0:
            level = 0.12
        elif section in (1, 2, 5, 6):
            level = 0.18
        else:
            level = 0.24

        section_audio = phrase[:count].copy()

        # Give each phrase a smooth beginning and ending.
        fade = min(int(SR * 0.10), count // 2)

        if fade > 0:
            ramp = np.linspace(0, 1, fade, dtype=np.float32)
            section_audio[:fade] *= ramp[:, None]
            section_audio[-fade:] *= ramp[::-1, None]

        mix[position:end] += section_audio * level

        position = end
        phrase_number += 1

    # Keep the percussion and melody balanced.
    peak = float(np.max(np.abs(mix)))

    if peak > 0.96:
        mix *= 0.96 / peak

    return np.clip(mix, -1, 1).astype(np.float32)
