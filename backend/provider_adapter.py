
"""Provider-independent interface for future AI singing engines.

This file prepares DAMMY VIBES for a real lyrics-to-singing provider.
It does not pretend to generate songs before a provider is connected.
"""

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class SongGenerationRequest:
    lyrics: str
    genre: str
    voice_sample_path: str
    voice_consent: bool


@dataclass(frozen=True)
class ProviderStatus:
    configured: bool
    provider: str
    message: str


class SingingProvider(Protocol):

    def status(self) -> ProviderStatus:
        ...

    async def generate(self, request: SongGenerationRequest) -> str:
        """Submit a song and return its generation job ID."""
        ...


class ProviderNotConfiguredError(RuntimeError):
    pass


class UnconfiguredSingingProvider:

    def status(self) -> ProviderStatus:
        return ProviderStatus(
            configured=False,
            provider="none",
            message=(
                "No AI singing provider is connected yet. "
                "Existing recording and mixing features remain available."
            ),
        )

    async def generate(self, request: SongGenerationRequest) -> str:
        if not request.voice_consent:
            raise ValueError(
                "Permission to use the voice sample is required."
            )

        raise ProviderNotConfiguredError(
            "Song generation is unavailable because no singing provider "
            "has been configured."
        )


def get_singing_provider() -> SingingProvider:
    """Return the active singing provider adapter."""
    return UnconfiguredSingingProvider()
