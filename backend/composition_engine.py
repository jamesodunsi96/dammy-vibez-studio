
"""DAMMY VIBES Composition Engine.
Version 0.1.0 — deterministic composition blueprint.
Creates arrangement guidance from analysed lyrics.
Does not claim to generate melodies or finished audio.
"""

GENRE_INSTRUMENTS = {
    "Afrobeats": [
        "Afrobeats percussion",
        "warm bass",
        "rhythmic guitar",
        "piano",
        "soft melodic synth",
    ],
    "Afropop": [
        "Afropop percussion",
        "warm bass",
        "bright guitar",
        "piano",
        "melodic synth",
    ],
    "Amapiano": [
        "log drum",
        "deep bass",
        "shaker",
        "soft piano",
        "atmospheric synth",
    ],
    "Gospel": [
        "live-style drums",
        "piano",
        "organ",
        "warm bass",
        "gospel backing arrangement",
    ],
    "Hip-hop": [
        "hip-hop drums",
        "deep 808 bass",
        "piano",
        "atmospheric samples",
    ],
    "R&B": [
        "soft drums",
        "warm bass",
        "electric piano",
        "ambient synth",
        "subtle guitar",
    ],
    "Dancehall": [
        "dancehall drums",
        "deep bass",
        "syncopated percussion",
        "synth accents",
    ],
    "Afro-fusion": [
        "Afro percussion",
        "organic bass",
        "guitar",
        "piano",
        "ambient textures",
    ],
}

SECTION_DIRECTIONS = {
    "intro": {
        "energy": "low",
        "arrangement": "Introduce the musical identity gradually.",
    },
    "verse": {
        "energy": "medium",
        "arrangement": "Keep the instrumental controlled so the lead vocal is clear.",
    },
    "pre_chorus": {
        "energy": "building",
        "arrangement": "Gradually increase tension and musical movement.",
    },
    "chorus": {
        "energy": "high",
        "arrangement": "Use fuller instrumentation and a memorable rhythmic hook.",
    },
    "bridge": {
        "energy": "changing",
        "arrangement": "Create contrast with a different texture or reduced instrumentation.",
    },
    "outro": {
        "energy": "low",
        "arrangement": "Reduce the arrangement and create a clean ending.",
    },
}


def create_composition_blueprint(analysis):
    """Convert lyrics analysis into an arrangement blueprint."""

    if not isinstance(analysis, dict):
        raise ValueError("A valid lyrics analysis is required.")

    genre = analysis.get("genre")
    if genre not in GENRE_INSTRUMENTS:
        raise ValueError("Unsupported genre in lyrics analysis.")

    sections = analysis.get("song_structure", [])
    if not isinstance(sections, list) or not sections:
        raise ValueError("No song sections were found.")

    bpm = analysis.get("musical_direction", {}).get(
        "suggested_bpm"
    )

    if not isinstance(bpm, (int, float)) or not 40 <= bpm <= 200:
        raise ValueError("A valid suggested BPM is required.")

    composition = []

    for index, section in enumerate(sections):
        if not isinstance(section, dict):
            continue

        name = section.get("name", "unlabelled")
        direction = SECTION_DIRECTIONS.get(
            name,
            {
                "energy": "medium",
                "arrangement": "Maintain a balanced instrumental.",
            },
        )

        composition.append({
            "order": index + 1,
            "section": name,
            "energy": direction["energy"],
            "arrangement": direction["arrangement"],
            "instrumentation": GENRE_INSTRUMENTS[genre],
            "vocal_focus": (
                "Keep space for the lead vocal."
                if name in ("verse", "bridge")
                else "Support the main vocal hook."
            ),
        })

    return {
        "engine": "DAMMY_VIBES_COMPOSITION_ENGINE",
        "version": "0.1.0",
        "composition_type": "deterministic_blueprint",
        "genre": genre,
        "suggested_bpm": bpm,
        "instrument_palette": GENRE_INSTRUMENTS[genre],
        "sections": composition,
        "production_notes": [
            "Preserve the artist's intended vocal identity.",
            "Keep the lead vocal clear in the mix.",
            "Build energy towards the chorus.",
            "Use transitions that connect song sections naturally.",
            "Treat all musical suggestions as editable by the producer.",
        ],
        "limitations": [
            "This engine creates arrangement guidance, not actual melodies.",
            "It does not generate singing or instrumental audio.",
            "The artist or producer should approve the composition.",
        ],
    }
