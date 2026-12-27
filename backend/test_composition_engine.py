
import unittest

from lyrics_intelligence import analyse_lyrics
from composition_engine import create_composition_blueprint


class TestCompositionEngine(unittest.TestCase):

    def setUp(self):
        self.lyrics = (
            "[Intro]\n"
            "Oh yeah, here we go\n"
            "\n"
            "[Verse]\n"
            "I believe in my dreams\n"
            "My future will be bright\n"
            "\n"
            "[Pre-Chorus]\n"
            "I can feel my time is near\n"
            "\n"
            "[Chorus]\n"
            "My breakthrough is coming\n"
            "My breakthrough is coming\n"
            "\n"
            "[Bridge]\n"
            "I will never lose my faith\n"
            "\n"
            "[Outro]\n"
            "My time is now"
        )

        self.analysis = analyse_lyrics(
            self.lyrics,
            "Afrobeats"
        )

    def test_blueprint_is_created_from_v3_analysis(self):
        result = create_composition_blueprint(self.analysis)

        self.assertEqual(
            result["engine"],
            "DAMMY_VIBES_COMPOSITION_ENGINE"
        )
        self.assertEqual(result["version"], "0.1.0")
        self.assertEqual(
            result["composition_type"],
            "deterministic_blueprint"
        )

    def test_genre_and_bpm_are_preserved(self):
        result = create_composition_blueprint(self.analysis)

        self.assertEqual(result["genre"], "Afrobeats")
        self.assertEqual(
            result["suggested_bpm"],
            self.analysis["musical_direction"]["suggested_bpm"]
        )

    def test_all_song_sections_are_arranged_in_order(self):
        result = create_composition_blueprint(self.analysis)

        expected = [
            "intro",
            "verse",
            "pre_chorus",
            "chorus",
            "bridge",
            "outro",
        ]

        actual = [
            section["section"]
            for section in result["sections"]
        ]

        self.assertEqual(actual, expected)

    def test_chorus_has_high_energy(self):
        result = create_composition_blueprint(self.analysis)

        chorus = next(
            section for section in result["sections"]
            if section["section"] == "chorus"
        )

        self.assertEqual(chorus["energy"], "high")

    def test_verse_keeps_space_for_lead_vocal(self):
        result = create_composition_blueprint(self.analysis)

        verse = next(
            section for section in result["sections"]
            if section["section"] == "verse"
        )

        self.assertIn("lead vocal", verse["vocal_focus"])

    def test_every_supported_genre_has_a_blueprint(self):
        genres = [
            "Afrobeats",
            "Afropop",
            "Amapiano",
            "Gospel",
            "Hip-hop",
            "R&B",
            "Dancehall",
            "Afro-fusion",
        ]

        for genre in genres:
            with self.subTest(genre=genre):
                analysis = analyse_lyrics(self.lyrics, genre)
                result = create_composition_blueprint(analysis)

                self.assertEqual(result["genre"], genre)
                self.assertTrue(result["instrument_palette"])
                self.assertTrue(result["sections"])

    def test_invalid_analysis_is_rejected(self):
        with self.assertRaises(ValueError):
            create_composition_blueprint(None)

    def test_unsupported_genre_is_rejected(self):
        invalid = dict(self.analysis)
        invalid["genre"] = "Unknown Genre"

        with self.assertRaises(ValueError):
            create_composition_blueprint(invalid)

    def test_missing_sections_are_rejected(self):
        invalid = dict(self.analysis)
        invalid["song_structure"] = []

        with self.assertRaises(ValueError):
            create_composition_blueprint(invalid)

    def test_invalid_bpm_is_rejected(self):
        invalid = dict(self.analysis)
        invalid["musical_direction"] = {
            "suggested_bpm": 500
        }

        with self.assertRaises(ValueError):
            create_composition_blueprint(invalid)


if __name__ == "__main__":
    unittest.main()
