
"""
DAMMY VIBES MUSIC PRODUCTION STUDIO
Professional Afrobeats Engine V2

Independent experimental instrumental renderer.
Does not replace or modify the existing V1 engine.

Output:
- 22,050 Hz stereo WAV-ready float32 audio
- Deterministic generation using a seed
- Intro, verse, lift, chorus and bridge arrangement
- Procedural Afrobeats drums, bass, chords and melody
"""

import numpy as np


SAMPLE_RATE = 22050

NOTE_NAMES = [
    "C", "C#", "D", "D#", "E", "F",
    "F#", "G", "G#", "A", "A#", "B"
]

KEY_ALIASES = {
    "DB": "C#",
    "EB": "D#",
    "GB": "F#",
    "AB": "G#",
    "BB": "A#",
}


def _normalise_key(key):
    value = str(key).strip().upper()
    value = KEY_ALIASES.get(value, value)

    if value not in NOTE_NAMES:
        raise ValueError(
            f"Unsupported key: {key}. Use a standard musical key."
        )

    return NOTE_NAMES.index(value)


def _envelope(length, attack=0.01, release=0.08):
    if length <= 0:
        return np.zeros(0, dtype=np.float32)

    t = np.arange(length) / SAMPLE_RATE
    env = np.ones(length, dtype=np.float32)

    attack_samples = min(
        length, int(max(0, attack) * SAMPLE_RATE)
    )
    release_samples = min(
        length, int(max(0, release) * SAMPLE_RATE)
    )

    if attack_samples > 0:
        env[:attack_samples] = np.linspace(
            0, 1, attack_samples, endpoint=False
        )

    if release_samples > 0:
        env[-release_samples:] *= np.linspace(
            1, 0, release_samples
        )

    return env


def _add_tone(audio, start, duration, frequency,
              amplitude, rng, waveform="sine",
              attack=0.01, release=0.08,
              pan=0.0):
    start_index = int(start * SAMPLE_RATE)
    length = int(duration * SAMPLE_RATE)

    if length <= 0 or start_index >= len(audio):
        return

    length = min(length, len(audio) - start_index)

    t = np.arange(length) / SAMPLE_RATE
    phase = 2 * np.pi * frequency * t

    if waveform == "triangle":
        wave = (2 / np.pi) * np.arcsin(np.sin(phase))
    elif waveform == "saw":
        wave = 2 * ((frequency * t) % 1) - 1
    else:
        wave = np.sin(phase)

    env = _envelope(length, attack, release)
    signal = wave * env * amplitude

    # Simple stereo panning.
    left = np.sqrt((1 - pan) / 2)
    right = np.sqrt((1 + pan) / 2)

    audio[start_index:start_index + length, 0] += signal * left
    audio[start_index:start_index + length, 1] += signal * right


def _add_kick(audio, start, amplitude, rng):
    length = int(0.22 * SAMPLE_RATE)
    start_index = int(start * SAMPLE_RATE)

    if start_index >= len(audio):
        return

    length = min(length, len(audio) - start_index)
    t = np.arange(length) / SAMPLE_RATE

    frequency = 95 - 55 * np.minimum(t / 0.22, 1)
    phase = 2 * np.pi * np.cumsum(frequency) / SAMPLE_RATE

    body = np.sin(phase) * np.exp(-t * 18)
    click = rng.normal(0, 0.018, length) * np.exp(-t * 100)

    signal = (body + click) * amplitude

    audio[start_index:start_index + length, 0] += signal * 0.707
    audio[start_index:start_index + length, 1] += signal * 0.707


