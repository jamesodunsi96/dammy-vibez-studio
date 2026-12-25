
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
        audio = audio / peak

    return audio.astype(np.float32)


def render_melodic_test(
    duration=16,
    bpm=100,
    layer="guitar"
):
    duration = float(duration)
    bpm = float(bpm)

    if not 8 <= duration <= 60:
        raise ValueError("Duration must be between 8 and 60 seconds.")

    if not 75 <= bpm <= 125:
        raise ValueError("BPM must be between 75 and 125.")

    if layer not in MELODIC_SAMPLES:
        raise ValueError("Unknown melodic layer.")

    total = int(duration * SR)

    # Start with the approved real-sample percussion engine.
    mix = render_afrobeats_percussion(
        duration=duration,
        bpm=bpm,
        sample_rate=SR
    ).copy()

    # Load one real melodic recording without changing its pitch.
    melody = load_melodic_sample(MELODIC_SAMPLES[layer])

    # Fit the sample into the test duration.
    length = min(total, len(melody))
    melody = melody[:length].copy()

    # Give the melody a gentle fade at its boundaries.
    fade = min(int(SR * 0.12), length // 2)

    if fade > 0:
        ramp = np.linspace(0, 1, fade, dtype=np.float32)
        melody[:fade] *= ramp[:, None]
        melody[-fade:] *= ramp[::-1, None]

    # Keep the percussion forward and melody underneath it.
    mix[:length] += melody * 0.22

    # Prevent clipping.
    peak = float(np.max(np.abs(mix)))

    if peak > 0.96:
        mix *= 0.96 / peak

    return np.clip(mix, -1, 1).astype(np.float32)
