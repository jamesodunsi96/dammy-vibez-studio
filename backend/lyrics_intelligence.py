
"""DAMMY VIBES MUSIC PRODUCTION STUDIO
Lyrics Intelligence Engine V3.0.0

Deterministic bilingual lyric analysis.
No paid APIs or external AI services.
"""

import re
import unicodedata
from collections import Counter

ENGINE_NAME = "DAMMY_VIBES_LYRICS_INTELLIGENCE"
ENGINE_VERSION = "3.0.0"
MAX_LYRICS_LENGTH = 20000

SUPPORTED_GENRES = {
    "Afrobeats", "Afropop", "Amapiano", "Gospel",
    "Hip-hop", "R&B", "Dancehall", "Afro-fusion",
}

GENRE_DEFAULTS = {
    "Afrobeats": {
        "bpm": 104, "bpm_range": [95, 115],
        "mood": "uplifting, rhythmic",
        "arrangement": "Percussion-led groove, warm bass, melodic guitar and a memorable chorus.",
        "delivery": "Confident, rhythmic lead vocal with expressive melodic phrases.",
    },
    "Afropop": {
        "bpm": 108, "bpm_range": [98, 120],
        "mood": "bright, melodic",
        "arrangement": "Bright chords, melodic guitar, clean percussion and catchy vocal layers.",
        "delivery": "Melodic, expressive and accessible.",
    },
    "Amapiano": {
        "bpm": 112, "bpm_range": [105, 115],
        "mood": "warm, spacious, danceable",
        "arrangement": "Spacious keys, log-drum-inspired bass movement and layered percussion.",
        "delivery": "Relaxed, rhythmic phrases with space for the instrumental.",
    },
    "Gospel": {
        "bpm": 92, "bpm_range": [75, 110],
        "mood": "hopeful, expressive",
        "arrangement": "Piano or keys, warm bass, supportive drums and optional backing vocals.",
        "delivery": "Clear, sincere and emotionally expressive.",
    },
    "Hip-hop": {
        "bpm": 90, "bpm_range": [70, 105],
        "mood": "confident, rhythmic",
        "arrangement": "Strong drums, defined bass, focused melodic elements and vocal space.",
        "delivery": "Clear rhythmic phrasing with deliberate emphasis.",
    },
    "R&B": {
        "bpm": 78, "bpm_range": [65, 95],
        "mood": "intimate, soulful",
        "arrangement": "Warm chords, smooth bass, restrained drums and atmospheric textures.",
        "delivery": "Expressive melodic phrasing with room for vocal dynamics.",
    },
    "Dancehall": {
        "bpm": 100, "bpm_range": [90, 110],
        "mood": "energetic, playful",
        "arrangement": "Syncopated rhythm, punchy bass and energetic percussion.",
        "delivery": "Playful rhythmic phrasing and confident hooks.",
    },
    "Afro-fusion": {
        "bpm": 102, "bpm_range": [85, 115],
        "mood": "organic, expressive",
        "arrangement": "Blend organic percussion, melodic instruments and contemporary bass.",
        "delivery": "Flexible melodic and rhythmic expression.",
    },
}

YORUBA_MARKERS = {
    "olorun", "oluwa", "gbadura", "gbogbo", "dupe",
    "ese", "ase", "emi", "iwo", "awa", "awon",
    "okan", "ise", "ife", "ayo", "bawo", "kilode",
    "ejo", "obinrin", "okunrin", "ore", "oremi",
    "alagbara", "omo", "pupo", "mo", "ninu",
    "wa", "won", "mi", "re", "yin", "ko",
}

YORUBA_PHRASES = {
    "mo dupe", "mo gbadura", "olorun mi", "oluwa mi",
    "omo mi", "ife mi", "ase pupo", "ko si",
    "emi ni", "mo ti sise", "mo ti gbadura",
    "mo sise", "e se", "e jo", "ki lo de",
    "bawo ni", "omo olorun", "olorun oba",
    "oluwa oba", "mo ni ife", "mo nifẹ",
    "mo nifẹ rẹ", "mo fe", "mo fe e",
    "ese olorun", "olodumare", "oba awon oba",
}

