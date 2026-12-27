
import unittest

from lyrics_intelligence import (
    analyse_lyrics,
    split_sections,
    estimate_syllables,
    ENGINE_VERSION,
    SUPPORTED_GENRES,
)


class TestLyricsIntelligence(unittest.TestCase):

    def setUp(self):
        self.lyrics = (
            "[Verse]\n"
            "I believe in my dreams\n"
            "My future will be bright\n"
            "I will keep on shining\n"
            "\n"
            "[Chorus]\n"
            "My breakthrough is coming\n"
            "My breakthrough is coming\n"
            "My blessing is coming"
        )

    def test_engine_version_is_v3(self):
        self.assertEqual(ENGINE_VERSION, "3.0.0")

    def test_individual_lines_are_preserved(self):
        sections = split_sections(self.lyrics)
        self.assertEqual(len(sections), 2)
        self.assertEqual(sections[0]["name"], "verse")
        self.assertEqual(sections[0]["line_count"], 3)
        self.assertEqual(sections[1]["name"], "chorus")

    def test_total_line_count(self):
        report = analyse_lyrics(self.lyrics, "Afrobeats")
        self.assertEqual(report["structure_checks"]["line_count"], 6)

    def test_syllable_estimate_per_line(self):
        report = analyse_lyrics(self.lyrics, "Afrobeats")
        estimates = report["lyric_rhythm"][
            "rough_syllable_estimates_per_line"
        ]
        self.assertEqual(len(estimates), 6)
        self.assertTrue(all(value > 0 for value in estimates))

    def test_repeated_hook_detection(self):
        report = analyse_lyrics(self.lyrics, "Afrobeats")
        phrases = report["hook_analysis"]["repeated_phrases"]
        self.assertTrue(len(phrases) > 0)

    def test_yoruba_english_indicators(self):
        lyrics = (
            "[Verse]\n"
            "Oluwa mo dupe for my life\n"
            "You have given me hope"
        )
        report = analyse_lyrics(lyrics, "Gospel")
        self.assertEqual(
            report["language_assessment"]["label"],
            "possible Yoruba-English mix"
        )

    def test_language_analysis_by_section(self):
        lyrics = (
            "[Verse]\n"
            "Oluwa mo dupe\n"
            "\n"
            "[Chorus]\n"
            "You are my light"
        )
        report = analyse_lyrics(lyrics, "Gospel")
        results = report["v3_review"]["language_by_section"]

        self.assertEqual(len(results), 2)
        self.assertEqual(results[0]["section"], "verse")
        self.assertEqual(results[1]["section"], "chorus")
        self.assertIn("language_assessment", results[0])

    def test_chorus_memorability_report(self):
        report = analyse_lyrics(self.lyrics, "Afrobeats")
        chorus = report["v3_review"]["chorus_memorability"]

        self.assertEqual(chorus["status"], "heuristic review only")
        self.assertGreater(chorus["score"], 0)
        self.assertTrue(chorus["score_is_not_a_hit_prediction"])
        self.assertTrue(len(chorus["repeated_lines"]) > 0)

    def test_missing_chorus_is_handled(self):
        lyrics = "[Verse]\nI keep moving forward"
        report = analyse_lyrics(lyrics, "Afrobeats")
        chorus = report["v3_review"]["chorus_memorability"]

        self.assertIsNone(chorus["score"])
        self.assertEqual(
            chorus["status"],
            "no labelled chorus found"
        )

    def test_line_level_feedback(self):
        report = analyse_lyrics(self.lyrics, "Afrobeats")
        feedback = report["v3_review"]["line_level_feedback"]

        self.assertEqual(len(feedback), 6)
        self.assertIn("line", feedback[0])
        self.assertIn("feedback", feedback[0])
        self.assertIn("rough_syllable_estimate", feedback[0])

    def test_songwriting_notes_exist(self):
        report = analyse_lyrics(self.lyrics, "Afrobeats")
        notes = report["v3_review"]["songwriting_notes"]

        self.assertIsInstance(notes, list)
        self.assertGreater(len(notes), 0)

    def test_section_structure(self):
        report = analyse_lyrics(self.lyrics, "Afrobeats")
        checks = report["structure_checks"]

        self.assertTrue(checks["has_verse"])
        self.assertTrue(checks["has_chorus"])

    def test_all_supported_genres(self):
        for genre in SUPPORTED_GENRES:
            with self.subTest(genre=genre):
                report = analyse_lyrics(self.lyrics, genre)
                self.assertEqual(report["genre"], genre)

    def test_v2_report_fields_are_preserved(self):
        report = analyse_lyrics(self.lyrics, "Afrobeats")

        required_keys = [
            "engine",
            "version",
            "analysis_type",
            "genre",
            "language_assessment",
            "emotion_analysis",
            "song_structure",
            "structure_checks",
            "hook_analysis",
            "songwriting_feedback",
            "musical_direction",
            "lyric_rhythm",
            "repeated_words",
            "repeated_phrases",
            "limitations",
        ]

        for key in required_keys:
            with self.subTest(key=key):
                self.assertIn(key, report)

    def test_v3_report_is_connected(self):
        report = analyse_lyrics(self.lyrics, "Afrobeats")

        self.assertEqual(
            report["analysis_type"],
            "deterministic_rule_based_v3"
        )
        self.assertIn("v3_review", report)

    def test_invalid_genre(self):
        with self.assertRaises(ValueError):
            analyse_lyrics(self.lyrics, "Unknown Genre")

    def test_empty_lyrics(self):
        with self.assertRaises(ValueError):
            analyse_lyrics("", "Afrobeats")

    def test_whitespace_only_lyrics(self):
        with self.assertRaises(ValueError):
            analyse_lyrics("   \n  ", "Afrobeats")

    def test_non_text_input(self):
        with self.assertRaises(ValueError):
            analyse_lyrics(None, "Afrobeats")

    def test_no_lyric_lines(self):
        with self.assertRaises(ValueError):
            analyse_lyrics("[Verse]\n\n[Chorus]", "Afrobeats")

    def test_lyrics_size_limit(self):
        with self.assertRaises(ValueError):
            analyse_lyrics("A" * 20001, "Afrobeats")

    def test_syllable_estimator(self):
        self.assertGreater(
            estimate_syllables("beautiful tomorrow"), 0
        )


if __name__ == "__main__":
    unittest.main()
