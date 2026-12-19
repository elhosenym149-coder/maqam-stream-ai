import random
import unittest

from maqam_stream.melody import (
    PhraseNote,
    generate_melody_performance_events,
    phrase_to_performance_events,
)
from maqam_stream.performance import InstrumentProfile
from maqam_stream.scale import ScaleDefinition


class MelodyPerformanceTests(unittest.TestCase):
    def setUp(self):
        self.scale = ScaleDefinition(
            "fixture.micro",
            "Fixture microtonal scale",
            (0, 200, 350, 500, 700, 850, 1050, 1200),
            True,
            "approved",
            True,
            "knowledge:scale:fixture",
        )
        self.instrument = InstrumentProfile(
            "oud.fixture",
            4800,
            8400,
            1,
            frozenset({"normal"}),
            supports_microtonal=True,
            pitch_bend_range_cents=200,
        )

    def test_phrase_degree_conversion_preserves_microtonal_cents(self):
        phrase = (
            PhraseNote(0, 240, 0, 0, 0.8),
            PhraseNote(240, 240, 2, 0, 0.7),
            PhraseNote(480, 480, 4, 1, 0.9),
        )
        events = phrase_to_performance_events(phrase, self.scale, 60)
        self.assertEqual(
            tuple(event.pitch_cents for event in events),
            (6000, 6350, 7900),
        )

    def test_generated_phrase_is_seeded_and_instrument_validated(self):
        args = dict(
            start_tick=0,
            bars=2,
            bar_ticks=1920,
            beat_ticks=480,
            energy=0.7,
            scale=self.scale,
            root_midi=60,
            instrument=self.instrument,
            seed=2026,
        )
        first = generate_melody_performance_events(**args)
        second = generate_melody_performance_events(**args)
        self.assertEqual(first, second)
        self.assertTrue(first)
        self.assertTrue(all(4800 <= event.pitch_cents <= 8400 for event in first))

    def test_research_scale_is_not_used_for_production_melody(self):
        research = ScaleDefinition(
            "research.scale", "Research", (0, 200, 400, 700, 900, 1200),
            False, "unreviewed", False, "knowledge:research",
        )
        with self.assertRaisesRegex(ValueError, "not production eligible"):
            generate_melody_performance_events(
                start_tick=0, bars=1, bar_ticks=1920, beat_ticks=480,
                energy=0.5, scale=research, root_midi=60,
                instrument=self.instrument, seed=1,
            )

    def test_phrase_degree_outside_scale_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "outside scale"):
            phrase_to_performance_events(
                (PhraseNote(0, 120, 9, 0, 0.8),), self.scale, 60
            )

    def test_phrase_note_validates_duration_and_velocity(self):
        with self.assertRaisesRegex(ValueError, "duration"):
            PhraseNote(0, 0, 0, 0, 0.8)
        with self.assertRaisesRegex(ValueError, "velocity_factor"):
            PhraseNote(0, 120, 0, 0, 1.5)


if __name__ == "__main__":
    unittest.main()
