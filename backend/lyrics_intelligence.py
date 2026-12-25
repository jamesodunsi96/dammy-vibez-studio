
"""DAMMY VIBES Lyrics Intelligence Engine.
Version 0.1.0 — transparent, rule-based foundation.
This module analyses lyrics; it does not generate singing or audio.
"""

import re
from collections import Counter

SUPPORTED_GENRES = {
    "Afrobeats", "Afropop", "Amapiano", "Gospel",
    "Hip-hop", "R&B", "Dancehall", "Afro-fusion",
}

GENRE_DEFAULTS = {
    "Afrobeats": {"bpm": 104, "mood": "uplifting, rhythmic"},
    "Afropop": {"bpm": 108, "mood": "bright, melodic"},
    "Amapiano": {"bpm": 112, "mood": "warm, spacious, danceable"},
    "Gospel": {"bpm": 92, "mood": "hopeful, expressive"},
    "Hip-hop": {"bpm": 90, "mood": "confident, rhythmic"},
    "R&B": {"bpm": 78, "mood": "intimate, soulful"},
    "Dancehall": {"bpm": 100, "mood": "energetic, playful"},
    "Afro-fusion": {"bpm": 102, "mood": "organic, expressive"},
}

YORUBA_MARKERS = {
    "mo", "emi", "iwo", "awa", "ẹ", "ọ", "ṣ",
    "olorun", "oluwa", "ife", "ayo", "ore", "ese",
    "dupe", "gbogbo", "okan",
}

ENGLISH_MARKERS = {
    "the", "and", "you", "your", "love", "life",
    "heart", "tonight", "never", "always", "because",
    "with", "will", "my",
}

EMOTION_LEXICON = {
    "joy": {
        "joy", "happy", "happiness", "smile", "smiling",
        "dance", "dancing", "celebrate", "celebration", "ayo",
    },
    "love": {
        "love", "loved", "loving", "heart", "baby",
        "darling", "affection", "ife",
    },
    "hope": {
        "hope", "hopeful", "tomorrow", "believe",
        "believing", "dream", "dreams", "victory",
        "shine", "shining", "rise", "rising", "change", "new",
    },
    "pain": {
        "pain", "painful", "hurt", "hurting", "cry",
        "crying", "tears", "lonely", "loneliness",
        "broken", "struggle", "struggling", "suffer",
        "suffering", "nobody",
    },
    "faith": {
        "god", "lord", "jesus", "faith", "grace",
        "oluwa", "olorun", "pray", "prayed", "prayer",
        "prayers", "bless", "blessed", "blessing",
        "blessings", "grateful",
    },
    "confidence": {
        "king", "queen", "strong", "strength", "power",
        "powerful", "winner", "winning", "champion",
        "ready", "fearless", "determined", "success",
    },
}

SECTION_LABELS = {
    "intro": "intro",
    "verse": "verse",
    "verse 1": "verse",
    "verse 2": "verse",
    "pre-chorus": "pre_chorus",
    "pre chorus": "pre_chorus",
    "chorus": "chorus",
    "hook": "chorus",
    "refrain": "chorus",
    "bridge": "bridge",
    "outro": "outro",
}


def normalise_words(text):
    return re.findall(
        r"[A-Za-zÀ-ÖØ-öø-ÿẸẹỌọṢṣ]+",
        text.lower()
    )




def split_sections(lyrics):
    """Split lyrics by section labels and preserve individual lyric lines."""

    # Convert literal newline markers into real line breaks.
        lyrics = (
        lyrics
        .replace("\\r\\n", "\n")
        .replace("\\n", "\n")
        .replace("\r\n", "\n")
        .replace("\r", "\n")
        .replace("|", "\n")
    )

    labels_pattern = (
        r"\[(?:intro|verse(?:\s+\d+)?|pre[- ]chorus|"
        r"chorus|hook|refrain|bridge|outro)\]"
    )

    normalized = re.sub(
        labels_pattern,
        lambda match: "\n" + match.group(0) + "\n",
        lyrics,
        flags=re.IGNORECASE,
    )

    sections = []
    current_name = "unlabelled"
    current_lines = []

    def save_section():
        if current_lines:
            sections.append({
                "name": current_name,
                "lines": current_lines.copy(),
                "line_count": len(current_lines),
            })

    for raw_line in normalized.splitlines():
        line = raw_line.strip()

        if not line:
            continue

        label = line.strip("[] ").lower()

        if label in SECTION_LABELS or (
            label.startswith("verse ")
            and label[6:].isdigit()
        ):
            save_section()

            if label.startswith("verse ") and label[6:].isdigit():
                current_name = "verse"
            else:
                current_name = SECTION_LABELS[label]

            current_lines.clear()
        else:
            current_lines.append(line)

    save_section()

    return sections




