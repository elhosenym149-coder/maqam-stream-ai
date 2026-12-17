import unittest
from maqam_stream.rhythm_source import parse_raw_skeleton, validate_skeleton_grid, compile_reviewed_rhythm

BASE = {
 "schema_version":"1.0","rhythm_id":"cycle","name":"Cycle","name_ar":"دورة",
 "meter":{"numerator":4,"denominator":4},"subdivisions_per_beat":2,
 "strokes":[{"position":0,"sound":"dum","accent":"strong"},
            {"position":2,"sound":"tak","accent":"medium"},
            {"position":4,"sound":"rest","accent":"weak"}],
 "variant_labels":[],"tempo_range_bpm":None,
 "provenance":[{"source_id":"fixture","title":"Fixture","locator":"test:fixture","license":"test"}],
 "confidence":1.0,"review_status":"approved"
}
class RhythmSourceTests(unittest.TestCase):
 def test_unknown_symbols_preserved_without_mapping(self):
  raw="D . Kx\nB"; parsed=parse_raw_skeleton(raw)
  self.assertEqual(parsed.raw,raw)
  self.assertEqual([x.symbol for x in parsed.tokens],list("D.KxB"))
  self.assertEqual([x.source_offset for x in parsed.tokens],[0,2,4,5,7])
  self.assertEqual(parsed.semantic_status,"unresolved")
 def test_invalid_meter_and_subdivision(self):
  skeleton=parse_raw_skeleton("D.K")
  with self.assertRaises(ValueError): validate_skeleton_grid(skeleton,4,3,2)
  with self.assertRaises(ValueError): validate_skeleton_grid(skeleton,4,4,0)
 def test_grid_length_mismatch(self):
  with self.assertRaises(ValueError):
   validate_skeleton_grid(parse_raw_skeleton("D.K"),4,4,2,expected_slots=8)
 def test_approved_pattern_compiles(self):
  events=compile_reviewed_rhythm(BASE)
  self.assertEqual([(e.tick,e.note,e.velocity) for e in events],[(0,36,108),(480,38,82)])
 def test_unreviewed_pattern_blocked(self):
  with self.assertRaisesRegex(ValueError,"not production-approved"):
   compile_reviewed_rhythm({**BASE,"review_status":"unreviewed"})
 def test_duplicate_same_sound_rejected_but_simultaneous_different_sound_allowed(self):
  bad={**BASE,"strokes":[{"position":0,"sound":"dum","accent":"strong"},{"position":0,"sound":"dum","accent":"medium"}]}
  with self.assertRaisesRegex(ValueError,"duplicate rhythm event"): compile_reviewed_rhythm(bad)
  good={**BASE,"strokes":[{"position":0,"sound":"dum","accent":"strong"},{"position":0,"sound":"tak","accent":"medium"}]}
  self.assertEqual(len(compile_reviewed_rhythm(good)),2)
 def test_unknown_sound_requires_explicit_mapping(self):
  record={**BASE,"strokes":[{"position":0,"sound":"other","accent":"strong"}]}
  with self.assertRaisesRegex(ValueError,"no explicit MIDI note mapping"): compile_reviewed_rhythm(record)
 def test_deterministic(self): self.assertEqual(compile_reviewed_rhythm(BASE),compile_reviewed_rhythm(BASE))
if __name__=="__main__": unittest.main()