ENGLISH_MARKERS = {
    "the", "and", "you", "your", "love", "life",
    "heart", "tonight", "never", "always", "because",
    "with", "will", "my", "have", "been", "through",
    "dream", "time", "they", "but", "one", "every",
    "day", "me", "we", "our", "give", "feel",
    "is", "are", "was", "were", "this", "that",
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
    "gratitude": {
        "thank", "thanks", "thankful", "grateful",
        "gratitude", "appreciate", "appreciation", "dupe",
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

SECTION_ADVICE = {
    "intro": "Use a short opening that establishes the song's mood and identity.",
    "verse": "Develop the story with fresh details instead of repeating the chorus message.",
    "pre_chorus": "Build anticipation and guide the listener naturally into the chorus.",
    "chorus": "Prioritize a memorable central message and a line listeners can easily sing back.",
    "bridge": "Introduce a fresh emotional angle, perspective or lyrical development.",
    "outro": "Give the song a satisfying ending by resolving or reinforcing its main message.",
    "unlabelled": "Consider adding section labels to make the song structure easier to review.",
}


def strip_accents(text):
    normalized = unicodedata.normalize("NFD", text)
    return "".join(
        char for char in normalized
        if unicodedata.category(char) != "Mn"
    )


def normalise_words(text):
    text = strip_accents(text.lower())
    return re.findall(r"[a-z]+", text)


def clean_lyric_input(lyrics):
    if not isinstance(lyrics, str):
        raise ValueError("Lyrics must be provided as text.")

    lyrics = lyrics.replace("\\r\\n", "\n")
    lyrics = lyrics.replace("\\n", "\n")
    lyrics = lyrics.replace("\\r", "\n")
    lyrics = lyrics.replace("\r\n", "\n")
    lyrics = lyrics.replace("\r", "\n")
    lyrics = lyrics.replace("\u2028", "\n")
    lyrics = lyrics.replace("\u2029", "\n")
    lyrics = re.sub(r"<br\s*/?>", "\n", lyrics, flags=re.I)

    return lyrics.replace("|", "\n")


def split_sections(lyrics):
    lyrics = clean_lyric_input(lyrics)

    labels_pattern = (
        r"\[(?:intro|verse(?:\s+\d+)?|pre[-_ ]chorus|"
        r"chorus|hook|refrain|bridge|outro)\]"
    )

    normalized = re.sub(
        labels_pattern,
        lambda match: "\n" + match.group(0) + "\n",
        lyrics,
        flags=re.I,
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
                "verse" if verse_match else SECTION_LABELS[label]
            )
            current_lines.clear()
        else:
            current_lines.append(line)

    save_section()
    return sections


def estimate_language(words):
    word_set = set(words)
    normalized_text = " ".join(words)

    strong_hits = len(word_set & YORUBA_MARKERS)
    english_hits = len(word_set & ENGLISH_MARKERS)

    detected_phrases = sorted(
        phrase for phrase in YORUBA_PHRASES
        if " ".join(normalise_words(phrase)) in normalized_text
    )

    yoruba_evidence = strong_hits + len(detected_phrases)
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
        "method": "Normalized keyword and phrase indicators; not full language detection.",
    }


def analyse_emotion_details(words, lines=None):
    counts = {
        emotion: sum(1 for word in words if word in terms)
        for emotion, terms in EMOTION_LEXICON.items()
    }

    ranked = sorted(
        counts.items(),
        key=lambda item: (-item[1], item[0]),
    )

    selected = [
        name for name, count in ranked if count > 0
    ][:3]

    if not selected:
        selected = ["not enough evidence; ask artist"]

    return {
        "primary_emotions": selected,
        "keyword_counts": counts,
        "context_observations": analyse_emotion_context(lines or []),
        "method": "Keyword and phrase indicators; context and artist review required.",
    }


def analyse_emotion_context(lines):
    observations = []
    text = " ".join(lines).lower()
    normalized = " ".join(normalise_words(text))

    patterns = [
        (("never give up", "keep believing", "keep moving"),
         "Perseverance and determination"),
        (("thank you lord", "thank you god", "mo dupe"),
         "Gratitude and appreciation"),
        (("i miss you", "come back", "without you"),
         "Longing or separation"),
        (("my time is now", "my breakthrough", "i will rise"),
         "Personal growth and confidence"),
        (("tears in my eyes", "broken heart", "deep in pain"),
         "Emotional pain or heartbreak"),
    ]

    for phrases, observation in patterns:
        if any(" ".join(normalise_words(p)) in normalized for p in phrases):
            observations.append(observation)

    return observations or [
        "No strong multi-word emotional pattern identified."
    ]


def estimate_syllables(line):
    """Rough English-style estimate; not reliable Yoruba prosody."""
    words = normalise_words(line)
    total = 0

    for word in words:
        groups = re.findall(r"[aeiouy]+", word)
        count = max(1, len(groups))

        if word.endswith("e") and count > 1:
            count -= 1

        total += count

    return total


def analyse_rhythm(lines):
    estimates = [estimate_syllables(line) for line in lines]
    nonempty = [value for value in estimates if value > 0]

    if not nonempty:
        average = 0
        spread = 0
    else:
        average = round(sum(nonempty) / len(nonempty), 1)
        spread = max(nonempty) - min(nonempty)

    if spread <= 3:
        consistency = "relatively consistent estimated line lengths"
    elif spread <= 6:
        consistency = "moderately varied estimated line lengths"
    else:
        consistency = "widely varied estimated line lengths"

    return {
        "rough_syllable_estimates_per_line": estimates,
        "average_estimated_syllables_per_line": average,
        "syllable_range": spread,
        "rhythm_observation": consistency,
        "suggestion": (
            "Try singing each line over the same beat to check breath, "
            "stress and natural phrasing."
        ),
        "warning": (
            "English-style estimates only. Yoruba pronunciation, tones, "
            "elisions and sung syllables require human listening."
        ),
    }


def find_repeated_phrases(lines):
    """Find complete repeated lines and meaningful repeated phrases."""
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
                phrase_line_counts.setdefault(phrase, set()).add(line_number)

    candidates = {
        phrase: count
        for phrase, count in exact_lines.items()
        if count >= 2
    }

    for phrase, source_lines in phrase_line_counts.items():
        if len(source_lines) >= 2:
            candidates[phrase] = max(
                candidates.get(phrase, 0), len(source_lines)
            )

    ordered = sorted(
        candidates.items(),
        key=lambda item: (-len(item[0].split()), -item[1]),
    )

    selected = []

    for phrase, count in ordered:
        phrase_words = phrase.split()
        is_fragment = False

        for longer_phrase, longer_count in selected:
            longer_words = longer_phrase.split()

            if len(longer_words) <= len(phrase_words):
                continue

            for index in range(len(longer_words) - len(phrase_words) + 1):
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
            "type": "possible_repeated_hook",
        }
        for phrase, count in selected
    ]


