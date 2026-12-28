
"""
DAMMY VIBES MUSIC PRODUCTION STUDIO
Experimental Professional Afrobeats Engine V3

Independent procedural renderer. It does not replace V1, V2, or /produce-song.
This version improves rhythmic variation, layered synthesis, musical phrasing,
stereo placement, and conservative output conditioning.

Note: all instruments are synthesized; this is not a sample-library renderer.
"""
import numpy as np

SAMPLE_RATE = 22050
NOTE_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
KEY_ALIASES = {"DB": "C#", "EB": "D#", "GB": "F#", "AB": "G#", "BB": "A#"}


def _key_index(key):
    name = KEY_ALIASES.get(str(key).strip().upper(), str(key).strip().upper())
    if name not in NOTE_NAMES:
        raise ValueError(f"Unsupported key: {key}. Use a standard musical key.")
    return NOTE_NAMES.index(name)


def _freq(midi):
    return 440.0 * 2.0 ** ((midi - 69.0) / 12.0)


def _pan_add(audio, start, signal, pan=0.0):
    i = max(0, int(round(start * SAMPLE_RATE)))
    if i >= len(audio):
        return
    signal = np.asarray(signal, dtype=np.float32)[:len(audio) - i]
    p = float(np.clip(pan, -1.0, 1.0))
    audio[i:i + len(signal), 0] += signal * np.sqrt((1.0 - p) * 0.5)
    audio[i:i + len(signal), 1] += signal * np.sqrt((1.0 + p) * 0.5)


def _env(n, attack, release):
    if n <= 0:
        return np.zeros(0, dtype=np.float32)
    e = np.ones(n, dtype=np.float32)
    a = min(n, max(1, int(attack * SAMPLE_RATE)))
    r = min(n, max(1, int(release * SAMPLE_RATE)))
    e[:a] = np.linspace(0.0, 1.0, a, endpoint=False)
    e[-r:] *= np.linspace(1.0, 0.0, r)
    return e


def _tone(audio, start, dur, hz, amp, kind="sine", attack=0.008,
          release=0.12, pan=0.0, detune=0.0):
    n = int(max(0.0, dur) * SAMPLE_RATE)
    if n <= 0 or start >= len(audio) / SAMPLE_RATE:
        return
    t = np.arange(n, dtype=np.float32) / SAMPLE_RATE
    phase = 2.0 * np.pi * hz * t
    if kind == "saw":
        wave = 2.0 * ((hz * t) % 1.0) - 1.0
        wave = 0.65 * wave + 0.35 * np.sin(phase)
    elif kind == "pluck":
        wave = np.sin(phase) + 0.28 * np.sin(phase * 2.01) + 0.10 * np.sin(phase * 3.0)
    elif kind == "soft":
        wave = 0.75 * np.sin(phase) + 0.25 * np.sin(phase * 2.0)
    else:
        wave = np.sin(phase)
    if detune:
        wave = 0.75 * wave + 0.25 * np.sin(2.0 * np.pi * hz * (1.0 + detune) * t)
    _pan_add(audio, start, wave * _env(n, attack, release) * amp, pan)


def _kick(audio, start, amp):
    n = int(0.24 * SAMPLE_RATE)
    t = np.arange(n, dtype=np.float32) / SAMPLE_RATE
    f = 118.0 - 72.0 * np.minimum(t / 0.24, 1.0)
    phase = 2.0 * np.pi * np.cumsum(f) / SAMPLE_RATE
    body = np.sin(phase) * np.exp(-t * 15.5)
    click = np.sin(2.0 * np.pi * 1700.0 * t) * np.exp(-t * 115.0) * 0.10
    _pan_add(audio, start, (body + click) * amp, 0.0)


def _snare(audio, start, amp, rng):
    n = int(0.19 * SAMPLE_RATE)
    t = np.arange(n, dtype=np.float32) / SAMPLE_RATE
    noise = rng.normal(0.0, 1.0, n).astype(np.float32)
    body = np.sin(2.0 * np.pi * 185.0 * t) * np.exp(-t * 20.0)
    snap = noise * np.exp(-t * 25.0)
    _pan_add(audio, start, (0.68 * snap + 0.32 * body) * amp, 0.0)


def _hat(audio, start, amp, rng, pan):
    n = int(0.045 * SAMPLE_RATE)
    t = np.arange(n, dtype=np.float32) / SAMPLE_RATE
    noise = rng.normal(0.0, 1.0, n).astype(np.float32)
    bright = np.concatenate(([0.0], np.diff(noise)))
    _pan_add(audio, start, bright * np.exp(-t * 82.0) * amp, pan)


def _perc(audio, start, amp, rng, pan):
    n = int(0.105 * SAMPLE_RATE)
    t = np.arange(n, dtype=np.float32) / SAMPLE_RATE
    f = rng.uniform(190.0, 360.0)
    ring = np.sin(2.0 * np.pi * f * t) * np.exp(-t * 28.0)
    tick = rng.normal(0.0, 0.18, n).astype(np.float32) * np.exp(-t * 90.0)
    _pan_add(audio, start, (ring + tick) * amp, pan)


