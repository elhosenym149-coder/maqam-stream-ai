import json
import tempfile
import threading
import unittest
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError

from maqam_stream.api import create_server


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
    def test_health_and_generate(self):
        with tempfile.TemporaryDirectory() as tmp:
            server = create_server("127.0.0.1", 0, tmp)
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            base = f"http://127.0.0.1:{server.server_port}"
            try:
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
            finally:
                server.shutdown()
                server.server_close()
                thread.join(timeout=2)

    def test_invalid_brief_returns_400(self):
        with tempfile.TemporaryDirectory() as tmp:
            server = create_server("127.0.0.1", 0, tmp)
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            base = f"http://127.0.0.1:{server.server_port}"
            try:
                request = Request(
                    base + "/v1/generate",
                    data=b'{"tempo_bpm":999}',
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                with self.assertRaises(HTTPError) as caught:
                    urlopen(request)
                self.assertEqual(caught.exception.code, 400)
            finally:
                server.shutdown()
                server.server_close()
                thread.join(timeout=2)


if __name__ == "__main__":
    unittest.main()
