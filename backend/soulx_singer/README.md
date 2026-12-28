DAMMY VIBES — SoulX-Singer Integration

Purpose

This folder is reserved for integrating the open-source SoulX-Singer singing synthesis engine into DAMMY VIBES MUSIC PRODUCTION STUDIO.

Main Goal

Allow users to provide their own lyrics and an approved voice sample, then generate singing using their recognizable voice identity.

The artist provides the identity. DAMMY VIBES creates the performance and produces the song.

Planned Features

- User voice sample upload with explicit consent.
- Lyrics-based singing generation.
- Musical melody and vocal performance generation.
- Support for different music genres.
- Vocal and instrumental synchronization.
- Professional mixing and mastering.
- Downloadable finished songs.

Important Rules

1. Keep the existing DAMMY VIBES production engine working.
2. Do not modify the existing production endpoints during initial integration.
3. Keep SoulX-Singer in this separate folder.
4. Never commit pretrained model weights or private voice recordings.
5. Do not expose API keys or private credentials.
6. Test all new features separately before production use.
7. Do not assume GPU hosting is free or available.
8. Respect the model's license and voice-consent requirements.

Current Status

Integration preparation only.

The SoulX-Singer source code is maintained separately in the user's fork:

https://github.com/jamesodunsi96/SoulX-Singer

Model weights must be downloaded separately from the official model repository.

No production integration has been activated yet.
