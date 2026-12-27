
"""DAMMY VIBES MUSIC PRODUCTION STUDIO
Lyrics Intelligence Engine.

Version 0.3.0
Deterministic lyric analysis foundation.
"""

import re
import unicodedata
from collections import Counter

ENGINE_NAME = "DAMMY_VIBES_LYRICS_INTELLIGENCE"
ENGINE_VERSION = "0.3.0"
MAX_LYRICS_LENGTH = 20000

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

YORUBA_STRONG_MARKERS = {
    "olorun", "oluwa", "gbadura", "gbogbo", "dupe",
    "ese", "ase", "emi", "iwo", "awa", "awon",
    "okan", "ise", "ife", "ayo", "bawo", "kilode",
    "ejo", "obinrin", "okunrin", "ore", "oremi",
    "alagbara", "mo", "omo", "pupo",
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

YORUBA_PHRASES = {
    "mo dupe", "mo gbadura", "olorun mi", "oluwa mi",
    "omo mi", "ife mi", "ase pupo", "ko si",
    "emi ni", "mo ti sise", "mo ti gbadura",
    "mo sise", "e se", "e jo", "ki lo de",
    "bawo ni", "omo olorun", "olorun oba",
    "oluwa oba", "mo nifẹ", "mo ni ife",
}

EMOTION_LEXICON = {
    "joy": {
        "joy", "happy", "happiness", "smile", "smiling",
        "dance", "dancing", "celebrate", "celebration",
        "party", "laugh", "laughter", "enjoy",
        "ayo", "dun", "idunnu",
    },
    "love": {
        "love", "loved", "loving", "baby", "darling",
        "affection", "romance", "kiss", "beloved",
        "ife", "olufe", "oremi",
    },
    "hope": {
        "hope", "hopeful", "tomorrow", "believe",
        "believing", "dream", "dreams", "victory",
        "shine", "shining", "rise", "rising",
        "breakthrough", "future", "coming", "ayo",
    },
    "pain": {
        "pain", "painful", "hurt", "hurting", "cry",
        "crying", "tears", "lonely", "loneliness",
        "broken", "struggle", "struggling", "suffer",
        "suffering", "sad", "sadness", "grief",
        "ibanuje", "ekun", "egbe",
    },
    "faith": {
        "god", "lord", "jesus", "faith", "grace",
        "pray", "prayed", "prayer", "prayers",
        "bless", "blessed", "blessing", "blessings",
        "grateful", "hallelujah", "olorun", "oluwa",
        "gbadura", "ase", "amin",
    },
    "confidence": {
        "king", "queen", "strong", "strength", "power",
        "powerful", "winner", "winning", "champion",
        "ready", "fearless", "determined", "success",
        "greatness", "confident", "alagbara",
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
    "my", "our", "their", "they", "them", "me",
    "i", "a", "an", "is", "it", "on", "in",
    "of", "to", "be", "will", "we", "he", "she",
    "do", "does", "did", "so", "as", "at",
}

YORUBA_HOOK_STOP_WORDS = {
    "mo", "ti", "ni", "ko", "se", "wa", "fun",
}

HOOK_MIN_CONTENT_WORDS = 2


def strip_accents(text):
    """Remove accent marks for comparison only."""
    normalized = unicodedata.normalize("NFD", text)
    return "".join(
        char for char in normalized
        if unicodedata.category(char) != "Mn"
    )


def normalise_words(text):
    """Return normalized word tokens."""
    text = strip_accents(text.lower())
    return re.findall(r"[a-z]+", text)


def clean_lyric_input(lyrics):
    """Normalize pasted text and line breaks."""
    if not isinstance(lyrics, str):
        raise ValueError("Lyrics must be provided as text.")

    lyrics = lyrics.replace("\\r\\n", "\n")
    lyrics = lyrics.replace("\\n", "\n")
    lyrics = lyrics.replace("\\r", "\n")
    lyrics = lyrics.replace("\r\n", "\n")
    lyrics = lyrics.replace("\r", "\n")
    lyrics = lyrics.replace("\u2028", "\n")
    lyrics = lyrics.replace("\u2029", "\n")

    lyrics = re.sub(
        r"<br\s*/?>", "\n", lyrics, flags=re.IGNORECASE
    )

    return lyrics.replace("|", "\n")


def split_sections(lyrics):
    """Identify labelled song sections."""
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
        verse_match = re.fullmatch(r"verse\s+\d+", label)

        if label in SECTION_LABELS or verse_match:
            save_section()

            current_name = (
                "verse" if verse_match
                else SECTION_LABELS[label]
            )
            current_lines.clear()
        else:
            current_lines.append(line)

    save_section()
    return sections


def estimate_language(words):
    """Estimate possible English and Yoruba indicators."""
    word_set = set(words)
    normalized_text = " ".join(words)

    strong_hits = len(word_set & YORUBA_STRONG_MARKERS)
    support_hits = len(word_set & YORUBA_SUPPORT_MARKERS)
    english_hits = len(word_set & ENGLISH_MARKERS)

    detected_phrases = sorted(
        phrase for phrase in YORUBA_PHRASES
        if phrase in normalized_text
    )

    # Do not count a standalone phrase again if its word
    # is already included in the strong-marker count.
    standalone_duplicates = {"olorun", "oluwa", "mo", "ayo"}

    phrase_evidence = sum(
        1 for phrase in detected_phrases
        if phrase not in standalone_duplicates
    )

    yoruba_evidence = (
        strong_hits
        + phrase_evidence
        + min(support_hits, 2)
    )

    possible_mix = yoruba_evidence > 0 and english_hits > 0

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
        "strong_yoruba_marker_hits": strong_hits,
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
    """Estimate emotional themes from English and selected Yoruba terms."""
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
        name for name, count in ranked if count > 0
    ][:3]

    return selected or ["not enough evidence; ask artist"]


def analyse_emotion_details(words):
    """Return transparent emotion counts as well as the main themes."""
    counts = {
        emotion: sum(1 for word in words if word in terms)
        for emotion, terms in EMOTION_LEXICON.items()
    }

    return {
        "primary_emotions": estimate_emotions(words),
        "keyword_counts": counts,
        "method": "Keyword indicators; context and artist review required.",
    }


def estimate_syllables(line):
    """Rough English-style syllable estimate, not Yoruba prosody."""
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
    """Find meaningful repeated hooks without noisy fragments."""
    exact_lines = Counter()
    phrase_line_counts = {}

    for line_number, line in enumerate(lines):
        words = normalise_words(line)

        if not words:
            continue

        normalized_line = " ".join(words)
        exact_lines[normalized_line] += 1

        for size in range(3, min(6, len(words)) + 1):
            for index in range(len(words) - size + 1):
                phrase_words = words[index:index + size]

                content_words = [
                    word for word in phrase_words
                    if word not in STOP_WORDS
                    and word not in YORUBA_HOOK_STOP_WORDS
                ]

                if len(content_words) < 2:
                    continue

                phrase = " ".join(phrase_words)

                if phrase not in phrase_line_counts:
                    phrase_line_counts[phrase] = set()

                phrase_line_counts[phrase].add(line_number)

    candidates = {}

    # Complete repeated lyric lines receive priority.
    for phrase, count in exact_lines.items():
        if count >= 2:
            candidates[phrase] = count

    # Find meaningful phrases repeated across different lines.
    for phrase, source_lines in phrase_line_counts.items():
        if len(source_lines) >= 2:
            candidates[phrase] = max(
                candidates.get(phrase, 0),
                len(source_lines)
            )

    # Prefer longer phrases and remove overlapping fragments.
    ordered = sorted(
        candidates.items(),
        key=lambda item: (
            -len(item[0].split()),
            -item[1]
        )
    )

    selected = []

    for phrase, count in ordered:
        phrase_words = phrase.split()
        is_fragment = False

        for longer_phrase, longer_count in selected:
            longer_words = longer_phrase.split()

            if len(longer_words) <= len(phrase_words):
                continue

            for index in range(
                len(longer_words) - len(phrase_words) + 1
            ):
                if (
                    longer_words[index:index + len(phrase_words)]
                    == phrase_words
                    and longer_count >= count
                ):
                    is_fragment = True
                    break

            if is_fragment:
                break

        if not is_fragment:
            selected.append((phrase, count))

        if len(selected) >= 10:
            break

    return [
        {
            "phrase": phrase,
            "count": count,
            "type": "possible_repeated_hook"
        }
        for phrase, count in selected
    ]

def analyse_repeated_words(words):
    """Find frequently repeated meaningful words."""
    counts = Counter(words)

    return [
        {"word": word, "count": count}
        for word, count in counts.most_common(10)
        if count >= 3
        and len(word) > 2
        and word not in STOP_WORDS
    ]


def analyse_section_balance(sections):
    """Summarize the song's labelled structure."""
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
    """Create a structured first-pass analysis of supplied lyrics."""
    if not isinstance(lyrics, str) or not lyrics.strip():
        raise ValueError("Please provide song lyrics.")

    if len(lyrics) > MAX_LYRICS_LENGTH:
        raise ValueError(
            "Lyrics are too long. Maximum is 20,000 characters."
        )

    if genre not in SUPPORTED_GENRES:
        raise ValueError("Please select a supported genre.")

    cleaned_lyrics = clean_lyric_input(lyrics.strip())
    sections = split_sections(cleaned_lyrics)
    words = normalise_words(cleaned_lyrics)

    if not sections:
        raise ValueError(
            "No lyric lines were found. Please check your lyrics."
        )

    defaults = GENRE_DEFAULTS[genre]

    all_lines = [
        line
        for section in sections
        for line in section["lines"]
    ]

    repeated_words = analyse_repeated_words(words)
    repeated_phrases = find_repeated_phrases(all_lines)

    section_names = [section["name"] for section in sections]
    has_chorus = "chorus" in section_names
    has_verse = "verse" in section_names

    syllables = [
        estimate_syllables(line) for line in all_lines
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
        "engine": ENGINE_NAME,
        "version": ENGINE_VERSION,
        "analysis_type": "deterministic_foundation",
        "genre": genre,
        "language_assessment": estimate_language(words),
        "emotional_indicators": estimate_emotions(words),
        "emotion_analysis": analyse_emotion_details(words),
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
                "Approximate English-style estimates only. "
                "Not reliable for Yoruba or other tonal-language "
                "pronunciation and prosody."
            ),
        },
        "repeated_words": repeated_words,
        "repeated_phrases": repeated_phrases,
        "limitations": [
            "This version uses deterministic rules, not a trained generative AI model.",
            "Language detection is indicative and requires artist review.",
            "Emotion keywords cannot fully understand lyrical context or sarcasm.",
            "Yoruba syllable and pronunciation analysis is approximate.",
            "Repeated phrases are suggestions, not confirmed musical hooks.",
            "BPM and mood are genre-based suggestions, not audio measurements.",
            "It does not generate melodies, singing or audio.",
        ],
    }
