import unittest
from fractions import Fraction

from maqam_stream.clock_adaptation import (
    TempoRange,
    adapt_pattern_tempo,
    grid_position_to_tick,
    resolve_swing_ratio,
    translate_grid_position,
    transpose_pitch_cents,
)


class ClockAdaptationTests(unittest.TestCase):
    def test_pattern_tempo_supports_explicit_half_and_double_time(self):
        native = TempoRange(130, 150)
        half = adapt_pattern_tempo(70, 140, native)
        double = adapt_pattern_tempo(280, 140, native)
        self.assertEqual((half.time_scale, half.mode), (2.0, "half_time"))
        self.assertEqual((double.time_scale, double.mode), (0.5, "double_time"))

    def test_pattern_tempo_rejects_unapproved_ratio_and_out_of_range_native_value(self):
        with self.assertRaisesRegex(ValueError, "not an explicit"):
            adapt_pattern_tempo(100, 150, TempoRange(120, 160))
        with self.assertRaisesRegex(ValueError, "outside"):
            adapt_pattern_tempo(100, 170, TempoRange(120, 160))

    def test_grid_translation_preserves_exact_fraction(self):
        target_units = translate_grid_position(1, 16, 12)
        self.assertEqual(target_units, Fraction(3, 4))
        bar_fraction = target_units / 12
        self.assertEqual(bar_fraction, Fraction(1, 16))
        self.assertEqual(grid_position_to_tick(bar_fraction, 1920), 120)

    def test_grid_tick_rounding_requires_explicit_policy(self):
        with self.assertRaisesRegex(ValueError, "not exactly representable"):
            grid_position_to_tick(Fraction(1, 48), 1000)
        self.assertEqual(grid_position_to_tick(Fraction(1, 48), 1000, rounding="nearest"), 21)
        self.assertEqual(grid_position_to_tick(Fraction(1, 48), 1000, rounding="floor"), 20)

    def test_swing_precedence_is_user_then_drums_then_master(self):
        self.assertEqual(resolve_swing_ratio(0.5), 0.5)
        self.assertEqual(resolve_swing_ratio(0.5, drums_swing=0.62), 0.62)
        self.assertEqual(resolve_swing_ratio(0.5, drums_swing=0.62, user_lock=0.4), 0.4)

    def test_invalid_swing_is_rejected(self):
        with self.assertRaisesRegex(ValueError, r"\[0, 1\]"):
            resolve_swing_ratio(1.2)

    def test_tonic_transposition_preserves_cents_and_checks_range(self):
        self.assertEqual(
            transpose_pitch_cents(6150, source_tonic_midi=60, master_tonic_midi=62),
            6350,
        )
        with self.assertRaisesRegex(ValueError, "exceeds MIDI range"):
            transpose_pitch_cents(12700, source_tonic_midi=60, master_tonic_midi=61)


if __name__ == "__main__":
    unittest.main()
