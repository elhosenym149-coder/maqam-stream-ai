"""Loopback-first HTTP API for integration with a future UI or DAW bridge."""
from __future__ import annotations

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
from uuid import uuid4

from .brief import parse_brief
from .generator import generate_arrangement
from .arrangement import compile_arrangement_plan


MAX_REQUEST_BYTES = 1_000_000


def create_server(host: str = "127.0.0.1", port: int = 8765, output_dir: str | Path = "output") -> ThreadingHTTPServer:
    destination = Path(output_dir).resolve()
    destination.mkdir(parents=True, exist_ok=True)

    class Handler(BaseHTTPRequestHandler):
        server_version = "MAQAMStream/0.1"

        def _send(self, status: int, payload: dict) -> None:
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def _origin_is_local(self) -> bool:
            origin = self.headers.get("Origin")
            if not origin:
                return True
            expected = f"http://127.0.0.1:{self.server.server_port}"
            return origin == expected

        def do_GET(self) -> None:
            if self.path == "/health":
                self._send(200, {"status": "ok", "service": "maqam-stream-ai", "version": "0.1.0"})
            else:
                self._send(404, {"error": "not_found"})

        def do_POST(self) -> None:
            if self.path not in {"/v1/generate", "/v1/render-plan"}:
                self._send(404, {"error": "not_found"})
                return
            if not self._origin_is_local():
                self._send(403, {"error": "cross_origin_request_blocked"})
                return
            if self.headers.get_content_type() != "application/json":
                self._send(415, {"error": "content_type_must_be_application_json"})
                return
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if length <= 0 or length > MAX_REQUEST_BYTES:
                    self._send(413, {"error": "request_size_invalid", "max_bytes": MAX_REQUEST_BYTES})
                    return
                data = json.loads(self.rfile.read(length).decode("utf-8"))
                output = destination / f"arrangement_{uuid4().hex[:12]}.mid"
                if self.path == "/v1/generate":
                    brief = parse_brief(data)
                    result = generate_arrangement(brief, str(output))
                    error_code = "invalid_brief"
                else:
                    result = compile_arrangement_plan(data, str(output))
                    error_code = "invalid_arrangement_plan"
                result["output"] = str(output)
                self._send(200, result)
            except (UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
                error_code = "invalid_arrangement_plan" if self.path == "/v1/render-plan" else "invalid_brief"
                self._send(400, {"error": error_code, "message": str(exc)})
            except Exception as exc:
                self._send(500, {"error": "generation_failed", "message": str(exc)})

        def log_message(self, fmt: str, *args) -> None:
            return

    return ThreadingHTTPServer((host, port), Handler)


def serve(host: str = "127.0.0.1", port: int = 8765, output_dir: str | Path = "output") -> None:
    if host not in {"127.0.0.1", "localhost"}:
        raise ValueError("The default service is loopback-only. External binding requires an explicit security design.")
    server = create_server(host, port, output_dir)
    print(f"MAQAM Stream AI API listening at http://{host}:{server.server_port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
