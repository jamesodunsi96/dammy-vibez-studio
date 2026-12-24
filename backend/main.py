import io
import logging
import subprocess

import imageio_ffmpeg
import numpy as np
import soundfile as sf

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from scipy.signal import butter, sosfiltfilt

logger = logging.getLogger(__name__)
app = FastAPI(title="DAMMY VIBES Audio Engine")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    return {
        "ok": True,
        "service": "dammy-vibes-audio-engine"
    }

@app.post("/generate-instrumental")
async def generate_instrumental(
    bpm: int = Form(110),
    genre: str = Form("Afrobeats"),
    duration: int = Form(30)
):
    if bpm < 60 or bpm > 180:
        raise HTTPException(400, "BPM must be between 60 and 180.")

    if duration not in [15, 30, 45]:
        raise HTTPException(400, "Duration must be 15, 30 or 45 seconds.")

    genres = [
        "Afrobeats", "Afropop", "Amapiano", "Hip-hop",
        "R&B", "Gospel", "Dancehall", "Afro-fusion"
    ]

    if genre not in genres:
        raise HTTPException(400, "Unsupported genre.")

    sr = 22050
    total = int(sr * duration)
    beat = 60.0 / bpm
    step = beat / 4

    mix = np.zeros(total, dtype=np.float64)
    rng = np.random.default_rng(12)

    def add_sound(sound, start):
        position = int(start * sr)
        if position >= total or position < 0:
            return
        length = min(len(sound), total - position)
        if length > 0:
            mix[position:position + length] += sound[:length]

    def kick():
        length = int(sr * 0.22)
        t = np.arange(length) / sr
        frequency = 90 * np.exp(-t * 18) + 42
        phase = 2 * np.pi * np.cumsum(frequency) / sr
        return np.sin(phase) * np.exp(-t * 19) * 0.9

    def snare():
        length = int(sr * 0.16)
        t = np.arange(length) / sr
        noise = rng.normal(0, 1, length)
        envelope = np.exp(-t * 24)
        tone = np.sin(2 * np.pi * 190 * t)
        return (noise * 0.65 + tone * 0.35) * envelope * 0.32

    def hat(open_hat=False):
        length = int(sr * (0.13 if open_hat else 0.045))
        t = np.arange(length) / sr
        noise = rng.normal(0, 1, length)
        decay = 18 if open_hat else 85
        return noise * np.exp(-t * decay) * 0.12

    def bass(freq):
        length = int(sr * 0.34)
        t = np.arange(length) / sr
        envelope = np.minimum(t * 35, 1) * np.exp(-t * 3.5)
        wave = (
            np.sin(2 * np.pi * freq * t)
            + 0.25 * np.sin(4 * np.pi * freq * t)
        )
        return wave * envelope * 0.35

    def chord(freqs):
        length = int(sr * 0.85)
        t = np.arange(length) / sr
        envelope = np.minimum(t * 8, 1) * np.exp(-t * 1.7)
        sound = sum(
            np.sin(2 * np.pi * f * t) for f in freqs
        ) / len(freqs)
        return sound * envelope * 0.12

    def pluck(freq):
        length = int(sr * 0.30)
        t = np.arange(length) / sr
        envelope = np.exp(-t * 12)
        wave = (
            np.sin(2 * np.pi * freq * t)
            + 0.25 * np.sin(4 * np.pi * freq * t)
        )
        return wave * envelope * 0.16

    # Chord progression and rhythm variation by genre.
    progressions = {
        "Afrobeats": [
            [220, 261.63, 329.63],
            [196, 246.94, 293.66],
            [174.61, 220, 261.63],
            [196, 246.94, 293.66]
        ],
        "Afropop": [
            [261.63, 329.63, 392],
            [220, 261.63, 329.63],
            [174.61, 220, 261.63],
            [196, 246.94, 293.66]
        ],
        "Amapiano": [
            [220, 261.63, 329.63],
            [174.61, 220, 261.63],
            [196, 246.94, 293.66],
            [220, 261.63, 329.63]
        ],
        "Hip-hop": [
            [130.81, 164.81, 196],
            [146.83, 174.61, 220],
            [110, 130.81, 164.81],
            [130.81, 164.81, 196]
        ],
        "R&B": [
            [220, 261.63, 329.63],
            [196, 246.94, 293.66],
            [174.61, 220, 261.63],
            [196, 246.94, 293.66]
        ],
        "Gospel": [
            [261.63, 329.63, 392],
            [220, 261.63, 329.63],
            [174.61, 220, 261.63],
            [196, 246.94, 293.66]
        ],
        "Dancehall": [
            [220, 261.63, 329.63],
            [196, 246.94, 293.66],
            [220, 261.63, 329.63],
            [174.61, 220, 261.63]
        ],
        "Afro-fusion": [
            [220, 261.63, 329.63],
            [174.61, 220, 261.63],
            [196, 246.94, 293.66],
            [220, 261.63, 329.63]
        ]
    }

    progression = progressions[genre]

    for bar in range(int(np.ceil(duration / (beat * 4)))):
        bar_start = bar * beat * 4
        chord_notes = progression[bar % len(progression)]

        add_sound(chord(chord_notes), bar_start)

        for beat_number in range(4):
            t = bar_start + beat_number * beat

            # Kick patterns.
            if genre == "Hip-hop":
                if beat_number in [0, 2]:
                    add_sound(kick(), t)
            elif genre == "Amapiano":
                if beat_number in [0, 2]:
                    add_sound(kick(), t)
                if beat_number == 3:
                    add_sound(kick(), t + beat * 0.5)
            else:
                if beat_number in [0, 2]:
                    add_sound(kick(), t)
                if genre in ["Afrobeats", "Afro-fusion"] and beat_number == 3:
                    add_sound(kick(), t + beat * 0.5)

            # Snare and clap-style backbeat.
            if genre in ["Hip-hop", "R&B", "Gospel"]:
                if beat_number in [1, 3]:
                    add_sound(snare(), t)
            else:
                if beat_number in [1, 3]:
                    add_sound(snare(), t)

            # Bass notes.
            if beat_number in [0, 2]:
                bass_freq = chord_notes[0] / 2
                add_sound(bass(bass_freq), t)

        # Hi-hats and small percussion.
        for subdivision in range(8):
            t = bar_start + subdivision * beat / 2

            if genre == "Amapiano":
                if subdivision in [1, 3, 5, 7]:
                    add_sound(hat(), t)
            elif genre == "Hip-hop":
                if subdivision in [0, 2, 4, 6]:
                    add_sound(hat(), t)
            else:
                add_sound(
                    hat(open_hat=(subdivision == 7)),
                    t
                )

        # A simple melodic phrase.
        melody = [329.63, 392, 440, 392, 329.63, 293.66, 261.63, 293.66]

        for note_index, frequency in enumerate(melody):
            if note_index % 2 == bar % 2:
                t = bar_start + note_index * beat / 2
                add_sound(pluck(frequency), t)

    # Gentle fade-in and fade-out.
    fade_length = min(int(sr * 0.08), total // 2)
    if fade_length > 0:
        mix[:fade_length] *= np.linspace(0, 1, fade_length)
        mix[-fade_length:] *= np.linspace(1, 0, fade_length)

    peak = np.max(np.abs(mix))
    if peak > 0:
        mix = mix / peak * 0.85

    output = io.BytesIO()
    sf.write(output, mix.astype(np.float32), sr, format="WAV")
    output.seek(0)

    return StreamingResponse(
        output,
        media_type="audio/wav",
        headers={
            "Content-Disposition":
            'attachment; filename="dammy-vibes-instrumental.wav"'
        }
    )

@app.post("/mix-song")
async def mix_song(
    vocal: UploadFile = File(...),
    instrumental: UploadFile = File(...),
    vocal_volume: float = Form(1.0),
    beat_volume: float = Form(0.65)
):
    vocal_data = await vocal.read()
    beat_data = await instrumental.read()

    if not vocal_data or not beat_data:
        raise HTTPException(400, "Both audio files are required.")

    if len(vocal_data) > 25 * 1024 * 1024 or len(beat_data) > 25 * 1024 * 1024:
        raise HTTPException(413, "Each audio file must be under 25 MB.")

    if not 0 <= vocal_volume <= 2 or not 0 <= beat_volume <= 2:
        raise HTTPException(400, "Volume must be between 0 and 2.")

    try:
        ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()

        def decode_audio(raw):
            result = subprocess.run(
                [
                    ffmpeg, "-i", "pipe:0",
                    "-f", "wav",
                    "-ac", "2",
                    "-ar", "44100",
                    "pipe:1"
                ],
                input=raw,
                capture_output=True,
                check=True,
                timeout=90
            )

            audio, _ = sf.read(
                io.BytesIO(result.stdout),
                dtype="float32",
                always_2d=True
            )
            return audio

        voice = decode_audio(vocal_data)
        beat = decode_audio(beat_data)

        total_length = max(len(voice), len(beat))

        voice_mix = np.zeros((total_length, 2), dtype=np.float32)
        beat_mix = np.zeros((total_length, 2), dtype=np.float32)

        voice_mix[:len(voice)] = voice
        beat_mix[:len(beat)] = beat

        mixed = (
            voice_mix * vocal_volume +
            beat_mix * beat_volume
        )

        peak = np.max(np.abs(mixed))

        if peak > 0.95:
            mixed *= 0.95 / peak

        output = io.BytesIO()
        sf.write(output, mixed, 44100, format="WAV", subtype="PCM_16")
        output.seek(0)

        return StreamingResponse(
            output,
            media_type="audio/wav",
            headers={
                "Content-Disposition":
                'attachment; filename="dammy-vibes-mixed-song.wav"'
            }
        )

    except Exception as error:
        logger.exception("Song mixing failed")
        raise HTTPException(
            400,
            "Could not mix these audio files. Please try again."
        ) from error

def enhance_audio(audio, sample_rate):
    audio = audio.astype(np.float64)

    # 1. Remove low-frequency rumble.
    if sample_rate > 200 and len(audio) > 30:
        cutoff = min(80, sample_rate * 0.1)
        sos = butter(
            2, cutoff,
            btype="highpass",
            fs=sample_rate,
            output="sos"
        )
        audio = sosfiltfilt(sos, audio, axis=0)

    # 2. Reduce muddy low-mid frequencies.
    if sample_rate > 1000 and len(audio) > 100:
        sos = butter(
            2, [200, 400],
            btype="bandpass",
            fs=sample_rate,
            output="sos"
        )
        muddy = sosfiltfilt(sos, audio, axis=0)
        audio -= 0.18 * muddy

    # 3. Add vocal body and warmth.
    if sample_rate > 1000 and len(audio) > 100:
        sos = butter(
            2, [400, 1000],
            btype="bandpass",
            fs=sample_rate,
            output="sos"
        )
        warmth = sosfiltfilt(sos, audio, axis=0)
        audio += 0.06 * warmth

    # 4. Improve vocal presence and clarity.
    if sample_rate > 10000 and len(audio) > 100:
        sos = butter(
            2, [2500, min(5000, sample_rate * 0.4)],
            btype="bandpass",
            fs=sample_rate,
            output="sos"
        )
        clarity = sosfiltfilt(sos, audio, axis=0)
        audio += 0.15 * clarity

   
    # 5. Vocal de-essing: gently control harsh S and SH frequencies.
    if sample_rate > 10000 and len(audio) > 100:
        sos = butter(
            2, [5500, min(8500, sample_rate * 0.45)],
            btype="bandpass",
            fs=sample_rate,
            output="sos"
        )

        sibilance = sosfiltfilt(sos, audio, axis=0)
        audio -= 0.18 * sibilance

    # 6. Smooth vocal compression.
    window = max(1, int(sample_rate * 0.04))

    for channel in range(audio.shape[1]):
        signal = audio[:, channel]

        padded = np.pad(
            signal ** 2,
            (window, window),
            mode="edge"
        )

        envelope = np.convolve(
            padded,
            np.ones(window) / window,
            mode="same"
        )[window:-window]

        envelope = np.sqrt(np.maximum(envelope, 1e-12))

        threshold = 10 ** (-22 / 20)
        ratio = 3.0

        gain = np.ones_like(envelope)
        above = envelope > threshold

        compressed = (
            threshold *
            (envelope[above] / threshold) ** (1 / ratio)
        )

        gain[above] = compressed / envelope[above]
        audio[:, channel] = signal * gain

    # 7. Controlled loudness adjustment.
    rms = np.sqrt(np.mean(audio ** 2))

    if rms > 1e-4:
        target_rms = 10 ** (-22 / 20)
        audio *= min(1.5, target_rms / rms)

    # 8. Final peak protection.
    peak = np.max(np.abs(audio))

    if peak > 0:
        ceiling = 10 ** (-1.5 / 20)
        audio *= min(1.0, ceiling / peak)

    
    # 9. Subtle studio reverb.
    wet = np.zeros_like(audio)

    for delay_ms, decay in [(35, 0.16), (55, 0.10), (80, 0.06)]:
        delay_samples = int(sample_rate * delay_ms / 1000)

        if delay_samples < len(audio):
            wet[delay_samples:] += (
                audio[:-delay_samples] * decay
            )

    # 10. Gentle stereo-safe delay.
    echo_samples = int(sample_rate * 0.18)

    if echo_samples < len(audio):
        wet[echo_samples:] += (
            audio[:-echo_samples] * 0.10
        )

    # Keep effects subtle and preserve the dry vocal.
    audio = (audio * 0.88) + (wet * 0.45)

    # 11. Final peak protection.
    peak = np.max(np.abs(audio))

    if peak > 0:
        ceiling = 10 ** (-1.5 / 20)
        audio *= min(1.0, ceiling / peak)

    return np.clip(audio, -1.0, 1.0)



@app.post("/enhance")
async def enhance_vocal(file: UploadFile = File(...)):
    if not file.filename:
        raise HTTPException(400, "Please select an audio file.")

    if file.content_type and not file.content_type.startswith("audio/"):
        raise HTTPException(400, "Please upload an audio file.")

    raw = await file.read()

    if len(raw) > 25 * 1024 * 1024:
        raise HTTPException(413, "Maximum upload size is 25 MB.")

    if not raw:
        raise HTTPException(400, "The uploaded file is empty.")

    try:
        ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
        conversion = subprocess.run(
            [
                ffmpeg,
                   "-i", "pipe:0",
                   "-af", "afftdn=nf=-25:tn=1",
                   "-f", "wav",
                   "-acodec", "pcm_s16le",
                   "pipe:1"
            ],
            input=raw,
            capture_output=True,
            check=True,
            timeout=90
        )

        audio, sample_rate = sf.read(
            io.BytesIO(conversion.stdout),
            dtype="float32",
            always_2d=True
        )

        if len(audio) < 100:
            raise ValueError("Audio is too short.")

        processed = enhance_audio(audio, sample_rate)

        output = io.BytesIO()

        sf.write(
            output,
            processed,
            sample_rate,
            format="WAV",
            subtype="PCM_16"
        )

        output.seek(0)

        return StreamingResponse(
            output,
            media_type="audio/wav",
            headers={
                "Content-Disposition":
                'attachment; filename="dammy-vibes-enhanced.wav"'
            }
        )

    except Exception as error:
        logger.exception("Audio enhancement failed")

        raise HTTPException(
            400,
            "Audio processing failed. Try a WAV or supported audio file."
        ) from error

import zipfile



@app.post("/produce-song")
async def produce_song(vocal: UploadFile = File(...)):
    """
    Afrobeats production prototype.
    Preserves the artist's voice and creates a richer backing.
    """
    if not vocal.filename:
        raise HTTPException(400, "Please select your vocal recording.")

    raw = await vocal.read()

    if not raw:
        raise HTTPException(400, "The vocal recording is empty.")

    if len(raw) > 25 * 1024 * 1024:
        raise HTTPException(413, "Maximum upload size is 25 MB.")

    try:
        ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()

        decoded = subprocess.run(
            [
                ffmpeg, "-i", "pipe:0",
                "-f", "wav", "-ac", "2",
                "-ar", "22050", "pipe:1"
            ],
            input=raw,
            capture_output=True,
            check=True,
            timeout=90
        )

        voice, sr = sf.read(
            io.BytesIO(decoded.stdout),
            dtype="float32",
            always_2d=True
        )

        duration = len(voice) / sr

        if duration < 3:
            raise HTTPException(400, "Please provide at least 3 seconds of vocals.")

        if duration > 240:
            raise HTTPException(400, "Please keep this recording under 4 minutes.")

        enhanced_voice = enhance_audio(voice, sr).astype(np.float32)

        # Afrobeats musical foundation
        bpm = 100
        quarter = 60.0 / bpm
        eighth = quarter / 2
        bar_seconds = quarter * 4
        total = len(voice)
        bars = int(np.ceil(duration / bar_seconds))

        beat = np.zeros((total, 2), dtype=np.float32)
        rng = np.random.default_rng(2026)

        # A minor / F / C / G chord movement
        chords = [
            [220.00, 261.63, 329.63, 392.00],
            [174.61, 220.00, 261.63, 329.63],
            [130.81, 164.81, 196.00, 261.63],
            [196.00, 220.00, 293.66, 392.00]
        ]

        def add(sound, at, level=1.0):
            start = int(at * sr)

            if start < 0 or start >= total:
                return

            count = min(len(sound), total - start)

            if count:
                beat[start:start + count] += (
                    sound[:count, None] * level
                )

        def kick():
            n = int(sr * 0.32)
            t = np.arange(n) / sr
            freq = 105 * np.exp(-t * 13) + 43
            phase = 2 * np.pi * np.cumsum(freq) / sr

            return (
                np.sin(phase) * np.exp(-t * 12) * 0.9
            ).astype(np.float32)

        def clap():
            n = int(sr * 0.19)
            t = np.arange(n) / sr
            noise = rng.normal(0, 1, n)
            tone = np.sin(2 * np.pi * 185 * t)

            return (
                noise * np.exp(-t * 35) * 0.22
                + tone * np.exp(-t * 24) * 0.12
            ).astype(np.float32)

        def hat(open_hat=False):
            n = int(sr * (0.16 if open_hat else 0.045))
            t = np.arange(n) / sr
            noise = rng.normal(0, 1, n)
            decay = 24 if open_hat else 100

            return (
                noise * np.exp(-t * decay) * 0.075
            ).astype(np.float32)

        def conga(high=False):
            n = int(sr * 0.16)
            t = np.arange(n) / sr
            freq = 220 if high else 145

            tone = (
                np.sin(2 * np.pi * freq * t)
                + 0.25 * np.sin(2 * np.pi * freq * 2.3 * t)
            )

            return (
                tone * np.exp(-t * 22) * 0.20
            ).astype(np.float32)

        def bass(freq):
            n = int(sr * 0.38)
            t = np.arange(n) / sr
            phase = 2 * np.pi * (freq * t - 5 * t * t)

            tone = (
                np.sin(phase) + 0.18 * np.sin(2 * phase)
            )

            envelope = np.minimum(t / 0.018, 1) * np.exp(-t * 4.5)

            return (
                tone * envelope * 0.42
            ).astype(np.float32)

        def piano(notes, length=0.82, volume=1.0):
            n = int(sr * length)
            t = np.arange(n) / sr
            sound = np.zeros(n, dtype=np.float32)

            for freq in notes:
                tone = (
                    np.sin(2 * np.pi * freq * t)
                    + 0.38 * np.sin(2 * np.pi * freq * 2.01 * t)
                    + 0.13 * np.sin(2 * np.pi * freq * 3.98 * t)
                )

                sound += tone.astype(np.float32) / len(notes)

            envelope = np.exp(-t * 3.4)
            transient = 1 + 0.22 * np.exp(-t * 65)

            return (
                sound * envelope * transient * 0.19 * volume
            ).astype(np.float32)

        def pad(notes, length=1.8):
            n = int(sr * length)
            t = np.arange(n) / sr
            sound = np.zeros(n, dtype=np.float32)

            for freq in notes:
                tone = (
                    np.sin(2 * np.pi * freq * t)
                    + 0.32 * np.sin(2 * np.pi * freq * 1.003 * t)
                    + 0.12 * np.sin(2 * np.pi * freq * 2 * t)
                )

                sound += tone.astype(np.float32) / len(notes)

            fade = np.minimum(t / 0.16, 1)
            fade *= np.minimum((length - t) / 0.3, 1)

            return (
                sound * np.maximum(fade, 0) * 0.075
            ).astype(np.float32)

        def guitar(freq):
            n = int(sr * 0.42)
            t = np.arange(n) / sr

            tone = (
                np.sin(2 * np.pi * freq * t)
                + 0.45 * np.sin(2 * np.pi * freq * 2.01 * t)
                + 0.18 * np.sin(2 * np.pi * freq * 3.9 * t)
            )

            return (
                tone * np.exp(-t * 8.5) * 0.105
            ).astype(np.float32)

        # Build changing musical sections
        for bar_no in range(bars):
            start = bar_no * bar_seconds
            section = bar_no % 32

            intro = section < 4
            verse = 4 <= section < 12 or 20 <= section < 28
            chorus = 12 <= section < 20 or section >= 28

            chord = chords[(bar_no // 2) % len(chords)]

            # Piano chords and warm keyboard layers
            if bar_no % 2 == 0:
                add(
                    piano(chord, volume=0.75 if verse else 1.0),
                    start + quarter * 0.5
                )

                if chorus:
                    add(
                        piano(chord, 0.62, 0.48),
                        start + quarter * 2.5
                    )

            if not intro and (chorus or bar_no % 2 == 0):
                add(pad(chord), start)

            for beat_no in range(4):
                moment = start + beat_no * quarter

                if not intro:
                    if beat_no in (0, 2) or (
                        chorus and beat_no == 3
                    ):
                        add(kick(), moment, 0.85)

                    if beat_no in (1, 3):
                        add(clap(), moment, 0.85)

                    if beat_no == 2 and chorus:
                        add(
                            conga(True),
                            moment + eighth * 0.5,
                            0.65
                        )

                # Shaker rhythm
                for sub in range(2):
                    if not intro or bar_no % 2 == 1:
                        add(
                            hat(),
                            moment + sub * eighth,
                            0.55 + 0.12 * (
                                (bar_no + beat_no + sub) % 3
                            )
                        )

            if not intro:
                root = chord[0] / 2
                fifth = root * 1.5

                add(bass(root), start, 0.85)
                add(bass(fifth), start + quarter * 2, 0.8)

                # African percussion responses
                if bar_no % 2 == 1:
                    add(conga(False), start + quarter * 1.5, 0.8)
                    add(conga(True), start + quarter * 3.5, 0.65)

                # Melodic guitar-style hook
                if chorus or (verse and bar_no % 4 == 1):
                    melody = [
                        chord[1] * 2,
                        chord[2] * 2,
                        chord[3] * 2,
                        chord[2] * 2
                    ]

                    for j, note in enumerate(melody):
                        add(
                            guitar(note),
                            start + quarter * (j + 0.5),
                            0.75
                        )

            # Phrase-ending percussion fills
            if not intro and bar_no % 4 == 3:
                for j in range(4):
                    add(
                        conga(j % 2 == 0),
                        start + bar_seconds - 0.42 + j * 0.085,
                        0.55 + j * 0.08
                    )

        # Smooth instrumental fade
        fade = min(int(sr * 1.2), total // 2)

        if fade:
            ramp = np.linspace(0, 1, fade, dtype=np.float32)
            beat[:fade] *= ramp[:, None]
            beat[-fade:] *= ramp[::-1, None]

        # Gentle stereo width
        mono = beat[:, 0].copy()
        delay = int(sr * 0.012)

        if delay < total:
            beat[delay:, 1] = (
                beat[delay:, 1] * 0.72
                + mono[:-delay] * 0.28
            )

        peak = float(np.max(np.abs(beat)))

        if peak > 0:
            beat *= min(1.0, 0.72 / peak)

        # Let the vocal stay in front
        vocal_level = np.mean(np.abs(enhanced_voice), axis=1)
        window = max(1, int(sr * 0.045))
        padded = np.pad(vocal_level, (window, window), mode="edge")

        envelope = np.convolve(
            padded,
            np.ones(window) / window,
            mode="same"
        )[window:-window]

        duck = 1.0 - 0.22 * np.clip(envelope / 0.22, 0, 1)
        beat *= duck[:, None]

        master = enhanced_voice * 0.94 + beat * 0.78

        peak = float(np.max(np.abs(master)))

        if peak > 0.96:
            master *= 0.96 / peak

        master = np.clip(master, -1, 1)

        output = io.BytesIO()

        sf.write(
            output,
            master,
            sr,
            format="WAV",
            subtype="PCM_16"
        )

        output.seek(0)

        return StreamingResponse(
            output,
            media_type="audio/wav",
            headers={
                "Content-Disposition":
                'inline; filename="Dammy_Vibes_Final_Mix.wav"'
            }
        )

    except HTTPException:
        raise

    except Exception as error:
        logger.exception("Automatic song production failed")

        raise HTTPException(
            400,
            "Song production failed. Please try another recording."
        ) from error


        # Enhance the original voice without replacing the singer.
        enhanced_voice = enhance_audio(voice, sr).astype(np.float32)

        # First Afrobeats prototype: drum-led, with restrained layers.
        bpm = 104
        beat_seconds = 60.0 / bpm
        bar_seconds = beat_seconds * 4
        total = len(voice)

        beat = np.zeros((total, 2), dtype=np.float32)
        rng = np.random.default_rng(24)

        def add_sound(sound, start_seconds, level=1.0):
            start = int(start_seconds * sr)
            if start >= total or start < 0:
                return

            count = min(len(sound), total - start)
            if count > 0:
                beat[start:start + count] += (
                    sound[:count, None] * level
                )

        def kick():
            n = int(sr * 0.24)
            t = np.arange(n) / sr
            freq = 95 * np.exp(-t * 16) + 38
            phase = 2 * np.pi * np.cumsum(freq) / sr
            return np.sin(phase) * np.exp(-t * 17) * 0.8

        def percussion(length=0.09, volume=0.16):
            n = int(sr * length)
            t = np.arange(n) / sr
            noise = rng.normal(0, 1, n)
            return noise * np.exp(-t * 45) * volume

        def bass(freq):
            n = int(sr * 0.28)
            t = np.arange(n) / sr
            envelope = np.exp(-t * 7)
            return (
                np.sin(2 * np.pi * freq * t)
                * envelope * 0.16
            )

        # Arrangement changes across sections.
        bars = int(np.ceil(duration / bar_seconds))

        for bar in range(bars):
            start = bar * bar_seconds
            section = bar % 32

            # Intro: percussion builds before the full groove.
            intro = section < 4
            verse = 4 <= section < 12 or 20 <= section < 28
            chorus = 12 <= section < 20 or section >= 28

            for beat_no in range(4):
                moment = start + beat_no * beat_seconds

                if not intro:
                    if beat_no in (0, 2):
                        add_sound(kick(), moment, 0.85)

                    if beat_no == 3 and chorus:
                        add_sound(
                            kick(), moment + beat_seconds * 0.5, 0.55
                        )

                    if beat_no in (1, 3):
                        add_sound(percussion(0.15, 0.22), moment)

                # Shakers keep the groove moving without overcrowding.
                for half in range(2):
                    shaker_time = moment + half * beat_seconds * 0.5
                    if not intro or bar % 2 == 1:
                        add_sound(
                            percussion(0.045, 0.055),
                            shaker_time
                        )

            # A simple bass foundation enters after the intro.
            if not intro:
                bass_level = 0.75 if verse else 1.0
                for beat_no in (0, 2):
                    add_sound(
                        bass(55.0),
                        start + beat_no * beat_seconds,
                        bass_level
                    )

            # Small fills at section boundaries.
            if bar % 4 == 3:
                fill_time = start + bar_seconds - 0.18
                add_sound(percussion(0.16, 0.20), fill_time)

        # Gentle fades and safe backing level.
        fade = min(int(sr * 0.5), total // 2)
        if fade > 0:
            ramp = np.linspace(0, 1, fade, dtype=np.float32)
            beat[:fade] *= ramp[:, None]
            beat[-fade:] *= ramp[::-1, None]

        peak = float(np.max(np.abs(beat)))
        if peak > 0:
            beat *= min(1.0, 0.65 / peak)

        # Combine the preserved vocal and generated backing.
        master = enhanced_voice * 0.90 + beat

        peak = float(np.max(np.abs(master)))
        if peak > 0.95:
            master *= 0.95 / peak

        master = np.clip(master, -1.0, 1.0)

                # Return the finished song as a playable WAV preview.
        output = io.BytesIO()

        sf.write(
            output,
            master,
            sr,
            format="WAV",
            subtype="PCM_16"
        )

        output.seek(0)

        return StreamingResponse(
            output,
            media_type="audio/wav",
            headers={
                "Content-Disposition":
                'inline; filename="Dammy_Vibes_Final_Mix.wav"'
            }
        )

    except HTTPException:
        raise
    except Exception as error:
        logger.exception("Automatic song production failed")
        raise HTTPException(
            400,
            "Song production failed. Please try another recording."
        ) from error

