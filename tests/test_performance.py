import unittest

from maqam_stream.performance import (
    HumanizationProfile,
    InstrumentProfile,
    PerformanceEvent,
    humanize_performance,
    validate_performance,
)


class PerformanceTests(unittest.TestCase):
    def setUp(self):
        self.instrument = InstrumentProfile(
            "test.string",
            min_pitch_cents=4000,
            max_pitch_cents=8800,
            max_polyphony=2,
            techniques=frozenset({"normal", "slide", "pizzicato"}),
            supports_microtonal=True,
            pitch_bend_range_cents=200,
        )

    def test_valid_events_are_sorted_and_playable(self):
        events = (
            PerformanceEvent("b", 480, 240, 6400, 90, "normal"),
            PerformanceEvent("a", 0, 480, 6000, 80, "pizzicato"),
        )
        result = validate_performance(events, self.instrument)
        self.assertEqual(tuple(item.event_id for item in result), ("a", "b"))

    def test_event_identity_and_text_fields_are_validated(self):
        invalid = (
            {"event_id": None},
            {"event_id": "  "},
            {"technique": None},
            {"articulation": ""},
        )
        for overrides in invalid:
            values = {
                "event_id": "event",
                "start_tick": 0,
                "duration_ticks": 120,
                "pitch_cents": 6000,
                "velocity": 90,
                "technique": "normal",
                "articulation": "sustain",
            }
            values.update(overrides)
            with self.subTest(overrides=overrides), self.assertRaises(ValueError):
                PerformanceEvent(**values)

    def test_event_pitch_must_be_within_midi_cents_range(self):
        for pitch in (-1, 12701, 6000.5, True):
            with self.subTest(pitch=pitch), self.assertRaisesRegex(ValueError, "pitch_cents"):
                PerformanceEvent("bad-pitch", 0, 120, pitch, 90)

    def test_instrument_pitch_bounds_must_be_integer_and_ordered(self):
        invalid_ranges = (
            (-1, 8800),
            (4000, 12701),
            (5000, 4000),
            (4000.5, 8800),
            (True, 8800),
        )
        for low, high in invalid_ranges:
            with self.subTest(low=low, high=high), self.assertRaisesRegex(ValueError, "pitch range"):
                InstrumentProfile("bad-range", low, high, 1, frozenset({"normal"}))

    def test_out_of_range_pitch_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "outside instrument pitch range"):
            validate_performance(
                (PerformanceEvent("low", 0, 240, 3000, 90),),
                self.instrument,
            )

    def test_unsupported_technique_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "does not support technique"):
            validate_performance(
                (PerformanceEvent("x", 0, 240, 6000, 90, "flutter_tongue"),),
                self.instrument,
            )

    def test_microtonal_event_requires_capability_and_bend_range(self):
        event = PerformanceEvent("quarter", 0, 240, 6150, 90)
        no_micro = InstrumentProfile(
            "plain", 4000, 8800, 1, frozenset({"normal"})
        )
        with self.assertRaisesRegex(ValueError, "does not support it"):
            validate_performance((event,), no_micro)
        narrow = InstrumentProfile(
            "narrow", 4000, 8800, 1, frozenset({"normal"}), True, 25
        )
        with self.assertRaisesRegex(ValueError, "pitch-bend range"):
            validate_performance((event,), narrow)

    def test_polyphony_limit_is_enforced(self):
        events = (
            PerformanceEvent("a", 0, 480, 6000, 80),
            PerformanceEvent("b", 0, 480, 6400, 80),
            PerformanceEvent("c", 120, 240, 6700, 80),
        )
        with self.assertRaisesRegex(ValueError, "polyphony exceeded"):
            validate_performance(events, self.instrument)

    def test_humanization_is_deterministic_and_preserves_locked_events(self):
        locked = PerformanceEvent("locked", 480, 240, 6000, 90, locked=True)
        free = PerformanceEvent("free", 960, 240, 6200, 90)
        profile = HumanizationProfile(12, 5, 0.1)
        first = humanize_performance(
            (locked, free), profile, seed=99, instrument=self.instrument
        )
        second = humanize_performance(
            (locked, free), profile, seed=99, instrument=self.instrument
        )
        self.assertEqual(first, second)
        self.assertEqual(first[0], locked)
        self.assertEqual(first[1].pitch_cents, free.pitch_cents)
        self.assertNotEqual(first[1], free)

    def test_invalid_humanization_seed_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "integer"):
            humanize_performance(
                (), HumanizationProfile(), seed=True, instrument=self.instrument
            )


if __name__ == "__main__":
    unittest.main()
