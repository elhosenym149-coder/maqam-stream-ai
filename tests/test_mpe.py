import unittest

from maqam_stream.mpe import MPETrack
from maqam_stream.midi import build_midi
from maqam_stream.performance import PerformanceEvent


class MPETrackTests(unittest.TestCase):
    def test_polyphonic_microtonal_events_get_independent_member_channels(self):
        track = MPETrack("Maqam Strings", member_channels=(1, 2, 3), pitch_bend_range_cents=200)
        events = (
            PerformanceEvent("a", 0, 480, 6000, 90),
            PerformanceEvent("b", 0, 480, 6150, 85),
            PerformanceEvent("c", 120, 240, 6300, 80),
        )
        raw_track = track.render_events(events)
        self.assertEqual(len({item.channel for item in track.assignments}), 3)
        self.assertEqual(track.assignments[1].pitch_bend, 8192 + round(-50 / 200 * 8192))
        self.assertTrue(raw_track.startswith(b"MTrk"))
        midi = build_midi([track], 120, 4, 4)
        self.assertTrue(midi.startswith(b"MThd"))
        self.assertEqual(int.from_bytes(midi[10:12], "big"), 2)

    def test_member_channel_reused_after_previous_note_ends(self):
        track = MPETrack("Monophonic", member_channels=(1,))
        track.render_events((
            PerformanceEvent("first", 0, 100, 6000, 90),
            PerformanceEvent("second", 100, 100, 6100, 90),
        ))
        self.assertEqual(track.assignments[0].channel, track.assignments[1].channel)

    def test_member_channel_exhaustion_fails_closed(self):
        track = MPETrack("Too many notes", member_channels=(1,))
        with self.assertRaisesRegex(ValueError, "capacity exceeded"):
            track.render_events((
                PerformanceEvent("a", 0, 300, 6000, 90),
                PerformanceEvent("b", 1, 300, 6200, 90),
            ))

    def test_pitch_bend_range_is_enforced(self):
        track = MPETrack("Narrow bend", member_channels=(1,), pitch_bend_range_cents=25)
        with self.assertRaisesRegex(ValueError, "exceeds configured MPE bend range"):
            track.render_events((PerformanceEvent("x", 0, 120, 6150, 90),))

    def test_invalid_member_channel_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "channels 2..16"):
            MPETrack("Bad", member_channels=(0,))

    def test_upper_zone_uses_channels_adjacent_to_channel_sixteen_master(self):
        track = MPETrack(
            "Bass upper zone", member_channels=(14,), master_channel=15
        )
        track.render_events((PerformanceEvent("bass", 0, 240, 6050, 90),))
        self.assertEqual(track.assignments[0].channel, 14)

    def test_upper_zone_rejects_noncontiguous_member_channels(self):
        with self.assertRaisesRegex(ValueError, "contiguous"):
            MPETrack(
                "Invalid upper zone", member_channels=(13,), master_channel=15
            )

    def test_track_must_be_rendered_before_midi_container_use(self):
        track = MPETrack("Unrendered", member_channels=(1,))
        with self.assertRaisesRegex(RuntimeError, "render_events"):
            track.render()


if __name__ == "__main__":
    unittest.main()
