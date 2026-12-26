
"""DAMMY VIBES Lyrics Intelligence Engine.

Version 0.1.0 — improved deterministic analysis foundation.

This module analyses lyrics and creates structured musical guidance.
It does not claim to generate melodies, singing or finished audio.
"""

import re
import unicodedata
from collections import Counter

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

# Stronger Yoruba indicators. Short ambiguous words are deliberately
# excluded from the main confidence calculation.
YORUBA_STRONG_MARKERS = {
    "olorun", "oluwa", "gbadura", "gbogbo", "dupe",
    "ese", "ase", "emi", "iwo", "awa",
    "awon", "okan", "ise", "ife", "ayo",
    "bawo", "kilode", "ejo", "obinrin",
    "okunrin", "ore", "oremi", "alagbara",
}

YORUBA_SUPPORT_MARKERS = {
    "ni", "ti", "fun", "ko", "wa", "se",
}

ENGLISH_MARKERS = {
    "the", "and", "you", "your", "love", "life",
    "heart", "tonight", "never", "always", "because",
    "with", "will", "my", "have", "been", "through",
    "dream", "time", "they", "but", "one", "every",
    "day", "me", "we", "our", "give", "feel",
}

EMOTION_LEXICON = {
    "joy": {
        "joy", "happy", "happiness", "smile", "smiling",
        "dance", "dancing", "celebrate", "celebration",
        "party", "laugh", "laughter", "enjoy",
    },
    "love": {
        "love", "loved", "loving", "baby", "darling",
        "affection", "romance", "kiss", "beloved",
    },
    "hope": {
        "hope", "hopeful", "tomorrow", "believe",
        "believing", "dream", "dreams", "victory",
        "shine", "shining", "rise", "rising",
        "breakthrough", "future", "start", "coming",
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
        "grateful", "hallelujah", "olorun", "oluwa",
        "gbadura",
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

# Words that should not make an ordinary phrase look like a hook.
STOP_WORDS = {
    "the", "and", "for", "but", "with", "that",
    "this", "you", "your", "are", "was", "were",
    "have", "has", "had", "from", "into", "its",
    "my", "our", "their", "they", "them", "me",
    "i", "a", "an", "is", "it", "on", "in",
    "of", "to", "be", "will", "we", "he", "she",
    "do", "does", "did", "so", "as", "at",
}

HOOK_MIN_CONTENT_WORDS = 2
YORUBA_HOOK_STOP_WORDS = {
    "mo", "ti", "ni", "ko", "se", "wa", "fun",
}

def strip_accents(text):
    """Create a comparison form without changing displayed lyrics."""
    normalized = unicodedata.normalize("NFD", text)

    return "".join(
        char
        for char in normalized
        if unicodedata.category(char) != "Mn"
    )


def normalise_words(text):
    """Tokenize words for basic English and Yoruba marker analysis."""
    comparison_text = strip_accents(text.lower())
    return re.findall(r"[a-z]+", comparison_text)



def clean_lyric_input(lyrics):
    """Normalize pasted lyrics while preserving intentional line breaks."""

    if not isinstance(lyrics, str):
        raise ValueError("Lyrics must be provided as text.")

    # Normalize escaped line-break sequences.
    lyrics = lyrics.replace("\\r\\n", "\n")
    lyrics = lyrics.replace("\\n", "\n")
    lyrics = lyrics.replace("\\r", "\n")

    # Normalize actual Windows, Mac and Unicode line breaks.
    lyrics = lyrics.replace("\r\n", "\n")
    lyrics = lyrics.replace("\r", "\n")
    lyrics = lyrics.replace("\u2028", "\n")
    lyrics = lyrics.replace("\u2029", "\n")

    # Support pasted HTML line breaks.
    lyrics = re.sub(
        r"<br\s*/?>",
        "\n",
        lyrics,
        flags=re.IGNORECASE,
    )

    # Keep the existing pipe separator support.
    lyrics = lyrics.replace("|", "\n")

    return lyrics



def split_sections(lyrics):
    """Split lyrics by section labels and preserve individual lines."""

    lyrics = clean_lyric_input(lyrics)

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
    """Estimate English and Yoruba indicators using words and phrases."""

    word_set = set(words)
    normalized_text = " ".join(words)

    strong_yoruba_hits = len(
        word_set & YORUBA_STRONG_MARKERS
    )

    support_yoruba_hits = len(
        word_set & YORUBA_SUPPORT_MARKERS
    )

    english_hits = len(
        word_set & ENGLISH_MARKERS
    )

    # Common Yoruba expressions after accent normalization.
    yoruba_phrases = {
        "mo dupe",
        "mo gbadura",
        "olorun mi",
        "oluwa mi",
        "omo mi",
        "ife mi",
        "ase pupo",
        "ko si",
        "emi ni",
        "mo ti sise",
        "mo ti gbadura",
        "mo sise",
        "mo gbadura",
        "olorun",
        "oluwa",
        "e se",
        "e jo",
        "ki lo de",
        "bawo ni",
        "omo olorun",
    }

    detected_phrases = sorted(
        phrase
        for phrase in yoruba_phrases
        if phrase in normalized_text
    )

    yoruba_evidence = (
        strong_yoruba_hits
        + len(detected_phrases)
        + min(support_yoruba_hits, 2)
    )

    possible_mix = (
        yoruba_evidence > 0 and english_hits > 0
    )

    if possible_mix:
        label = "possible Yoruba-English mix"
    elif yoruba_evidence > 0:
        label = "possible Yoruba presence"
    elif english_hits > 0:
        label = "English indicators"
    else:
        label = "undetermined"

    return {
        "label": label,
        "yoruba_marker_hits": yoruba_evidence,
        "strong_yoruba_marker_hits": strong_yoruba_hits,
        "english_marker_hits": english_hits,
        "yoruba_phrases_detected": detected_phrases,
        "possible_code_switching": possible_mix,
        "confidence": "low; confirm with the artist",
        "method": (
            "Normalized keyword and phrase indicators; "
            "not full language detection."
        ),
    }



def estimate_emotions(words):
    """Estimate emotional themes using keyword evidence."""

    counts = {
        emotion: sum(
            1 for word in words if word in terms
        )
        for emotion, terms in EMOTION_LEXICON.items()
    }

    ranked = sorted(
        counts.items(),
        key=lambda item: (-item[1], item[0]),
    )

    selected = [
        name
        for name, count in ranked
        if count > 0
    ][:3]

    return selected or [
        "not enough evidence; ask artist"
    ]


def estimate_syllables(line):
    """Rough English-style estimate; Yoruba needs pronunciation review."""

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
    """Find meaningful repeated phrases and suppress nested duplicates."""

    phrase_counts = Counter()

    for line in lines:
        words = normalise_words(line)

        for size in (2, 3, 4):
            for index in range(len(words) - size + 1):
                phrase = words[index:index + size]

                content_words = [
    word for word in phrase
    if word not in STOP_WORDS
    and word not in YORUBA_HOOK_STOP_WORDS
]

                if len(content_words) < HOOK_MIN_CONTENT_WORDS:
                    continue

                phrase_counts[" ".join(phrase)] += 1

    repeated = [
        (phrase, count)
        for phrase, count in phrase_counts.items()
        if count >= 2
    ]

    repeated.sort(
        key=lambda item: (-len(item[0].split()), -item[1])
    )

    selected = []

    for phrase, count in repeated:
        words = phrase.split()
        nested = False

        for longer_phrase, longer_count in selected:
            longer_words = longer_phrase.split()

            if len(longer_words) <= len(words):
                continue

            for i in range(len(longer_words) - len(words) + 1):
                if longer_words[i:i + len(words)] == words:
                    if longer_count >= count:
                        nested = True
                    break

            if nested:
                break

        if not nested:
            selected.append((phrase, count))

    return [
        {
            "phrase": phrase,
            "count": count,
            "type": "possible_repeated_hook",
        }
        for phrase, count in selected[:10]
    ]


def analyse_repeated_words(words):
    """Identify repeated meaningful words, excluding common filler."""
    counts = Counter(words)

    return [
        {
            "word": word,
            "count": count,
        }
        for word, count in counts.most_common(10)
        if count >= 3
        and len(word) > 2
        and word not in STOP_WORDS
    ]


def analyse_section_balance(sections):
    """Describe the basic structure without inventing missing sections."""

    names = [section["name"] for section in sections]

    counts = Counter(names)

    return {
        "section_order": names,
        "verse_count": counts.get("verse", 0),
        "chorus_count": counts.get("chorus", 0),
        "intro_count": counts.get("intro", 0),
        "pre_chorus_count": counts.get("pre_chorus", 0),
        "bridge_count": counts.get("bridge", 0),
        "outro_count": counts.get("outro", 0),
        "has_repeated_chorus_section": counts.get("chorus", 0) > 1,
    }


def analyse_lyrics(lyrics, genre):
    """Create a first-pass song analysis from supplied lyrics."""

    if not isinstance(lyrics, str) or not lyrics.strip():
        raise ValueError("Please provide song lyrics.")

    if len(lyrics) > 20000:
        raise ValueError(
            "Lyrics are too long. Maximum is 20,000 characters."
        )

    if genre not in SUPPORTED_GENRES:
        raise ValueError("Please select a supported genre.")

    cleaned_lyrics = clean_lyric_input(lyrics.strip())

    sections = split_sections(cleaned_lyrics)
    words = normalise_words(cleaned_lyrics)
    defaults = GENRE_DEFAULTS[genre]

    if not sections:
        raise ValueError(
            "No lyric lines were found. Please check your lyrics."
        )

    all_lines = [
        line
        for section in sections
        for line in section["lines"]
    ]

    repeated_words = analyse_repeated_words(words)
    repeated_phrases = find_repeated_phrases(all_lines)

    section_names = [
        section["name"]
        for section in sections
    ]

    has_chorus = "chorus" in section_names
    has_verse = "verse" in section_names

    syllables = [
        estimate_syllables(line)
        for line in all_lines
    ]

    section_balance = analyse_section_balance(sections)

    if not has_chorus:
        structure_suggestion = (
            "Consider adding a clearly marked chorus or hook."
        )
    elif not has_verse:
        structure_suggestion = (
            "A chorus is identified. Consider adding a verse."
        )
    else:
        structure_suggestion = (
            "A verse and chorus are identified."
        )

    if repeated_phrases:
        hook_suggestion = (
            "Repeated meaningful phrases were found. "
            "Review them as possible hooks."
        )
    else:
        hook_suggestion = (
            "No strong repeated hook was identified. "
            "The artist may choose to repeat a memorable line."
        )

    return {
        "engine": "DAMMY_VIBES_LYRICS_INTELLIGENCE",
        "version": "0.2.0",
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
            "section_balance": section_balance,
            "suggestion": structure_suggestion,
        },

        "hook_analysis": {
            "repeated_phrases": repeated_phrases,
            "suggestion": hook_suggestion,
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

        # Retain this top-level field for compatibility with earlier output.
        "repeated_phrases": repeated_phrases,

        "limitations": [
            "This version uses rules, not a trained generative AI model.",
            "Language and emotion labels require artist review.",
            "Yoruba syllable and pronunciation analysis is approximate.",
            "Repeated phrases are suggestions, not confirmed musical hooks.",
            "It does not generate melodies, singing or audio.",
        ],
    }
