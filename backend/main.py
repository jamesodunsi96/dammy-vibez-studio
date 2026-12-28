import io
import logging
import subprocess

import imageio_ffmpeg
import numpy as np
import soundfile as sf

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from scipy.signal import butter, sosfiltfilt

logger = logging.getLogger(__name__)
app = FastAPI(title="DAMMY VIBES Audio Engine")
class LyricsLinesRequest(BaseModel):
    lyrics_lines: list[str]
    genre: str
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

        if duration < 8:
            raise HTTPException(400, "Please provide at least 8 seconds of vocals.")

        if duration > 240:
            raise HTTPException(400, "Please keep this recording under 4 minutes.")
             # Automatically analyze the uploaded vocal.
        from vocal_analysis import analyze_vocal

        vocal_report = analyze_vocal(voice, sr)

        logger.info("Automatic vocal analysis: %s", vocal_report)
        enhanced_voice = enhance_audio(voice, sr).astype(np.float32)

        # DAMMY VIBES approved V3 Afrobeats production engine.
        from professional_afrobeats_engine_v3 import (
            render_professional_afrobeats_v3
        )
        from arrangement_engine import render_arrangement
        from scipy.signal import resample_poly

        # Convert the enhanced original vocal to 44.1 kHz.
        enhanced_voice = resample_poly(
            enhanced_voice,
            2,
            1,
            axis=0
        ).astype(np.float32)

        sr = 44100

        # Use the singer's estimated tempo when it is within range.
        estimated_bpm = vocal_report.get("estimated_bpm", 100)

        if not isinstance(estimated_bpm, (int, float)) or not 75 <= estimated_bpm <= 125:
            estimated_bpm = 100

        # Use approved V3 for recordings up to 180 seconds.
        if duration <= 180:
            beat = render_professional_afrobeats_v3(
                bpm=int(round(estimated_bpm)),
                duration=duration,
                key="A",
                energy="medium",
                seed=31
            )

            beat = resample_poly(
                beat,
                2,
                1,
                axis=0
            ).astype(np.float32)

        # Preserve existing support for longer recordings.
        else:
            beat = render_arrangement(
                duration=duration,
                bpm=int(round(estimated_bpm))
            ).astype(np.float32)
        # Keep instrumental and vocal exactly the same length.
        if len(beat) < len(enhanced_voice):
            padding = len(enhanced_voice) - len(beat)
            beat = np.pad(
                beat,
                ((0, padding), (0, 0))
            )

        else:
            beat = beat[:len(enhanced_voice)]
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

@app.get("/test-afrobeats-samples")
def test_afrobeats_samples(bpm: int = 100, duration: int = 16):
    from sample_engine import render_afrobeats_percussion

    if bpm < 75 or bpm > 125:
        raise HTTPException(400, "BPM must be between 75 and 125.")

    if duration < 8 or duration > 60:
        raise HTTPException(400, "Duration must be between 8 and 60 seconds.")

    try:
        audio = render_afrobeats_percussion(
            duration=duration,
            bpm=bpm,
            sample_rate=44100
        )

        output = io.BytesIO()

        sf.write(
            output,
            audio,
            44100,
            format="WAV",
            subtype="PCM_16"
        )

        output.seek(0)

        return StreamingResponse(
            output,
            media_type="audio/wav",
            headers={
                "Content-Disposition":
                'attachment; filename="dammy-afrobeats-test.wav"'
            }
        )

    except Exception as error:
        logger.exception("Sample engine test failed")
        raise HTTPException(
            500,
            "Sample engine test failed."
        ) from error

@app.get("/test-melodic-samples")
def test_melodic_samples(
    bpm: int = 100,
    duration: int = 16,
    layer: str = "guitar"
):
    from melodic_engine import render_melodic_test

    try:
        audio = render_melodic_test(
            duration=duration,
            bpm=bpm,
            layer=layer
        )

        output = io.BytesIO()

        sf.write(
            output,
            audio,
            44100,
            format="WAV",
            subtype="PCM_16"
        )

        output.seek(0)

        return StreamingResponse(
            output,
            media_type="audio/wav",
            headers={
                "Content-Disposition":
                'attachment; filename="dammy-melodic-test.wav"'
            }
        )

    except (ValueError, FileNotFoundError) as error:
        raise HTTPException(400, str(error))

    except Exception as error:
        logger.exception("Melodic sample test failed")
        raise HTTPException(
            500,
            "Melodic sample test failed."
        ) from error

