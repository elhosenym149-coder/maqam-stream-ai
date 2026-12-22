import unittest

from maqam_stream.midi import MidiTrack, _vlq, build_midi


class MidiValidationTests(unittest.TestCase):
    def test_valid_track_and_container_render(self):
        track = MidiTrack("Lead", 0)
        track.configure_pitch_bend_range(2, 50)
        track.note(0, 120, 60, 90)
        track.pitch_bend(0, 8192)
        data = build_midi([track], 120, 4, 4)
        self.assertEqual(data[:4], b"MThd")
        self.assertEqual(data[8:10], b"\x00\x01")
        self.assertEqual(int.from_bytes(data[10:12], "big"), 2)

    def test_rejects_invalid_track_channel(self):
        for channel in (-1, 16, True, 1.5):
            with self.subTest(channel=channel), self.assertRaises(ValueError):
                MidiTrack("Lead", channel)

    def test_rejects_empty_track_name(self):
        with self.assertRaisesRegex(ValueError, "track name"):
            MidiTrack("  ", 0)

    def test_rejects_negative_or_non_integer_event_tick(self):
        track = MidiTrack("Lead", 0)
        for tick in (-1, 1.5, True):
            with self.subTest(tick=tick), self.assertRaises(ValueError):
                track.add(tick, b"\x90\x3c\x40")

    def test_rejects_invalid_note_instead_of_clamping(self):
        track = MidiTrack("Lead", 0)
        invalid = (
            (-1, 60, 90), (128, 60, 90), (60, 0, 90),
            (60, 128, 90), (60, 60, 0), (60, 60, 128),
        )
        for note, duration, velocity in invalid:
            with self.subTest(note=note, duration=duration, velocity=velocity):
                with self.assertRaises(ValueError):
                    track.note(0, duration, note, velocity)

    def test_rejects_invalid_pitch_bend_and_control_values(self):
        track = MidiTrack("Lead", 0)
        for bend in (-1, 16384, 1.5):
            with self.subTest(bend=bend), self.assertRaises(ValueError):
                track.pitch_bend(0, bend)
        for controller, value in ((-1, 0), (128, 0), (1, -1), (1, 128)):
            with self.subTest(controller=controller, value=value), self.assertRaises(ValueError):
                track.control_change(0, controller, value)

    def test_rejects_invalid_pitch_bend_range(self):
        track = MidiTrack("Lead", 0)
        with self.assertRaises(ValueError):
            track.configure_pitch_bend_range(2, 100)
        with self.assertRaises(ValueError):
            track.configure_pitch_bend_range(-1, 0)

    def test_container_rejects_invalid_tempo_meter_and_ppq(self):
        track = MidiTrack("Lead", 0)
        cases = (
            (0, 4, 4, 480), (1001, 4, 4, 480),
            (120, 0, 4, 480), (120, 4, 3, 480),
            (120, 4, 64, 480), (120, 4, 4, 0),
            (120, 4, 4, 32768),
        )
        for args in cases:
            with self.subTest(args=args), self.assertRaises(ValueError):
                build_midi([track], *args)

    def test_container_requires_instrument_track(self):
        with self.assertRaisesRegex(ValueError, "at least one"):
            build_midi([], 120, 4, 4)

    def test_vlq_bounds_are_enforced(self):
        self.assertEqual(_vlq(0), b"\x00")
        self.assertEqual(_vlq(127), b"\x7f")
        self.assertEqual(_vlq(128), b"\x81\x00")
        with self.assertRaises(ValueError):
            _vlq(0x10000000)
        with self.assertRaises(ValueError):
            _vlq(-1)


if __name__ == "__main__":
    unittest.main()
