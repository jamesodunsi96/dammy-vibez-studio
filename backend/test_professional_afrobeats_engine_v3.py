
import unittest
import numpy as np

from professional_afrobeats_engine_v3 import (
    SAMPLE_RATE,
    render_professional_afrobeats_v3,
)


class TestProfessionalAfrobeatsV3(unittest.TestCase):
    def test_shape_dtype_and_duration(self):
        audio = render_professional_afrobeats_v3(duration=8)
        self.assertEqual(audio.shape, (8 * SAMPLE_RATE, 2))
        self.assertEqual(audio.dtype, np.float32)

    def test_non_silent_finite_output(self):
        audio = render_professional_afrobeats_v3(duration=8)
        self.assertGreater(float(np.max(np.abs(audio))), 0.001)
        self.assertTrue(np.isfinite(audio).all())

    def test_peak_is_safe(self):
        audio = render_professional_afrobeats_v3(duration=8, energy="high")
        self.assertLessEqual(float(np.max(np.abs(audio))), 0.951)

    def test_seed_is_deterministic(self):
        a = render_professional_afrobeats_v3(duration=8, seed=44)
        b = render_professional_afrobeats_v3(duration=8, seed=44)
        np.testing.assert_array_equal(a, b)

    def test_different_seed_changes_percussion(self):
        a = render_professional_afrobeats_v3(duration=8, seed=44)
        b = render_professional_afrobeats_v3(duration=8, seed=45)
        self.assertFalse(np.array_equal(a, b))

    def test_keys(self):
        for key in ("A", "C", "F#", "G#", "Bb"):
            with self.subTest(key=key):
                audio = render_professional_afrobeats_v3(duration=8, key=key)
                self.assertTrue(np.isfinite(audio).all())

    def test_tempos_and_energy(self):
        for bpm in (85, 104, 120):
            for energy in ("low", "medium", "high"):
                with self.subTest(bpm=bpm, energy=energy):
                    audio = render_professional_afrobeats_v3(
                        duration=8, bpm=bpm, energy=energy
                    )
                    self.assertEqual(audio.shape[1], 2)

    def test_invalid_parameters(self):
        cases = (
            {"bpm": 130},
            {"duration": 7},
            {"duration": 181},
            {"key": "H"},
            {"energy": "extreme"},
        )
        for options in cases:
            with self.subTest(options=options):
                with self.assertRaises(ValueError):
                    render_professional_afrobeats_v3(**options)


if __name__ == "__main__":
    unittest.main()