@app.get("/test-arrangement")
def test_arrangement(bpm: int = 100, duration: int = 60):
    from arrangement_engine import render_arrangement

    try:
        audio = render_arrangement(
            duration=duration,
            bpm=bpm
        )

        output = io.BytesIO()

        sf.write(
            output,
            audio,
            44100,
            format="WAV",
            subtype="PCM_16"
        )

        output.seek(0)

        return StreamingResponse(
            output,
            media_type="audio/wav",
            headers={
                "Content-Disposition":
                'attachment; filename="dammy-vibes-arrangement-test.wav"'
            }
        )

    except ValueError as error:
        raise HTTPException(400, str(error))

    except Exception as error:
        logger.exception("Arrangement test failed")
        raise HTTPException(
            500,
            "Arrangement test failed."
        ) from error

@app.post("/test-vocal-analysis")
async def test_vocal_analysis(vocal: UploadFile = File(...)):
    from vocal_analysis import analyze_vocal

    raw = await vocal.read()

    if not raw:
        raise HTTPException(400, "Please upload a vocal recording.")

    if len(raw) > 25 * 1024 * 1024:
        raise HTTPException(413, "Audio must be under 25 MB.")

    try:
        ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()

        result = subprocess.run(
            [
                ffmpeg, "-i", "pipe:0",
                "-f", "wav", "-ac", "1",
                "-ar", "44100", "pipe:1"
            ],
            input=raw,
            capture_output=True,
            check=True,
            timeout=90
        )

        audio, sample_rate = sf.read(
            io.BytesIO(result.stdout),
            dtype="float32"
        )

        analysis = analyze_vocal(audio, sample_rate)

        return {
            "ok": True,
            "analysis": analysis
        }

    except ValueError as error:
        raise HTTPException(400, str(error))

    except Exception as error:
        logger.exception("Vocal analysis failed")
        raise HTTPException(400, "Could not analyze this recording.") from error

@app.get("/song-generation/status")
def song_generation_status():
    """Report whether a real lyrics-to-singing engine is connected."""
    from song_generation import get_generation_status

    return {
        "ok": True,
        "song_generation": get_generation_status(),
    }
@app.post("/analyse-lyrics")
async def analyse_song_lyrics(
    lyrics: str = Form(...),
    genre: str = Form(...)
):
    """Analyse submitted lyrics and return a song blueprint."""

    from lyrics_intelligence import analyse_lyrics

    try:
        report = analyse_lyrics(
            lyrics=lyrics,
            genre=genre
        )

        return {
            "ok": True,
            "analysis": report
        }

    except ValueError as error:
        raise HTTPException(400, str(error))

    except Exception as error:
        logger.exception("Lyrics analysis failed")
        raise HTTPException(
            500,
            "Lyrics analysis failed. Please try again."
        ) from error
@app.post("/analyse-lyrics-json")
async def analyse_song_lyrics_json(request: LyricsLinesRequest):
    """
    Analyse lyrics supplied as individual lines.
    JSON input preserves line boundaries.
    """

    from lyrics_intelligence import analyse_lyrics

    try:
        if not request.lyrics_lines:
            raise ValueError("Please provide song lyrics.")

        if not any(line.strip() for line in request.lyrics_lines):
            raise ValueError("Please provide song lyrics.")

        if not all(isinstance(line, str) for line in request.lyrics_lines):
            raise ValueError("Every lyric line must be text.")

        lyrics = "\n".join(request.lyrics_lines)

        report = analyse_lyrics(
            lyrics=lyrics,
            genre=request.genre
        )

        return {
            "ok": True,
            "analysis": report
        }

    except ValueError as error:
        raise HTTPException(400, str(error))

    except Exception as error:
        logger.exception("JSON lyrics analysis failed")
        raise HTTPException(
            500,
            "Lyrics analysis failed. Please try again."
        ) from error
