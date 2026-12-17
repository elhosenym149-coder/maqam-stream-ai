import random
import unittest

from maqam_stream.melody import build_section_phrases


class PhraseBuilderTests(unittest.TestCase):
    def build(self, seed=17, **overrides):
        args = dict(start_tick=0, bars=4, bar_ticks=1920, beat_ticks=480,
                    degree_count=7, energy=0.6, rng=random.Random(seed))
        args.update(overrides)
        return build_section_phrases(**args)

    def test_phrase_generation_is_deterministic(self):
        self.assertEqual(self.build(), self.build())

    def test_final_note_returns_to_tonic(self):
        notes = self.build()
        self.assertEqual(notes[-1].degree, 0)

    def test_all_degrees_are_in_range(self):
        notes = self.build(degree_count=5)
        self.assertTrue(all(0 <= note.degree < 5 for note in notes))

    def test_higher_energy_can_add_subdivisions(self):
        low = self.build(energy=0.2)
        high = self.build(energy=0.95)
        self.assertGreaterEqual(len(high), len(low))

    def test_invalid_inputs_rejected(self):
        with self.assertRaises(ValueError):
            self.build(bars=0)
        with self.assertRaises(ValueError):
            self.build(degree_count=2)


if __name__ == "__main__":
    unittest.main()
