"""Single-user local server. Reads document bytes in memory."""

from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from pathlib import Path
from sample import sample
from tracing import analyze

HOST = "127.0.0.1:8765"


class Handler(BaseHTTPRequestHandler):
    def reply(self, body, mime="application/json", status=200):
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'self'; img-src data:; style-src 'unsafe-inline'; script-src 'unsafe-inline'; frame-ancestors 'none'; object-src 'none'",
        )
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.headers.get("Host") != HOST or self.path != "/":
            return self.send_error(404)
        self.reply(
            Path(__file__).with_name("index.html").read_bytes(),
            "text/html; charset=utf-8",
        )

    def do_POST(self):
        if (
            self.headers.get("Host") != HOST
            or self.headers.get("Origin") != "http://" + HOST
            or self.headers.get("X-WireAtlas") != "local"
            or self.path not in ("/sample", "/trace")
        ):
            return self.send_error(403)
        try:
            size = int(self.headers.get("Content-Length", 0))
            if not 0 <= size <= 50 * 1024**2:
                return self.send_error(413)
            raw = sample() if self.path == "/sample" else self.rfile.read(size)
            result = json.dumps(analyze(raw)).encode()
        except Exception:
            return self.reply(b"{}", status=422)
        self.reply(result)


if __name__ == "__main__":
    print("Open http://" + HOST, flush=True)
    HTTPServer(("127.0.0.1", 8765), Handler).serve_forever()
