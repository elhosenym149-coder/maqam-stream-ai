from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path

ROOT = Path(__file__).resolve().parent / "web"

class SoundLabHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def end_headers(self):
        self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def log_message(self, fmt, *args):
        # Keep the background local server quiet.
        return

if __name__ == "__main__":
    if not ROOT.is_dir():
        raise SystemExit(f"Sound Lab web files are missing: {ROOT}")
    server = ThreadingHTTPServer(("127.0.0.1", 4173), SoundLabHandler)
    server.serve_forever()