def analyse_repeated_words(words):
    counts = Counter(words)

    return [
        {"word": word, "count": count}
        for word, count in counts.most_common(10)
        if count >= 3 and len(word) > 2 and word not in STOP_WORDS
    ]


def analyse_section_balance(sections):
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


def analyse_section_writing(sections):
    feedback = []

    for section in sections:
        name = section["name"]
        lines = section["lines"]
        advice = SECTION_ADVICE.get(name, SECTION_ADVICE["unlabelled"])

        feedback.append({
            "section": name,
            "line_count": len(lines),
            "feedback": advice,
        })

    return feedback

def analyse_language_by_section(sections):
    """Check Yoruba and English indicators in each song section."""
    results = []

    for section in sections:
        words = normalise_words(" ".join(section["lines"]))
        assessment = estimate_language(words)

        results.append({
            "section": section["name"],
            "language_assessment": assessment["label"],
            "yoruba_marker_hits": assessment["yoruba_marker_hits"],
            "english_marker_hits": assessment["english_marker_hits"],
            "possible_code_switching": assessment["possible_code_switching"],
        })

    return results


def analyse_chorus_memorability(sections):
    """Review chorus repetition and length using transparent heuristics."""
    choruses = [
        section for section in sections
        if section["name"] == "chorus"
    ]

    if not choruses:
        return {
            "status": "no labelled chorus found",
            "score": None,
            "signals": [],
            "suggestion": "Label the intended chorus for a separate review.",
            "score_is_not_a_hit_prediction": True,
        }

    lines = [
        line.strip()
        for section in choruses
        for line in section["lines"]
        if line.strip()
    ]

    normalized = [
        " ".join(normalise_words(line))
        for line in lines
    ]

    counts = Counter(normalized)
    repeated_lines = [
        line for line, count in counts.items()
        if line and count > 1
    ]

    words = [
        word for line in lines
        for word in normalise_words(line)
    ]

    signals = []

    if repeated_lines:
        signals.append("Repeated chorus lines may support listener recall.")

    if 8 <= len(words) <= 60:
        signals.append("Chorus length is within a compact review range.")

    if not signals:
        signals.append("Review the chorus for a clear central phrase.")

    score = min(
        100,
        (40 if repeated_lines else 10)
        + (30 if 8 <= len(words) <= 60 else 10)
        + (20 if len(set(words)) >= 3 else 5)
    )

    return {
        "status": "heuristic review only",
        "chorus_count": len(choruses),
        "word_count": len(words),
        "repeated_lines": repeated_lines[:5],
        "signals": signals,
        "score": score,
        "score_is_not_a_hit_prediction": True,
        "suggestion": "Sing the chorus over the beat and ask listeners which line they remember.",
    }