@app.post("/create-composition-blueprint")
async def create_song_composition(
    lyrics: str = Form(...),
    genre: str = Form(...)
):
    """Analyse lyrics and create a production arrangement blueprint."""

    from lyrics_intelligence import analyse_lyrics
    from composition_engine import create_composition_blueprint

    try:
        analysis = analyse_lyrics(
            lyrics=lyrics,
            genre=genre
        )

        composition = create_composition_blueprint(analysis)

        return {
            "ok": True,
            "analysis": analysis,
            "composition": composition
        }

    except ValueError as error:
        raise HTTPException(400, str(error))

    except Exception as error:
        logger.exception("Composition blueprint failed")
        raise HTTPException(
            500,
            "Could not create the composition blueprint."
        ) from error
@app.get("/test-professional-afrobeats")
def test_professional_afrobeats(
    bpm: int = 104,
    duration: int = 30,
    key: str = "A",
    energy: str = "medium",
    seed: int = 7
):
    from professional_afrobeats_engine import render_professional_afrobeats

    try:
        if not 8 <= duration <= 180:
            raise HTTPException(400, "Duration must be 8–180 seconds.")

        audio = render_professional_afrobeats(
            duration=duration,
            bpm=bpm,
            key=key,
            energy=energy,
            seed=seed
        )

        output = io.BytesIO()

        sf.write(
            output,
            audio,
            22050,
            format="WAV",
            subtype="PCM_16"
        )

        output.seek(0)

        return StreamingResponse(
            output,
            media_type="audio/wav",
            headers={
                "Content-Disposition":
                'attachment; filename="dammy-vibes-professional-afrobeats-test.wav"'
            }
        )

    except ValueError as error:
        raise HTTPException(400, str(error))

    except Exception as error:
        logger.exception("Professional Afrobeats test failed")
        raise HTTPException(
            500,
            "Professional Afrobeats test failed."
        ) from error

@app.get("/test-professional-afrobeats-v2")
def test_professional_afrobeats_v2(
    bpm: int = 104,
    duration: int = 30,
    key: str = "A",
    energy: str = "medium",
    seed: int = 21
):
    """Generate an isolated V2 Afrobeats audition WAV."""
    from professional_afrobeats_engine_v2 import (
        render_professional_afrobeats_v2
    )

    try:
        audio = render_professional_afrobeats_v2(
            duration=duration,
            bpm=bpm,
            key=key,
            energy=energy,
            seed=seed
        )

        output = io.BytesIO()

        sf.write(
            output,
            audio,
            22050,
            format="WAV",
            subtype="PCM_16"
        )

        output.seek(0)

        return StreamingResponse(
            output,
            media_type="audio/wav",
            headers={
                "Content-Disposition":
                'attachment; filename="dammy-vibes-professional-afrobeats-v2.wav"'
            }
        )

    except ValueError as error:
        raise HTTPException(400, str(error))

    except Exception as error:
        logger.exception("Professional Afrobeats V2 test failed")
        raise HTTPException(
            500,
            "Professional Afrobeats V2 test failed."
        ) from error
@app.get("/test-professional-afrobeats-v3")
def test_professional_afrobeats_v3(
    bpm: int = 104,
    duration: int = 30,
    key: str = "A",
    energy: str = "medium",
    seed: int = 31
):
    """Generate an isolated V3 Afrobeats audition WAV."""
    from professional_afrobeats_engine_v3 import (
        render_professional_afrobeats_v3
    )

    try:
        audio = render_professional_afrobeats_v3(
            bpm=bpm,
            duration=duration,
            key=key,
            energy=energy,
            seed=seed
        )

        output = io.BytesIO()

        sf.write(
            output,
            audio,
            22050,
            format="WAV",
            subtype="PCM_16"
        )

        output.seek(0)

        return StreamingResponse(
            output,
            media_type="audio/wav",
            headers={
                "Content-Disposition":
                'attachment; filename="dammy-vibes-professional-afrobeats-v3.wav"'
            }
        )

    except ValueError as error:
        raise HTTPException(400, str(error))

    except Exception as error:
        logger.exception("Professional Afrobeats V3 test failed")
        raise HTTPException(
            500,
            "Professional Afrobeats V3 test failed."
        ) from error
        
