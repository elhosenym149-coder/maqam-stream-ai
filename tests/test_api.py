import json
import tempfile
import threading
import unittest
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError

from maqam_stream.api import create_server
from test_arrangement import PLAN as ARRANGEMENT_PLAN


BRIEF = {
    "schema_version": "0.1",
    "title": "API test",
    "tempo_bpm": 100,
    "meter": {"numerator": 4, "denominator": 4},
    "tonal_center": {"midi_note": 60},
    "maqam": "nahawand",
    "sections": [{"name": "verse", "bars": 1, "energy": 0.5}],
    "roles": ["melody", "bass"],
    "seed": 1
}


class ApiTests(unittest.TestCase):
    def with_server(self, callback):
        with tempfile.TemporaryDirectory() as tmp:
            server = create_server("127.0.0.1", 0, tmp)
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                callback(f"http://127.0.0.1:{server.server_port}")
            finally:
                server.shutdown()
                server.server_close()
                thread.join(timeout=2)

    def test_health_and_generate(self):
        def check(base):
            with urlopen(base + "/health") as response:
                self.assertEqual(json.loads(response.read())["status"], "ok")
            request = Request(
                base + "/v1/generate",
                data=json.dumps(BRIEF).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urlopen(request) as response:
                result = json.loads(response.read())
                self.assertEqual(result["status"], "generated")
                self.assertTrue(Path(result["output"]).exists())
        self.with_server(check)

    def test_invalid_brief_returns_400(self):
        def check(base):
            request = Request(
                base + "/v1/generate",
                data=b'{"tempo_bpm":999}',
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with self.assertRaises(HTTPError) as caught:
                urlopen(request)
            self.assertEqual(caught.exception.code, 400)
        self.with_server(check)

    def test_render_plan_endpoint_generates_four_track_midi(self):
        def check(base):
            request = Request(
                base + "/v1/render-plan",
                data=json.dumps(ARRANGEMENT_PLAN).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urlopen(request) as response:
                result = json.loads(response.read())
                self.assertEqual(result["status"], "generated")
                self.assertEqual(result["tracks"], ["melody", "bass", "harmony", "drums"])
                self.assertTrue(Path(result["output"]).exists())
        self.with_server(check)

    def test_render_plan_endpoint_rejects_invalid_plan(self):
        def check(base):
            request = Request(
                base + "/v1/render-plan",
                data=b'{"schema_version":"0.0"}',
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with self.assertRaises(HTTPError) as caught:
                urlopen(request)
            self.assertEqual(caught.exception.code, 400)
            payload = json.loads(caught.exception.read())
            self.assertEqual(payload["error"], "invalid_arrangement_plan")
        self.with_server(check)

    def test_render_plan_endpoint_blocks_cross_origin(self):
        def check(base):
            request = Request(
                base + "/v1/render-plan",
                data=b'{}',
                headers={"Content-Type": "application/json", "Origin": "http://evil.example"},
                method="POST",
            )
            with self.assertRaises(HTTPError) as caught:
                urlopen(request)
            self.assertEqual(caught.exception.code, 403)
        self.with_server(check)

    def test_cross_origin_request_is_blocked(self):
        def check(base):
            request = Request(
                base + "/v1/generate",
                data=json.dumps(BRIEF).encode("utf-8"),
                headers={"Content-Type": "application/json", "Origin": "http://evil.example"},
                method="POST",
            )
            with self.assertRaises(HTTPError) as caught:
                urlopen(request)
            self.assertEqual(caught.exception.code, 403)
        self.with_server(check)

    def test_non_json_content_type_is_rejected(self):
        def check(base):
            request = Request(
                base + "/v1/generate",
                data=b'{}',
                headers={"Content-Type": "text/plain"},
                method="POST",
            )
            with self.assertRaises(HTTPError) as caught:
                urlopen(request)
            self.assertEqual(caught.exception.code, 415)
        self.with_server(check)


if __name__ == "__main__":
    unittest.main()
