
"""DAMMY VIBES Lyrics Intelligence Engine.
Version 0.1.0 — improved, transparent, rule-based foundation.
This module analyses lyrics; it does not generate singing or audio.
"""

import re
import unicodedata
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
    "mo", "emi", "iwo", "awa", "e", "o", "se",
    "olorun", "oluwa", "ife", "ayo", "ore", "ese",
    "dupe", "gbogbo", "okan", "gbadura", "ise",
    "wa", "ko", "ni", "ti", "fun", "awon",
}

ENGLISH_MARKERS = {
    "the", "and", "you", "your", "love", "life",
    "heart", "tonight", "never", "always", "because",
    "with", "will", "my", "have", "been", "through",
    "dream", "time", "they", "but", "one", "every",
}

EMOTION_LEXICON = {
    "joy": {
        "joy", "happy", "happiness", "smile", "smiling",
        "dance", "dancing", "celebrate", "celebration",
        "party", "laugh", "laughter",
    },
    "love": {
        "love", "loved", "loving", "baby", "darling",
        "affection", "romance", "kiss", "beloved",
    },
    "hope": {
        "hope", "hopeful", "tomorrow", "believe",
        "believing", "dream", "dreams", "victory",
        "shine", "shining", "rise", "rising",
        "breakthrough", "future", "new", "start",
    },
    "pain": {
        "pain", "painful", "hurt", "hurting", "cry",
        "crying", "tears", "lonely", "loneliness",
        "broken", "struggle", "struggling", "suffer",
        "suffering", "sad", "sadness", "grief",
    },
    "faith": {
        "god", "lord", "jesus", "faith", "grace",
        "pray", "prayed", "prayer", "prayers",
        "bless", "blessed", "blessing", "blessings",
        "grateful", "hallelujah",
    },
    "confidence": {
        "king", "queen", "strong", "strength", "power",
        "powerful", "winner", "winning", "champion",
        "ready", "fearless", "determined", "success",
        "greatness", "confident",
    },
}

SECTION_LABELS = {
    "intro": "intro",
    "verse": "verse",
    "pre-chorus": "pre_chorus",
    "pre chorus": "pre_chorus",
    "pre_chorus": "pre_chorus",
    "chorus": "chorus",
    "hook": "chorus",
    "refrain": "chorus",
    "bridge": "bridge",
    "outro": "outro",
}

STOP_WORDS = {
    "the", "and", "for", "but", "with", "that",
    "this", "you", "your", "are", "was", "were",
    "have", "has", "had", "from", "into", "its",
}


def strip_accents(text):
    """Create a comparison form without changing displayed lyrics."""
    normalized = unicodedata.normalize("NFD", text)
    return "".join(
        char for char in normalized
        if unicodedata.category(char) != "Mn"
    )


def normalise_words(text):
    """Tokenize English and Yoruba words for basic rule-based analysis."""
    comparison_text = strip_accents(text.lower())
    return re.findall(r"[a-z]+", comparison_text)


def split_sections(lyrics):
    """Split lyrics by section labels and preserve individual lyric lines."""

    lyrics = (
        lyrics
        .replace("\\r\\n", "\n")
        .replace("\\n", "\n")
        .replace("\r\n", "\n")
        .replace("\r", "\n")
        .replace("|", "\n")
    )

    labels_pattern = (
        r"\[(?:intro|verse(?:\s+\d+)?|pre[-_ ]chorus|"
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

        verse_match = re.fullmatch(r"verse\s+(\d+)", label)

        if label in SECTION_LABELS or verse_match:
            save_section()

            if verse_match:
                current_name = "verse"
            else:
                current_name = SECTION_LABELS[label]

            current_lines.clear()
        else:
            current_lines.append(line)

    save_section()
    return sections


def estimate_language(words):
    """Estimate language indicators; this is not full language detection."""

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
    """Estimate themes from keyword evidence, not full lyrical context."""

    counts = {
        emotion: sum(1 for word in words if word in terms)
        for emotion, terms in EMOTION_LEXICON.items()
    }

    ranked = sorted(
        counts.items(),
        key=lambda item: item[1],
        reverse=True,
    )

    selected = [
        name for name, count in ranked if count > 0
    ][:3]

    return selected or ["not enough evidence; ask artist"]


def estimate_syllables(line):
    """Rough English-style estimate; Yoruba pronunciation needs review."""

    words = normalise_words(line)
    total = 0

    for word in words:
        groups = re.findall(r"[aeiouy]+", word)
        count = max(1, len(groups))

        if word.endswith("e") and count > 1:
            count -= 1

        total += count

    return total


def find_repeated_phrases(lines):
    """Find repeated adjacent two- and three-word phrases."""

    phrase_counts = Counter()

    for line in lines:
        words = normalise_words(line)

        for size in (2, 3):
            for index in range(len(words) - size + 1):
                phrase = words[index:index + size]

                if all(word in STOP_WORDS for word in phrase):
                    continue

                phrase_counts[" ".join(phrase)] += 1

    return [
        {"phrase": phrase, "count": count}
        for phrase, count in phrase_counts.most_common(8)
        if count > 1
    ]


def analyse_lyrics(lyrics, genre):
    """Create a first-pass song analysis from supplied lyrics."""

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
        if count > 2 and len(word) > 2 and word not in STOP_WORDS
    ]

    all_lines = [
        line
        for section in sections
        for line in section["lines"]
    ]

    repeated_phrases = find_repeated_phrases(all_lines)

    has_chorus = any(
        section["name"] == "chorus" for section in sections
    )
    has_verse = any(
        section["name"] == "verse" for section in sections
    )

    syllables = [
        estimate_syllables(line)
        for line in all_lines
    ]

    section_names = [section["name"] for section in sections]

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
            "has_intro": "intro" in section_names,
            "has_pre_chorus": "pre_chorus" in section_names,
            "has_bridge": "bridge" in section_names,
            "has_outro": "outro" in section_names,
            "line_count": len(all_lines),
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
                "Approximate English-style estimates only; "
                "not reliable for Yoruba or other tonal-language prosody."
            ),
        },
        "repeated_words": repeated_words,
        "repeated_phrases": repeated_phrases,
        "limitations": [
            "This version uses rules, not a trained generative AI model.",
            "Language and emotion labels require artist review.",
            "Yoruba syllable and pronunciation analysis is approximate.",
            "It does not generate melodies, singing or audio.",
        ],
    }