def estimate_language(words):
    word_set = set(words)
    yoruba_hits = len(word_set & YORUBA_MARKERS)
    english_hits = len(word_set & ENGLISH_MARKERS)

    if yoruba_hits and english_hits:
        label = "possible Yoruba-English mix"
    elif yoruba_hits:
        label = "possible Yoruba presence"
    elif english_hits:
        label = "English indicators"
    else:
        label = "undetermined"

    return {
        "label": label,
        "yoruba_marker_hits": yoruba_hits,
        "english_marker_hits": english_hits,
        "confidence": "low; confirm with the artist",
    }


def estimate_emotions(words):
    """Estimate lyric themes from keyword evidence; artist review is essential."""
    word_list = list(words)
    word_set = set(word_list)

    # Count occurrences, not just unique words.
    counts = {
        emotion: sum(1 for word in word_list if word in terms)
        for emotion, terms in EMOTION_LEXICON.items()
    }

    ranked = sorted(
        counts.items(),
        key=lambda item: item[1],
        reverse=True
    )

    selected = [
        name for name, count in ranked if count > 0
    ][:3]

    return selected or ["not enough evidence; ask artist"]

def estimate_syllables(line):
    """Rough estimate only; not reliable for Yoruba pronunciation."""
    words = normalise_words(line)
    total = 0

    for word in words:
        groups = re.findall(r"[aeiouy]+", word)
        count = max(1, len(groups))

        if word.endswith("e") and count > 1:
            count -= 1

        total += count

    return total


def analyse_lyrics(lyrics, genre):
    """Create a first-pass song blueprint from supplied lyrics."""

    if not isinstance(lyrics, str) or not lyrics.strip():
        raise ValueError("Please provide song lyrics.")

    if len(lyrics) > 20000:
        raise ValueError("Lyrics are too long. Maximum is 20,000 characters.")

    if genre not in SUPPORTED_GENRES:
        raise ValueError("Please select a supported genre.")

    sections = split_sections(lyrics.strip())
    words = normalise_words(lyrics)
    word_counts = Counter(words)
    defaults = GENRE_DEFAULTS[genre]

    repeated_words = [
        {"word": word, "count": count}
        for word, count in word_counts.most_common(8)
        if count > 2 and len(word) > 2
    ]

    has_chorus = any(
        section["name"] == "chorus" for section in sections
    )
    has_verse = any(
        section["name"] == "verse" for section in sections
    )

    syllables = [
        estimate_syllables(line)
        for section in sections
        for line in section["lines"]
    ]

    return {
        "engine": "DAMMY_VIBES_LYRICS_INTELLIGENCE",
        "version": "0.1.0",
        "analysis_type": "deterministic_foundation",
        "genre": genre,
        "language_assessment": estimate_language(words),
        "emotional_indicators": estimate_emotions(words),
        "song_structure": sections,
        "structure_checks": {
            "has_verse": has_verse,
            "has_chorus": has_chorus,
            "line_count": sum(
                section["line_count"] for section in sections
            ),
            "suggestion": (
                "A chorus or hook is identified."
                if has_chorus
                else "Consider adding a clearly marked chorus or hook."
            ),
        },
        "musical_direction": {
            "suggested_bpm": defaults["bpm"],
            "suggested_mood": defaults["mood"],
            "tempo_is_suggestion_only": True,
        },
        "lyric_rhythm": {
            "rough_syllable_estimates_per_line": syllables,
            "warning": (
                "Approximate estimates; not reliable for Yoruba "
                "or other tonal-language prosody."
            ),
        },
        "repeated_words": repeated_words,
        "limitations": [
            "This version uses rules, not a trained generative AI model.",
            "Language and emotion labels require artist review.",
            "It does not generate melodies, singing or audio.",
        ],
    }

