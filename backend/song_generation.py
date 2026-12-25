
"""Song-generation preparation and validation for DAMMY VIBES."""

from pathlib import Path

from provider_adapter import (
    SongGenerationRequest,
    ProviderNotConfiguredError,
    get_singing_provider,
)

SUPPORTED_GENRES = {
    "Afrobeats",
    "Afropop",
    "Amapiano",
    "Gospel",
    "Hip-hop",
    "R&B",
    "Dancehall",
    "Afro-fusion",
}

SUPPORTED_AUDIO_FORMATS = {
    ".wav",
    ".mp3",
    ".m4a",
    ".flac",
    ".ogg",
}

MAX_LYRICS_LENGTH = 20000


def prepare_song_request(
    lyrics: str,
    genre: str,
    voice_sample_path: str,
    voice_consent: bool,
) -> SongGenerationRequest:
    """Validate the artist's submission before sending it to an AI engine."""

    if not lyrics or not lyrics.strip():
        raise ValueError("Please provide your song lyrics.")

    lyrics = lyrics.strip()

    if len(lyrics) > MAX_LYRICS_LENGTH:
        raise ValueError("Lyrics are too long. Please shorten them.")

    if genre not in SUPPORTED_GENRES:
        raise ValueError("Please select a supported music genre.")

    if not voice_consent:
        raise ValueError(
            "You must confirm that you own or have permission to use this voice."
        )

    if not voice_sample_path:
        raise ValueError("Please provide an authorized voice sample.")

    sample_path = Path(voice_sample_path)

    if sample_path.suffix.lower() not in SUPPORTED_AUDIO_FORMATS:
        raise ValueError("Unsupported voice sample format.")

    if not sample_path.is_file():
        raise ValueError("The uploaded voice sample could not be found.")

    return SongGenerationRequest(
        lyrics=lyrics,
        genre=genre,
        voice_sample_path=str(sample_path),
        voice_consent=True,
    )


def get_generation_status() -> dict:
    """Report whether a real AI singing engine is connected."""

    status = get_singing_provider().status()

    return {
        "configured": status.configured,
        "provider": status.provider,
        "message": status.message,
    }


async def submit_song_generation(
    request: SongGenerationRequest,
) -> str:
    """Submit a validated request to the configured singing engine."""

    provider = get_singing_provider()

    if not provider.status().configured:
        raise ProviderNotConfiguredError(
            "No AI singing engine is connected yet."
        )

    return await provider.generate(request)
