import unittest

from maqam_stream.rhythm_source import (
    compile_reviewed_rhythm,
    parse_raw_skeleton,
    render_reviewed_rhythm,
    validate_skeleton_grid,
)

BASE = {
    "schema_version": "1.0",
    "rhythm_id": "cycle",
    "name": "Cycle",
    "name_ar": "دورة",
    "meter": {"numerator": 4, "denominator": 4},
    "subdivisions_per_beat": 2,
    "strokes": [
        {"position": 0, "sound": "dum", "accent": "strong"},
        {"position": 2, "sound": "tak", "accent": "medium"},
        {"position": 4, "sound": "rest", "accent": "weak"},
    ],
    "variant_labels": [],
    "tempo_range_bpm": None,
    "provenance": [{
        "source_id": "fixture", "title": "Fixture",
        "locator": "test:fixture", "license": "test",
    }],
    "confidence": 1.0,
    "review_status": "approved",
}


class RhythmSourceTests(unittest.TestCase):
    def test_unknown_symbols_preserved_without_mapping(self):
        raw = "D . Kx\nB"
        parsed = parse_raw_skeleton(raw)
        self.assertEqual(parsed.raw, raw)
        self.assertEqual([token.symbol for token in parsed.tokens], list("D.KxB"))
        self.assertEqual([token.source_offset for token in parsed.tokens], [0, 2, 4, 5, 7])
        self.assertEqual(parsed.semantic_status, "unresolved")

    def test_invalid_meter_and_subdivision(self):
        skeleton = parse_raw_skeleton("D.K")
        with self.assertRaises(ValueError):
            validate_skeleton_grid(skeleton, 4, 3, 2)
        with self.assertRaises(ValueError):
            validate_skeleton_grid(skeleton, 4, 4, 0)

    def test_grid_length_mismatch(self):
        with self.assertRaises(ValueError):
            validate_skeleton_grid(
                parse_raw_skeleton("D.K"), 4, 4, 2, expected_slots=8
            )

    def test_approved_pattern_compiles_to_expected_ticks(self):
        events = compile_reviewed_rhythm(BASE)
        self.assertEqual(
            [(event.tick, event.note, event.velocity) for event in events],
            [(0, 36, 108), (480, 38, 82)],
        )
        self.assertEqual(events[1].position.numerator, 1)

    def test_unreviewed_pattern_blocked(self):
        with self.assertRaisesRegex(ValueError, "not production-approved"):
            compile_reviewed_rhythm({**BASE, "review_status": "unreviewed"})

    def test_duplicate_same_sound_rejected_but_distinct_simultaneous_sounds_allowed(self):
        duplicate = {**BASE, "strokes": [
            {"position": 0, "sound": "dum", "accent": "strong"},
            {"position": 0, "sound": "dum", "accent": "medium"},
        ]}
        with self.assertRaisesRegex(ValueError, "duplicate rhythm event"):
            compile_reviewed_rhythm(duplicate)
        simultaneous = {**BASE, "strokes": [
            {"position": 0, "sound": "dum", "accent": "strong"},
            {"position": 0, "sound": "tak", "accent": "medium"},
        ]}
        self.assertEqual(len(compile_reviewed_rhythm(simultaneous)), 2)

    def test_overlapping_same_midi_note_is_rejected(self):
        record = {**BASE, "strokes": [
            {"position": 0, "sound": "dum", "accent": "strong"},
            {"position": 1, "sound": "dum", "accent": "medium"},
        ]}
        with self.assertRaisesRegex(ValueError, "overlapping MIDI events"):
            compile_reviewed_rhythm(record, duration_ticks=300)

    def test_unknown_sound_requires_explicit_mapping(self):
        record = {**BASE, "strokes": [
            {"position": 0, "sound": "other", "accent": "strong"}
        ]}
        with self.assertRaisesRegex(ValueError, "no explicit MIDI note mapping"):
            compile_reviewed_rhythm(record)

    def test_stroke_velocity_duration_articulation_and_variant_are_preserved(self):
        record = {**BASE, "variant_labels": ["fill"], "strokes": [
            {"position": 0, "sound": "dum", "accent": "weak", "velocity": 117,
             "duration_ticks": 90, "articulation": "flam", "variant": "fill"}
        ]}
        event = compile_reviewed_rhythm(record)[0]
        self.assertEqual((event.velocity, event.duration), (117, 90))
        self.assertEqual((event.articulation, event.variant), ("flam", "fill"))

    def test_variant_must_be_declared(self):
        record = {**BASE, "strokes": [
            {"position": 0, "sound": "dum", "accent": "strong", "variant": "ghost"}
        ]}
        with self.assertRaisesRegex(ValueError, "variant_labels"):
            compile_reviewed_rhythm(record)

    def test_renderer_adds_only_compiled_events_to_track(self):
        from maqam_stream.midi import MidiTrack
        track = MidiTrack("Drums", 9)
        events = render_reviewed_rhythm(BASE, track, start_tick=960)
        self.assertEqual(len(events), 2)
        self.assertEqual(
            sorted(event.tick for event in track.events),
            [960, 1140, 1440, 1620],
        )

    def test_renderer_blocks_unreviewed_records(self):
        from maqam_stream.midi import MidiTrack
        track = MidiTrack("Drums", 9)
        with self.assertRaises(ValueError):
            render_reviewed_rhythm({**BASE, "review_status": "unreviewed"}, track)

    def test_compilation_is_deterministic(self):
        self.assertEqual(
            compile_reviewed_rhythm(BASE), compile_reviewed_rhythm(BASE)
        )


if __name__ == "__main__":
    unittest.main()
