import unittest
from pathlib import Path

import yaml


class EngineArchitectureSourceTests(unittest.TestCase):
    def test_v02_source_document_is_preserved_and_marked_design_only(self):
        path = Path(__file__).resolve().parents[1] / "knowledge/source/engine-architecture-v0.2.yaml"
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        self.assertEqual(data["version"], 0.2)
        self.assertEqual(data["status"], "design_only")
        self.assertIn("pipeline", data)
        self.assertIn("master_clock", data)
        self.assertIn("state_model", data)
        self.assertIn("remix_ops", data)

    def test_pipeline_contains_the_architecture_stage_sequence(self):
        path = Path(__file__).resolve().parents[1] / "knowledge/source/engine-architecture-v0.2.yaml"
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        expected = {
            "m1_intent_parser",
            "m2_blend_resolver",
            "m3_structure_planner",
            "m4_tonal_planner",
            "m5_harmony_engine",
            "m6_rhythm_engine",
            "m7_melody_engine",
            "m8_arranger",
            "m9_performance_engine",
            "m10_humanizer",
            "m11_production_engine",
            "m12_renderer",
        }
        self.assertTrue(expected.issubset({stage["id"] for stage in data["pipeline"]}))


if __name__ == "__main__":
    unittest.main()
