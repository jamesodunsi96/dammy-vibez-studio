
import numpy as np
from scipy.signal import butter, sosfilt, find_peaks

SR = 44100


def analyze_vocal(audio, sample_rate=SR):
    """
    Analyze an uploaded vocal recording.
    Accepts mono or stereo NumPy audio.
    Returns basic vocal measurements.
    """

    audio = np.asarray(audio, dtype=np.float32)

    if audio.size == 0:
        raise ValueError("The vocal recording is empty.")

    if audio.ndim == 2:
        mono = np.mean(audio, axis=1)
    elif audio.ndim == 1:
        mono = audio
    else:
        raise ValueError("Unsupported audio format.")

    if sample_rate < 8000:
        raise ValueError("Audio sample rate is too low.")

    mono = np.nan_to_num(mono)

    duration = len(mono) / sample_rate

    if duration < 3:
        raise ValueError("Please upload at least 3 seconds of audio.")

    peak = float(np.max(np.abs(mono)))
    rms = float(np.sqrt(np.mean(mono ** 2)))

    # Divide audio into short analysis frames.
    frame_size = int(sample_rate * 0.05)
    hop_size = int(sample_rate * 0.025)

    frame_levels = []

    for start in range(0, len(mono) - frame_size, hop_size):
        frame = mono[start:start + frame_size]
        level = float(np.sqrt(np.mean(frame ** 2)))
        frame_levels.append(level)

    levels = np.asarray(frame_levels)

    if len(levels) == 0:
        raise ValueError("Not enough audio to analyze.")

    # Estimate active vocal sections.
    threshold = max(float(np.max(levels)) * 0.08, 0.002)
    active = levels > threshold

    active_ratio = float(np.mean(active))
    quiet_ratio = 1.0 - active_ratio

    # Estimate tempo from changes in frame energy.
    novelty = np.maximum(np.diff(levels), 0)

    estimated_bpm = None

    if len(novelty) > 20 and np.std(novelty) > 0:
        novelty = novelty - np.mean(novelty)

        min_bpm = 65
        max_bpm = 180

        min_lag = int(
            60 / max_bpm / 0.025
        )

        max_lag = int(
            60 / min_bpm / 0.025
        )

        max_lag = min(max_lag, len(novelty) - 1)

        correlations = np.correlate(
            novelty,
            novelty,
            mode="full"
        )[len(novelty) - 1:]

        if max_lag > min_lag:
            search = correlations[min_lag:max_lag + 1]

            if len(search) > 0:
                best_lag = int(np.argmax(search)) + min_lag
                bpm = 60 / (best_lag * 0.025)

                if 65 <= bpm <= 180:
                    estimated_bpm = round(float(bpm), 1)

    # Estimate the strongest pitch in active frames.
    # This is a rough pitch estimate, not a guaranteed key detection.
    pitch_values = []

    for start in range(0, len(mono) - int(sample_rate * 0.04),
                       int(sample_rate * 0.08)):

        frame = mono[start:start + int(sample_rate * 0.04)]

        if np.sqrt(np.mean(frame ** 2)) < threshold:
            continue

        frame = frame - np.mean(frame)

        min_lag = int(sample_rate / 800)
        max_lag = int(sample_rate / 75)

        if len(frame) <= max_lag:
            continue

        correlation = np.correlate(
            frame,
            frame,
            mode="full"
        )[len(frame) - 1:]

        region = correlation[min_lag:max_lag]

        if len(region) == 0:
            continue

        lag = int(np.argmax(region)) + min_lag

        if lag > 0:
            pitch = sample_rate / lag

            if 75 <= pitch <= 800:
                pitch_values.append(pitch)

    median_pitch = (
        round(float(np.median(pitch_values)), 1)
        if pitch_values else None
    )

    return {
        "duration_seconds": round(duration, 2),
        "sample_rate": int(sample_rate),
        "peak_level": round(peak, 4),
        "average_rms": round(rms, 4),
        "active_vocal_percent": round(active_ratio * 100, 1),
        "quiet_percent": round(quiet_ratio * 100, 1),
        "estimated_bpm": estimated_bpm,
        "median_pitch_hz": median_pitch,
        "pitch_estimate_note": (
            "Approximate pitch only; not a confirmed musical key."
        )
    }
