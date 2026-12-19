import unittest

from maqam_stream.intent import parse_intent_payload, select_intent_candidate
from maqam_stream.orchestration import SourceChoice, SourceMap, source_map_to_dict


def payload():
    source_map = SourceMap(defaults={"drums": (SourceChoice("pop"),)})
    return {
        "title": "Test song",
        "roles": ["drums"],
        "sections": ["verse"],
        "seed": 9,
        "knowledge_version": "fixture-v1",
        "constraints": {"hard": {"no_samples": True}, "soft": {"energy": "warm"}, "strictness": 0.7},
        "candidates": [
            {
                "candidate_id": "candidate-a",
                "styles": ["pop"],
                "source_map": source_map_to_dict(source_map),
                "confidence": 0.8,
                "explanation": "Keeps the rhythm source close to the requested style.",
            }
        ],
        "open_questions": ["Should the chorus switch meter?"],
    }


class StructuredIntentTests(unittest.TestCase):
    def test_parse_one_candidate_and_preserve_constraints(self):
        result = parse_intent_payload(payload())
        self.assertEqual(len(result.candidates), 1)
        candidate = result.candidates[0]
        self.assertEqual(candidate.brief.title, "Test song")
        self.assertEqual(candidate.brief.constraints.strictness, 0.7)
        self.assertEqual(candidate.source_map.defaults["drums"][0].style_id, "pop")
        self.assertEqual(result.open_questions, ("Should the chorus switch meter?",))

    def test_extended_intent_fields_and_candidate_style_weights_are_preserved(self):
        value = payload()
        value["mood"] = ["warm", "cinematic"]
        value["tempo_preference"] = [92, 108]
        value["tonic"] = "D"
        value["maqam"] = "rast"
        value["vocal"] = {"enabled": True, "register": "alto"}
        value["lyrics"] = {"language": "ar"}
        value["references"] = ["ref:demo"]
        value["arrangement_strictness"] = 0.85
        value["candidates"][0]["style_weights"] = {"pop": 1.0}
        result = parse_intent_payload(value)
        brief = result.candidates[0].brief
        self.assertEqual(brief.mood, ("warm", "cinematic"))
        self.assertEqual(brief.tempo_preference, (92.0, 108.0))
        self.assertEqual(brief.tonic, "D")
        self.assertEqual(brief.maqam, "rast")
        self.assertEqual(brief.style_weights["pop"], 1.0)
        self.assertEqual(brief.arrangement_strictness, 0.85)

    def test_unknown_constraint_field_is_rejected(self):
        value = payload()
        value["constraints"]["guess"] = True
        with self.assertRaisesRegex(ValueError, "unknown intent constraint fields"):
            parse_intent_payload(value)

    def test_candidate_selection_is_explicit(self):
        result = parse_intent_payload(payload())
        self.assertEqual(select_intent_candidate(result, "candidate-a"), result.candidates[0])
        with self.assertRaisesRegex(KeyError, "unknown intent candidate"):
            select_intent_candidate(result, "missing")

    def test_parser_rejects_unknown_top_level_fields(self):
        value = payload()
        value["guess"] = "not allowed"
        with self.assertRaisesRegex(ValueError, "unknown intent payload fields"):
            parse_intent_payload(value)

    def test_parser_rejects_missing_or_too_many_candidates(self):
        value = payload()
        value["candidates"] = []
        with self.assertRaisesRegex(ValueError, "between one and four"):
            parse_intent_payload(value)
        value["candidates"] = [payload()["candidates"][0]] * 5
        with self.assertRaisesRegex(ValueError, "between one and four"):
            parse_intent_payload(value)

    def test_candidate_style_list_must_cover_source_map_styles(self):
        value = payload()
        value["candidates"][0]["styles"] = ["jazz"]
        with self.assertRaisesRegex(ValueError, "styles absent"):
            parse_intent_payload(value)

    def test_candidate_confidence_and_explanation_are_required(self):
        value = payload()
        value["candidates"][0]["confidence"] = True
        with self.assertRaisesRegex(ValueError, "confidence"):
            parse_intent_payload(value)
        value = payload()
        value["candidates"][0]["explanation"] = ""
        with self.assertRaisesRegex(ValueError, "requires an explanation"):
            parse_intent_payload(value)

    def test_duplicate_candidate_ids_rejected(self):
        value = payload()
        value["candidates"].append(dict(value["candidates"][0]))
        with self.assertRaisesRegex(ValueError, "unique"):
            parse_intent_payload(value)

    def test_open_questions_must_be_nonempty_strings(self):
        value = payload()
        value["open_questions"] = [""]
        with self.assertRaisesRegex(ValueError, "open_questions"):
            parse_intent_payload(value)


if __name__ == "__main__":
    unittest.main()