def analyse_line_writing(sections):
    """Provide practical feedback on individual lyric lines."""
    feedback = []

    for section in sections:
        for index, line in enumerate(section["lines"], start=1):
            words = normalise_words(line)
            syllables = estimate_syllables(line)
            notes = []

            if len(words) <= 3:
                notes.append("Short line: check whether it needs a response or musical space.")

            if len(words) >= 16:
                notes.append("Long line: check breathing, phrasing and possible splitting.")

            if len(words) >= 5 and len(set(words)) <= 2:
                notes.append("Repeated wording dominates this line; confirm it is intentional.")

            if not notes:
                notes.append("Review clarity, natural delivery and fit with the beat.")

            feedback.append({
                "section": section["name"],
                "line_number": index,
                "line": line,
                "word_count": len(words),
                "rough_syllable_estimate": syllables,
                "feedback": notes,
            })

    return feedback


def build_v3_songwriting_notes(sections, chorus_report):
    """Create additional structure-aware songwriting suggestions."""
    names = [section["name"] for section in sections]
    notes = []

    if "verse" in names and "chorus" in names:
        notes.append(
            "Check that the verse develops the story "
            "while the chorus carries the central message."
        )

    if names.count("chorus") > 1:
        notes.append(
            "Compare repeated chorus sections to confirm hook consistency."
        )

    if "bridge" not in names:
        notes.append(
            "A bridge is optional; add one only if the song needs a fresh turn."
        )

    if chorus_report.get("repeated_lines"):
        notes.append(
            "Review repeated chorus lines to confirm that repetition feels intentional."
        )

    if not notes:
        notes.append(
            "Clarify the song's central message and review each section's role."
        )

    return notes