def _compress_and_limit(audio):
    peak = float(np.max(np.abs(audio))) if audio.size else 0.0
    if peak > 0.0:
        threshold = 0.72
        audio[:] = np.sign(audio) * np.where(
            np.abs(audio) <= threshold,
            np.abs(audio),
            threshold + (1.0 - threshold) * np.tanh((np.abs(audio) - threshold) / (1.0 - threshold))
        )
        peak = float(np.max(np.abs(audio)))
        if peak > 0.95:
            audio *= 0.95 / peak
    return audio


def render_professional_afrobeats_v3(
    bpm=104, duration=30, key="A", energy="medium", seed=31
):
    """Return stereo float32 audio at 22,050 Hz."""
    bpm = float(bpm)
    duration = float(duration)
    energy = str(energy).strip().lower()
    if not 75 <= bpm <= 125:
        raise ValueError("BPM must be between 75 and 125.")
    if not 8 <= duration <= 180:
        raise ValueError("Duration must be between 8 and 180 seconds.")
    if energy not in ("low", "medium", "high"):
        raise ValueError("Energy must be low, medium or high.")

    root = _key_index(key)
    rng = np.random.default_rng(seed)
    total = int(duration * SAMPLE_RATE)
    audio = np.zeros((total, 2), dtype=np.float32)
    beat = 60.0 / bpm
    bar = 4.0 * beat
    step = beat / 4.0
    level = {"low": 0.72, "medium": 0.88, "high": 1.0}[energy]
    chords = [[0, 3, 7], [8, 0, 3], [3, 7, 10], [10, 2, 5]]
    scale = [0, 2, 3, 5, 7, 8, 10]
    bars = int(np.ceil(duration / bar))

    for bi in range(bars):
        start = bi * bar
        if start >= duration:
            break
        pos = start / duration
        if pos < 0.10:
            section, drum = "intro", 0.32
        elif pos < 0.45:
            section, drum = "verse", 0.72
        elif pos < 0.58:
            section, drum = "lift", 0.86
        elif pos < 0.86:
            section, drum = "chorus", 1.0
        else:
            section, drum = "outro", 0.62
        chord = chords[bi % len(chords)]
        chord_root = root + chord[0]

        if section != "intro" or bi % 2 == 0:
            for j, interval in enumerate(chord):
                _tone(audio, start + 0.12 + j * 0.012,
                      min(bar * 0.92, duration - start - 0.12),
                      _freq(48 + chord_root + interval), 0.026 * level,
                      "soft", 0.12, 0.32, (-0.48, 0.0, 0.48)[j], 0.002)

        bass_steps = [(0, 0), (3, 7), (6, 0), (9, 3), (11, 7), (14, 0)]
        for k, (s, interval) in enumerate(bass_steps):
            if section == "intro" and s not in (0, 8):
                continue
            when = start + s * step
            if when >= duration:
                continue
            note = 36 + root + interval
            _tone(audio, when, min(step * 1.65, duration - when),
                  _freq(note), 0.135 * level * drum, "soft",
                  0.004, 0.075, 0.0)
            if section == "chorus" and k in (1, 4):
                _tone(audio, when + step * 0.08, min(step, duration - when),
                      _freq(note + 12), 0.035 * level, "sine",
                      0.004, 0.06, 0.0)

        kick_sets = ([0, 7, 8, 14], [0, 5, 8, 11, 14], [0, 6, 10, 15], [0, 7, 10, 12, 15])
        kick_steps = kick_sets[bi % len(kick_sets)]
        for s in kick_steps:
            if section == "intro" and s not in (0, 8):
                continue
            when = start + s * step
            if when < duration:
                _kick(audio, when, 0.39 * level * drum)

        if section != "intro":
            for s in (4, 12):
                when = start + s * step
                if when < duration:
                    _snare(audio, when, 0.19 * level * drum, rng)

        for s in range(16):
            if s % 2 == 0 or (section == "chorus" and s in (3, 7, 11, 15)):
                when = start + s * step
                if when < duration:
                    velocity = 0.040 if s % 4 == 0 else 0.028
                    _hat(audio, when, velocity * level * drum, rng,
                         -0.42 if s % 4 == 0 else 0.42)
            if section != "intro" and s in (3, 7, 10, 15):
                when = start + s * step
                if when < duration:
                    _perc(audio, when, 0.085 * level * drum, rng,
                          (-0.55, 0.55)[(s + bi) % 2])

        if section in ("lift", "chorus"):
            motif = [0, 3, 5, 7, 5, 3, 2, 0]
            for s, degree in enumerate(motif):
                when = start + s * beat / 2.0
                if when >= duration:
                    continue
                octave = 12 if section == "chorus" else 0
                note = 72 + root + scale[degree % len(scale)] + (12 * (degree // len(scale))) + octave
                _tone(audio, when, min(beat * 0.34, duration - when),
                      _freq(note), 0.052 * level, "pluck",
                      0.006, 0.13, (-0.25 if s % 2 == 0 else 0.25),
                      0.0015)

        if section == "lift" or (section == "verse" and bi % 4 == 3):
            for s in (12, 13, 14, 15):
                when = start + s * step
                if when < duration:
                    _perc(audio, when, 0.075 * level, rng,
                          -0.4 if s % 2 else 0.4)

    fade = min(int(0.035 * SAMPLE_RATE), total // 2)
    if fade > 0:
        ramp = np.linspace(0.0, 1.0, fade, dtype=np.float32)
        audio[:fade] *= ramp[:, None]
        audio[-fade:] *= ramp[::-1, None]
    return np.asarray(_compress_and_limit(audio), dtype=np.float32)