def _add_snare(audio, start, amplitude, rng):
    length = int(0.16 * SAMPLE_RATE)
    start_index = int(start * SAMPLE_RATE)

    if start_index >= len(audio):
        return

    length = min(length, len(audio) - start_index)
    t = np.arange(length) / SAMPLE_RATE

    noise = rng.normal(0, 1, length)
    tone = np.sin(2 * np.pi * 190 * t)

    signal = (
        noise * np.exp(-t * 28) * 0.7
        + tone * np.exp(-t * 20) * 0.3
    ) * amplitude

    audio[start_index:start_index + length, 0] += signal * 0.707
    audio[start_index:start_index + length, 1] += signal * 0.707


def _add_hat(audio, start, amplitude, rng, pan=0.0):
    length = int(0.055 * SAMPLE_RATE)
    start_index = int(start * SAMPLE_RATE)

    if start_index >= len(audio):
        return

    length = min(length, len(audio) - start_index)
    t = np.arange(length) / SAMPLE_RATE

    noise = rng.normal(0, 1, length)
    signal = noise * np.exp(-t * 75) * amplitude

    left = np.sqrt((1 - pan) / 2)
    right = np.sqrt((1 + pan) / 2)

    audio[start_index:start_index + length, 0] += signal * left
    audio[start_index:start_index + length, 1] += signal * right


def _add_percussion(audio, start, amplitude, rng, pan=0.0):
    length = int(0.11 * SAMPLE_RATE)
    start_index = int(start * SAMPLE_RATE)

    if start_index >= len(audio):
        return

    length = min(length, len(audio) - start_index)
    t = np.arange(length) / SAMPLE_RATE

    frequency = rng.uniform(150, 280)
    tone = np.sin(2 * np.pi * frequency * t)
    noise = rng.normal(0, 0.3, length)

    signal = (
        tone * 0.7 + noise * 0.3
    ) * np.exp(-t * 24) * amplitude

    left = np.sqrt((1 - pan) / 2)
    right = np.sqrt((1 + pan) / 2)

    audio[start_index:start_index + length, 0] += signal * left
    audio[start_index:start_index + length, 1] += signal * right


def _midi_frequency(note):
    return 440.0 * (2.0 ** ((note - 69) / 12.0))


