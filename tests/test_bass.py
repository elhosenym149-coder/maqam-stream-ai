import unittest

from maqam_stream.bass import compile_bass_progression, render_bass, validate_bass_pattern
from maqam_stream.midi import MidiTrack

PROVENANCE = [{"source_id": "fixture", "title": "Bass test fixture",
               "locator": "test:bass", "license": "test"}]
PATTERN = {
    "schema_version": "1.0", "pattern_id": "root-fifth", "name": "Root then fifth",
    "length_quarters": 4,
    "events": [
        {"start_quarters": 0, "duration_quarters": 2, "interval_cents": 0, "velocity": 90},
        {"start_quarters": 2, "duration_quarters": 2, "interval_cents": 700, "velocity": 78},
    ],
    "provenance": PROVENANCE, "confidence": 1.0, "review_status": "approved",
}
PROGRESSION = {
    "progression_id": "bass-loop", "review_status": "approved", "provenance": PROVENANCE,
    "steps": [
        {"duration_quarters": 4, "bass_root_midi": 36, "bass_pattern_id": "root-fifth"},
        {"duration_quarters": 4, "bass_root_midi": 41, "bass_pattern_id": "root-fifth"},
    ],
}


class BassEngineTests(unittest.TestCase):
    def test_compiles_explicit_roots_and_pattern_events(self):
        compiled = compile_bass_progression(PROGRESSION, {"root-fifth": PATTERN})
        self.assertEqual(compiled.duration_ticks, 3840)
        self.assertEqual([(e.start_tick, e.pitch_cents) for e in compiled.events],
                         [(0, 3600), (960, 4300), (1920, 4100), (2880, 4800)])

    def test_renders_to_midi_track(self):
        compiled = compile_bass_progression(PROGRESSION, {"root-fifth": PATTERN})
        track = MidiTrack("Bass", 1)
        render_bass(compiled, track, start_tick=120)
        notes = sorted((e.tick, e.data[1]) for e in track.events
                       if e.data and e.data[0] & 0xF0 == 0x90)
        self.assertEqual(notes, [(120, 36), (1080, 43), (2040, 41), (3000, 48)])

    def test_unreviewed_pattern_is_blocked(self):
        with self.assertRaisesRegex(ValueError, "not production-approved"):
            compile_bass_progression(PROGRESSION, {
                "root-fifth": {**PATTERN, "review_status": "unreviewed"}})

    def test_unreviewed_progression_is_blocked(self):
        with self.assertRaisesRegex(ValueError, "not production-approved"):
            compile_bass_progression({**PROGRESSION, "review_status": "unreviewed"},
                                     {"root-fifth": PATTERN})

    def test_missing_explicit_root_is_rejected_not_inferred(self):
        bad = {**PROGRESSION, "steps": [{"duration_quarters": 4,
                                         "bass_pattern_id": "root-fifth"}]}
        with self.assertRaisesRegex(ValueError, "bass_root_midi"):
            compile_bass_progression(bad, {"root-fifth": PATTERN})

    def test_unknown_pattern_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "unknown bass_pattern_id"):
            compile_bass_progression(PROGRESSION, {})

    def test_pattern_cannot_exceed_progression_step(self):
        short = {**PROGRESSION, "steps": [{
            "duration_quarters": 2, "bass_root_midi": 36,
            "bass_pattern_id": "root-fifth"}]}
        with self.assertRaisesRegex(ValueError, "longer than"):
            compile_bass_progression(short, {"root-fifth": PATTERN})

    def test_microtonal_bass_refuses_lossy_midi(self):
        micro = {**PATTERN, "events": [
            {"start_quarters": 0, "duration_quarters": 4,
             "interval_cents": 350, "velocity": 90}]}
        compiled = compile_bass_progression(PROGRESSION, {"root-fifth": micro})
        with self.assertRaisesRegex(ValueError, "pitch-bend/MPE"):
            render_bass(compiled, MidiTrack("Bass", 1))

    def test_overlapping_pattern_events_are_rejected(self):
        bad = {**PATTERN, "events": [
            {"start_quarters": 0, "duration_quarters": 3, "interval_cents": 0, "velocity": 90},
            {"start_quarters": 2, "duration_quarters": 2, "interval_cents": 700, "velocity": 80}]}
        with self.assertRaisesRegex(ValueError, "must not overlap"):
            validate_bass_pattern(bad)


if __name__ == "__main__":
    unittest.main()
