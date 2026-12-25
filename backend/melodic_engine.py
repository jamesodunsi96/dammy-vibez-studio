
from pathlib import Path
import io
import subprocess

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly
import imageio_ffmpeg

from sample_engine import render_afrobeats_percussion

ASSETS = Path(__file__).parent / "assets"
SR = 44100

MELODIC_SAMPLES = {
    "guitar": ("UBUSUKU_115BPM_Bm_Guitar.wav", 115),
    "wah": ("JOMO1_111_Am_WahWah_Guitar.wav", 111),
    "electric": ("Ignite_99BPM_Dbm_Electric Guitar Riff.wav", 99),
    "sax": ("JOMO3_115_Fm_Saxophone1.wav", 115),
    "bell": ("VENUS_Em_140_BELL.wav", 140),
    "piano": ("VENUS_Fm_170_PIANO.wav", 170),
    "flute": ("VINUS_Am_120_FLUTE.wav", 120),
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
        audio = audio / peak

    return audio.astype(np.float32)


def match_sample_tempo(audio, source_bpm, target_bpm):
    """Change sample duration while preserving pitch using FFmpeg."""
    ratio = float(target_bpm) / float(source_bpm)

    if abs(ratio - 1.0) < 0.01:
        return audio

    if not 0.5 <= ratio <= 2.0:
        raise ValueError("Tempo difference is outside the supported range.")

    source = io.BytesIO()
    sf.write(source, audio, SR, format="WAV", subtype="PCM_16")
    source.seek(0)

    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()

    result = subprocess.run(
        [
            ffmpeg,
            "-hide_banner",
            "-loglevel", "error",
            "-i", "pipe:0",
            "-af", f"atempo={ratio:.6f}",
            "-ar", str(SR),
            "-ac", "2",
            "-f", "wav",
            "pipe:1"
        ],
        input=source.read(),
        capture_output=True,
        check=True,
        timeout=90
    )

    stretched, rate = sf.read(
        io.BytesIO(result.stdout),
        dtype="float32",
        always_2d=True
    )

    if rate != SR or len(stretched) == 0:
        raise ValueError("Tempo matching produced invalid audio.")

    return stretched.astype(np.float32)


def make_phrase(sample, phrase_length):
    target = int(phrase_length * SR)

    if target <= 0:
        return np.zeros((0, 2), dtype=np.float32)

    if len(sample) == 0:
        raise ValueError("The selected melodic sample is empty.")

    repeats = int(np.ceil(target / len(sample)))
    repeated = np.tile(sample, (repeats, 1))[:target].copy()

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

    filename, source_bpm = MELODIC_SAMPLES[layer]

    total = int(duration * SR)
    beat_seconds = 60.0 / bpm
    bar_seconds = beat_seconds * 4
    phrase_seconds = bar_seconds * 4

    mix = render_afrobeats_percussion(
        duration=duration,
        bpm=bpm,
        sample_rate=SR
    ).copy()

    melody = load_melodic_sample(filename)

    # Match the sample's tempo to the selected song BPM.
    melody = match_sample_tempo(
        melody,
        source_bpm,
        bpm
    )

    phrase = make_phrase(melody, phrase_seconds)
    phrase_length = len(phrase)

    if phrase_length == 0:
        raise ValueError("Could not create a melodic phrase.")

    position = 0
    phrase_number = 0

    while position < total:
        end = min(position + phrase_length, total)
        count = end - position

        section = phrase_number % 8

        if section == 0:
            level = 0.12
        elif section in (1, 2, 5, 6):
            level = 0.18
        else:
            level = 0.24

        section_audio = phrase[:count].copy()

        fade = min(int(SR * 0.10), count // 2)

        if fade > 0:
            ramp = np.linspace(0, 1, fade, dtype=np.float32)
            section_audio[:fade] *= ramp[:, None]
            section_audio[-fade:] *= ramp[::-1, None]

        mix[position:end] += section_audio * level

        position = end
        phrase_number += 1

    peak = float(np.max(np.abs(mix)))

    if peak > 0.96:
        mix *= 0.96 / peak

    return np.clip(mix, -1, 1).astype(np.float32)
