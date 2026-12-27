
import unittest
import numpy as np

from professional_afrobeats_engine_v2 import (
    SAMPLE_RATE,
    render_professional_afrobeats_v2,
)


class TestProfessionalAfrobeatsV2(unittest.TestCase):

    def test_stereo_audio_and_duration(self):
        audio = render_professional_afrobeats_v2(duration=8)

        self.assertEqual(audio.shape, (8 * SAMPLE_RATE, 2))
        self.assertEqual(audio.dtype, np.float32)

    def test_audio_is_not_silent(self):
        audio = render_professional_afrobeats_v2(duration=8)

        self.assertGreater(float(np.max(np.abs(audio))), 0.001)

    def test_audio_contains_no_invalid_values(self):
        audio = render_professional_afrobeats_v2(duration=8)

        self.assertTrue(np.isfinite(audio).all())

    def test_peak_is_bounded(self):
        audio = render_professional_afrobeats_v2(duration=8)

        self.assertLessEqual(
            float(np.max(np.abs(audio))),
            0.921
        )

    def test_same_seed_produces_same_audio(self):
        first = render_professional_afrobeats_v2(
            duration=8,
            seed=21
        )

        second = render_professional_afrobeats_v2(
            duration=8,
            seed=21
        )

        np.testing.assert_array_equal(first, second)

    def test_different_seed_changes_audio(self):
        first = render_professional_afrobeats_v2(
            duration=8,
            seed=21
        )

        second = render_professional_afrobeats_v2(
            duration=8,
            seed=99
        )

        self.assertFalse(np.array_equal(first, second))

    def test_supported_keys(self):
        for key in ("A", "C", "F#", "G#", "Bb"):
            with self.subTest(key=key):
                audio = render_professional_afrobeats_v2(
                    duration=8,
                    key=key
                )

                self.assertTrue(np.isfinite(audio).all())

    def test_supported_tempos(self):
        for bpm in (85, 104, 120):
            with self.subTest(bpm=bpm):
                audio = render_professional_afrobeats_v2(
                    duration=8,
                    bpm=bpm
                )

                self.assertTrue(np.isfinite(audio).all())

    def test_supported_energy_levels(self):
        for energy in ("low", "medium", "high"):
            with self.subTest(energy=energy):
                audio = render_professional_afrobeats_v2(
                    duration=8,
                    energy=energy
                )

                self.assertTrue(np.isfinite(audio).all())

    def test_invalid_inputs(self):
        invalid_options = [
            {"duration": 5},
            {"duration": 200},
            {"bpm": 150},
            {"key": "INVALID"},
            {"energy": "extreme"},
        ]

        for options in invalid_options:
            with self.subTest(options=options):
                with self.assertRaises(ValueError):
                    render_professional_afrobeats_v2(**options)


if __name__ == "__main__":
    unittest.main()
