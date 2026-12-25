
from pathlib import Path
from functools import lru_cache

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

ASSETS = Path(__file__).parent / "assets"
SR = 44100


@lru_cache(maxsize=64)
def load_sample(filename):
    path = ASSETS / filename

    if not path.exists():
        return np.zeros(1, dtype=np.float32)

    audio, rate = sf.read(path, dtype="float32")

    if audio.ndim == 2:
        audio = audio.mean(axis=1)

    if rate != SR:
        audio = resample_poly(audio, SR, rate)

    peak = np.max(np.abs(audio)) if len(audio) else 0
    if peak > 0:
        audio = audio / peak

    return audio.astype(np.float32)


def render_afrobeats_percussion(duration, bpm=102, sample_rate=SR):
    duration = max(8, min(float(duration), 240))
    bpm = max(75, min(float(bpm), 125))

    total = int(duration * sample_rate)
    mix = np.zeros((total, 2), dtype=np.float32)

    beat = 60.0 / bpm
    bar = beat * 4

    samples = {
        "kick": "soundza-acoustic-kick-drum.wav",
        "clap": "soundza-tight-hand-clap.wav",
        "snare": "soundza-crisp-snare-hit.wav",
        "hat": "soundza-tight-closed-hi-hat.wav",
        "open_hat": "soundza-crisp-open-hi-hat.wav",
        "conga": "soundza-warm-conga-hit.wav",
        "conga_slap": "soundza-conga-slap.wav",
        "bongo": "soundza-low-bongo-hit.wav",
        "shekere": "soundza-shekere-strike.wav",
        "udu": "soundza-warm-udu-hit.wav",
        "djembe": "soundza-djembe-slap.wav",
        "rim": "soundza-crisp-rimshot.wav",
    }

    def place(name, seconds, volume=0.7, pan=0.0):
        start = int(seconds * sample_rate)
        if start >= total:
            return

        audio = load_sample(samples[name])
        end = min(total, start + len(audio))
        if end <= start:
            return

        audio = audio[:end - start] * volume
        left = np.sqrt((1 - pan) / 2)
        right = np.sqrt((1 + pan) / 2)

        mix[start:end, 0] += audio * left
        mix[start:end, 1] += audio * right

    bars = int(np.ceil(duration / bar))

    for b in range(bars):
        base = b * bar

        # Kick and clap groove
        for beat_no in range(4):
            t = base + beat_no * beat
            if beat_no in (0, 2):
                place("kick", t, 0.85)

            if beat_no in (1, 3):
                place("clap", t, 0.48)

        # Syncopated African percussion
        for step in range(8):
            t = base + step * beat / 2

            place("hat", t, 0.20 if step % 2 else 0.30, 0.15)

            if step in (1, 4, 7):
                place("conga", t, 0.35, -0.25)

            if step in (2, 6):
                place("shekere", t, 0.28, 0.30)

            if step == 5:
                place("bongo", t, 0.32, -0.35)

        # Extra groove variations
        if b % 2 == 1:
            place("udu", base + beat * 1.5, 0.32, 0.25)
            place("conga_slap", base + beat * 3.5, 0.30, -0.2)

        # End-of-phrase fills
        if b % 4 == 3:
            place("djembe", base + beat * 3, 0.45)
            place("rim", base + beat * 3.5, 0.30)
            place("open_hat", base + beat * 3.75, 0.25)

    # Gentle fade-in and fade-out
    fade = min(int(sample_rate * 0.08), total // 2)
    if fade:
        ramp = np.linspace(0, 1, fade, dtype=np.float32)
        mix[:fade] *= ramp[:, None]
        mix[-fade:] *= ramp[::-1, None]

    # Prevent clipping
    peak = np.max(np.abs(mix))
    if peak > 0.98:
        mix *= 0.98 / peak

    return mix
