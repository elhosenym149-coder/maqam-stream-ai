import unittest
from maqam_stream.harmony import build_chord_events, compile_progression, render_progression
from maqam_stream.midi import MidiTrack

PROVENANCE = [{"source_id": "fixture", "title": "Test fixture",
               "locator": "test:harmony", "license": "test"}]
CHORD = {"schema_version": "1.0", "chord_id": "triad", "name": "Explicit triad",
         "intervals_cents": [0, 400, 700], "inversion": 0,
         "provenance": PROVENANCE, "confidence": 1.0, "review_status": "approved"}
PROGRESSION = {"schema_version": "1.0", "progression_id": "loop", "name": "Two chords",
               "steps": [{"chord_id": "triad", "duration_quarters": 2},
                         {"chord_id": "triad", "duration_quarters": 2, "velocity": 96}],
               "provenance": PROVENANCE, "confidence": 1.0, "review_status": "approved"}


class HarmonyEngineTests(unittest.TestCase):
    def test_builds_explicit_chord_tones_as_absolute_cents(self):
        events = build_chord_events(CHORD, root_midi=60, start_tick=120,
                                    duration_ticks=240, velocity=90)
        self.assertEqual([e.pitch_cents for e in events], [6000, 6400, 6700])
        self.assertTrue(all(e.start_tick == 120 and e.duration_ticks == 240 for e in events))

    def test_inversion_moves_selected_lower_tones_up_an_octave(self):
        chord = {**CHORD, "inversion": 1}
        events = build_chord_events(chord, root_midi=60, start_tick=0, duration_ticks=120)
        self.assertEqual([e.pitch_cents for e in events], [6400, 6700, 7200])

    def test_unreviewed_chord_blocked(self):
        with self.assertRaisesRegex(ValueError, "not production-approved"):
            build_chord_events({**CHORD, "review_status": "unreviewed"},
                               root_midi=60, start_tick=0, duration_ticks=120)

    def test_progression_compiles_sequential_chords_deterministically(self):
        compiled = compile_progression(PROGRESSION, {"triad": CHORD}, root_midi=60)
        self.assertEqual(compiled.duration_ticks, 1920)
        self.assertEqual([e.start_tick for e in compiled.events],
                         [0, 0, 0, 960, 960, 960])
        self.assertEqual([e.velocity for e in compiled.events[-3:]], [96, 96, 96])
        self.assertEqual(compiled, compile_progression(PROGRESSION, {"triad": CHORD}, root_midi=60))

    def test_unreviewed_progression_blocked(self):
        with self.assertRaisesRegex(ValueError, "not production-approved"):
            compile_progression({**PROGRESSION, "review_status": "unreviewed"},
                                {"triad": CHORD}, root_midi=60)

    def test_missing_chord_reference_rejected(self):
        with self.assertRaisesRegex(ValueError, "unknown chord_id"):
            compile_progression(PROGRESSION, {}, root_midi=60)

    def test_renderer_writes_semitone_chords(self):
        compiled = compile_progression(PROGRESSION, {"triad": CHORD}, root_midi=60)
        track = MidiTrack("Harmony", 2)
        render_progression(compiled, track, start_tick=480)
        note_ons = [
            (event.tick, event.data[1])
            for event in track.events
            if event.data and event.data[0] & 0xF0 == 0x90
        ]
        self.assertEqual(sorted(note_ons),
                         [(480, 60), (480, 64), (480, 67),
                          (1440, 60), (1440, 64), (1440, 67)])

    def test_microtonal_chord_refuses_lossy_midi_render(self):
        chord = {**CHORD, "intervals_cents": [0, 350, 700]}
        compiled = compile_progression(PROGRESSION, {"triad": chord}, root_midi=60)
        with self.assertRaisesRegex(ValueError, "per-note pitch channels/MPE"):
            render_progression(compiled, MidiTrack("Harmony", 2))

    def test_progression_rejects_unbounded_duration(self):
        bad = {**PROGRESSION, "steps": [{"chord_id": "triad", "duration_quarters": 0}]}
        with self.assertRaises(ValueError):
            compile_progression(bad, {"triad": CHORD}, root_midi=60)


if __name__ == "__main__":
    unittest.main()