def analyse_lyrics(lyrics, genre):
    """Create a structured first-pass analysis of supplied lyrics."""
    if not isinstance(lyrics, str) or not lyrics.strip():
        raise ValueError("Please provide song lyrics.")

    if len(lyrics) > MAX_LYRICS_LENGTH:
        raise ValueError("Lyrics are too long. Maximum is 20,000 characters.")

    if genre not in SUPPORTED_GENRES:
        raise ValueError("Please select a supported genre.")

    cleaned_lyrics = clean_lyric_input(lyrics.strip())
    sections = split_sections(cleaned_lyrics)
    words = normalise_words(cleaned_lyrics)

    if not sections:
        raise ValueError("No lyric lines were found. Please check your lyrics.")

    defaults = GENRE_DEFAULTS[genre]

    all_lines = [
        line
        for section in sections
        for line in section["lines"]
    ]

    repeated_words = analyse_repeated_words(words)
    repeated_phrases = find_repeated_phrases(all_lines)
    chorus_report = analyse_chorus_memorability(sections)
    section_names = [section["name"] for section in sections]

    has_chorus = "chorus" in section_names
    has_verse = "verse" in section_names

    section_balance = analyse_section_balance(sections)

    if not has_chorus:
        structure_suggestion = "Consider adding a clearly marked chorus or hook."
    elif not has_verse:
        structure_suggestion = "A chorus is identified. Consider adding a verse."
    else:
        structure_suggestion = "A verse and chorus are identified."

    if repeated_phrases:
        hook_suggestion = (
            "Repeated meaningful lines or phrases were found. "
            "Review them as possible hooks and confirm by singing them."
        )
    else:
        hook_suggestion = (
            "No strong repeated hook was identified. "
            "Consider repeating your most memorable central message."
        )

    return {
        "engine": ENGINE_NAME,
        "version": ENGINE_VERSION,
        "analysis_type": "deterministic_rule_based_v3",
        "genre": genre,
        "language_assessment": estimate_language(words),
        "emotional_indicators": analyse_emotion_details(
            words, all_lines
        )["primary_emotions"],
        "emotion_analysis": analyse_emotion_details(words, all_lines),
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
        "songwriting_feedback": {
            "section_feedback": analyse_section_writing(sections),
            "general_suggestion": (
                "Keep the song's central message clear. Use verses to develop "
                "the story and the chorus to reinforce its most memorable idea."
            ),
        },
        "musical_direction": {
            "suggested_bpm": defaults["bpm"],
            "suggested_bpm_range": defaults["bpm_range"],
            "suggested_mood": defaults["mood"],
            "arrangement_direction": defaults["arrangement"],
            "vocal_delivery_direction": defaults["delivery"],
            "tempo_is_suggestion_only": True,
        },
        "lyric_rhythm": analyse_rhythm(all_lines),
        "repeated_words": repeated_words,
        
                "repeated_words": repeated_words,
        "repeated_phrases": repeated_phrases,
        "v3_review": {
            "language_by_section": analyse_language_by_section(sections),
            "chorus_memorability": chorus_report,
            "line_level_feedback": analyse_line_writing(sections),
            "songwriting_notes": build_v3_songwriting_notes(
                sections, chorus_report
            ),
            "method": "Deterministic text heuristics; suggestions require artist review."
        },
        "limitations": [
            "This is deterministic rule-based analysis, not a trained generative AI model.",
            "Yoruba and English detection uses indicators and may misclassify words.",
            "Emotion analysis cannot fully understand context, metaphor or sarcasm.",
            "Yoruba syllable estimates do not reliably model tonal pronunciation or singing.",
            "Repeated phrases are possible hooks, not confirmed musical hooks.",
            "BPM and arrangement suggestions are genre-based, not audio measurements.",
            "The engine does not generate melodies, singing or audio.",
            "An artist should review all suggestions before production.",
        ],
    }

