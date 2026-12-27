
import unittest
import numpy as np

from professional_afrobeats_engine import (
    SAMPLE_RATE,
    make_scale,
    note_frequency,
    render_professional_afrobeats,
)


class TestProfessionalAfrobeatsEngine(unittest.TestCase):

    def test_default_audio_generation(self):
        audio = render_professional_afrobeats(duration=8)

        self.assertIsInstance(audio, np.ndarray)
        self.assertEqual(audio.ndim, 2)
        self.assertEqual(audio.shape[1], 2)
        self.assertEqual(audio.dtype, np.float32)
        self.assertEqual(len(audio), 8 * SAMPLE_RATE)

    def test_audio_is_not_silent(self):
        audio = render_professional_afrobeats(duration=8)

        self.assertGreater(float(np.max(np.abs(audio))), 0.001)

    def test_audio_has_no_invalid_numbers(self):
        audio = render_professional_afrobeats(duration=8)

        self.assertTrue(np.isfinite(audio).all())

    def test_output_peak_is_safe(self):
        audio = render_professional_afrobeats(duration=8)

        self.assertLessEqual(float(np.max(np.abs(audio))), 0.961)

    def test_different_keys(self):
        for key in ("A", "C", "F#", "G#"):
            audio = render_professional_afrobeats(
                duration=8, key=key
            )
            self.assertTrue(np.isfinite(audio).all())

    def test_different_tempos(self):
        for bpm in (85, 104, 120):
            audio = render_professional_afrobeats(
                duration=8, bpm=bpm
            )
            self.assertTrue(np.isfinite(audio).all())

    def test_energy_settings(self):
        for energy in ("low", "medium", "high"):
            audio = render_professional_afrobeats(
                duration=8, energy=energy
            )
            self.assertGreater(float(np.max(np.abs(audio))), 0.001)

    def test_same_seed_is_reproducible(self):
        first = render_professional_afrobeats(
            duration=8, seed=42
        )
        second = render_professional_afrobeats(
            duration=8, seed=42
        )

        np.testing.assert_array_equal(first, second)

    def test_invalid_duration_is_rejected(self):
        with self.assertRaises(ValueError):
            render_professional_afrobeats(duration=5)

    def test_invalid_bpm_is_rejected(self):
        with self.assertRaises(ValueError):
            render_professional_afrobeats(bpm=150)

    def test_invalid_key_is_rejected(self):
        with self.assertRaises(ValueError):
            make_scale("INVALID")

    def test_note_frequency(self):
        self.assertAlmostEqual(note_frequency(69), 440.0)

    def test_invalid_energy_is_rejected(self):
        with self.assertRaises(ValueError):
            render_professional_afrobeats(
                duration=8, energy="extreme"
            )


if __name__ == "__main__":
    unittest.main()
