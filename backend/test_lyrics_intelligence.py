
import unittest

from lyrics_intelligence import (
    analyse_lyrics,
    split_sections,
    estimate_syllables,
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
            "My blessing is coming"
        )

    def test_individual_lines_are_preserved(self):
        sections = split_sections(self.lyrics)

        self.assertEqual(len(sections), 2)
        self.assertEqual(sections[0]["name"], "verse")
        self.assertEqual(sections[0]["line_count"], 3)
        self.assertEqual(sections[1]["name"], "chorus")
        self.assertEqual(sections[1]["line_count"], 2)

    def test_total_line_count(self):
        report = analyse_lyrics(self.lyrics, "Afrobeats")

        self.assertEqual(
            report["structure_checks"]["line_count"], 5
        )

    def test_syllable_estimate_per_line(self):
        report = analyse_lyrics(self.lyrics, "Afrobeats")

        estimates = report["lyric_rhythm"][
            "rough_syllable_estimates_per_line"
        ]

        self.assertEqual(len(estimates), 5)
        self.assertTrue(all(value > 0 for value in estimates))

    def test_repeated_hook_detection(self):
        lyrics = (
            "[Verse]\n"
            "I am moving forward\n"
            "\n"
            "[Chorus]\n"
            "My breakthrough is coming\n"
            "My breakthrough is coming"
        )

        report = analyse_lyrics(lyrics, "Afrobeats")

        phrases = report["hook_analysis"]["repeated_phrases"]
        self.assertTrue(
            any(
                item["phrase"] == "breakthrough is coming"
                for item in phrases
            )
        )

    def test_yoruba_english_indicators(self):
        lyrics = (
            "[Verse]\n"
            "Oluwa mo dupe for my life\n"
            "You have given me hope"
        )

        report = analyse_lyrics(lyrics, "Gospel")

        language = report["language_assessment"]

        self.assertEqual(
            language["label"],
            "possible Yoruba-English mix"
        )

    def test_section_structure(self):
        report = analyse_lyrics(self.lyrics, "Afrobeats")

        checks = report["structure_checks"]

        self.assertTrue(checks["has_verse"])
        self.assertTrue(checks["has_chorus"])

    def test_invalid_genre(self):
        with self.assertRaises(ValueError):
            analyse_lyrics(self.lyrics, "Unknown Genre")

    def test_empty_lyrics(self):
        with self.assertRaises(ValueError):
            analyse_lyrics("", "Afrobeats")

    def test_lyrics_size_limit(self):
        with self.assertRaises(ValueError):
            analyse_lyrics("A" * 20001, "Afrobeats")

    def test_syllable_estimator(self):
        self.assertGreater(
            estimate_syllables("beautiful tomorrow"), 0
        )


if __name__ == "__main__":
    unittest.main()