def render_professional_afrobeats_v2(
    bpm=104,
    duration=30,
    key="A",
    energy="medium",
    seed=7
):
    """
    Render a procedural Afrobeats instrumental.

    Returns:
        numpy.ndarray: stereo float32 audio, shape (samples, 2)
    """

    bpm = float(bpm)
    duration = float(duration)
    energy = str(energy).strip().lower()

    if not 75 <= bpm <= 125:
        raise ValueError("BPM must be between 75 and 125.")

    if not 8 <= duration <= 180:
        raise ValueError("Duration must be between 8 and 180 seconds.")

    if energy not in ("low", "medium", "high"):
        raise ValueError("Energy must be low, medium or high.")

    root = _normalise_key(key)
    rng = np.random.default_rng(seed)

    total_samples = int(duration * SAMPLE_RATE)
    audio = np.zeros((total_samples, 2), dtype=np.float32)

    beat = 60.0 / bpm
    bar = beat * 4
    eighth = beat / 2
    sixteenth = beat / 4

    energy_level = {
        "low": 0.65,
        "medium": 0.85,
        "high": 1.0,
    }[energy]

    # Minor-key Afrobeats progression:
    # i - VI - III - VII
    chord_intervals = [
        [0, 3, 7],
        [8, 0, 3],
        [3, 7, 10],
        [10, 2, 5],
    ]

    scale = [0, 2, 3, 5, 7, 8, 10]

    bars = int(np.ceil(duration / bar))

    for bar_index in range(bars):
        bar_start = bar_index * bar

        if bar_start >= duration:
            break

        section_position = (bar_start / duration)

        if section_position < 0.12:
            section = "intro"
            drum_level = 0.35
        elif section_position < 0.48:
            section = "verse"
            drum_level = 0.72
        elif section_position < 0.60:
            section = "lift"
            drum_level = 0.85
        elif section_position < 0.86:
            section = "chorus"
            drum_level = 1.0
        else:
            section = "bridge"
            drum_level = 0.70

        chord = chord_intervals[bar_index % len(chord_intervals)]
        chord_root = root + chord[0]

        # Warm chord stabs and soft harmonic bed.
        if section != "intro" or bar_index % 2 == 0:
            chord_time = bar_start + beat * 0.5

            for interval in chord:
                frequency = _midi_frequency(
                    48 + chord_root + interval
                )

                _add_tone(
                    audio,
                    chord_time,
                    min(bar * 0.8, duration - chord_time),
                    frequency,
                    0.035 * energy_level,
                    rng,
                    waveform="triangle",
                    attack=0.08,
                    release=0.25,
                    pan=float(rng.uniform(-0.3, 0.3))
                )

        # Bass phrase.
        bass_pattern = [0, 0, 7, 0, 3, 7, 0, 10]

        for step, interval in enumerate(bass_pattern):
            bass_time = bar_start + step * eighth

            if bass_time >= duration:
                continue

            if section == "intro" and step % 2:
                continue

            note = 36 + root + interval
            frequency = _midi_frequency(note)

            _add_tone(
                audio,
                bass_time,
                min(eighth * 0.85, duration - bass_time),
                frequency,
                0.16 * energy_level * drum_level,
                rng,
                attack=0.005,
                release=0.07
            )

        # Drums and syncopated percussion.
        for step in range(16):
            event_time = bar_start + step * sixteenth

            if event_time >= duration:
                continue

            # Kick pattern with syncopated accents.
            kick_steps = [0, 6, 8, 11, 14]

            if step in kick_steps:
                if section != "intro" or step in [0, 8]:
                    kick_amplitude = (
                        0.45 * energy_level * drum_level
                    )
                    _add_kick(
                        audio, event_time, kick_amplitude, rng
                    )

            # Backbeat.
            if step in [4, 12] and section != "intro":
                _add_snare(
                    audio,
                    event_time,
                    0.22 * energy_level * drum_level,
                    rng
                )

            # Shakers and hi-hats.
            if step % 2 == 0:
                hat_amplitude = (
                    0.055 * energy_level * drum_level
                )
                _add_hat(
                    audio,
                    event_time,
                    hat_amplitude,
                    rng,
                    pan=(-0.35 if step % 4 == 0 else 0.35)
                )

            # Hand percussion accents.
            if step in [3, 7, 10, 15] and section != "intro":
                _add_percussion(
                    audio,
                    event_time,
                    0.13 * energy_level * drum_level,
                    rng,
                    pan=float(rng.choice([-0.5, 0.5]))
                )

        # Short melodic hook in lift and chorus sections.
        if section in ("lift", "chorus"):
            melody_pattern = [0, 3, 5, 7, 5, 3, 2, 0]

            for step, scale_index in enumerate(melody_pattern):
                melody_time = bar_start + step * eighth

                if melody_time >= duration:
                    continue

                interval = scale[scale_index % len(scale)]
                octave = 12 if section == "chorus" else 0

                frequency = _midi_frequency(
                    72 + root + interval + octave
                )

                _add_tone(
                    audio,
                    melody_time,
                    min(eighth * 0.55, duration - melody_time),
                    frequency,
                    0.075 * energy_level,
                    rng,
                    waveform="triangle",
                    attack=0.008,
                    release=0.12,
                    pan=float(rng.uniform(-0.25, 0.25))
                )

    # Gentle fade at the beginning and end.
    fade_length = min(
        int(0.025 * SAMPLE_RATE),
        total_samples // 2
    )

    if fade_length > 0:
        fade = np.linspace(0, 1, fade_length, dtype=np.float32)
        audio[:fade_length] *= fade[:, None]
        audio[-fade_length:] *= fade[::-1, None]

    # Conservative peak protection.
    peak = float(np.max(np.abs(audio)))

    if peak > 0.92:
        audio *= 0.92 / peak

    return np.asarray(audio, dtype=np.float32)
