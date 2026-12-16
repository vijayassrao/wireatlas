"""Single-user local server. Reads document bytes in memory."""

from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
import secrets
from urllib.parse import urlsplit
from pathlib import Path
from sample import sample, split_example
from tracing import analyze
from inventory import inventory

HOST = "127.0.0.1:8765"
PREVIEW = os.getenv("WIREATLAS_PREVIEW", "").rstrip("/")
if PREVIEW and (
    not PREVIEW.startswith("https://") or not PREVIEW.endswith(".chatgpt.site")
):
    raise ValueError("Use the authenticated Cloud preview origin")
KEY = secrets.token_hex(24) if PREVIEW else "local"


def render_index():
    root = Path(__file__).parent
    guide = (root / "docs" / "GUIDE.md").read_text(encoding="utf-8")
    encoded = json.dumps(guide).replace("<", r"\u003c")
    return (
        (root / "index.html")
        .read_text(encoding="utf-8")
        .replace("__REQUEST_KEY__", KEY)
        .replace('"__GUIDE_TEXT__"', encoded)
        .encode()
    )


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
        if self.path == "/split.pdf":
            return self.reply(split_example(), "application/pdf")
        if (not PREVIEW and self.headers.get("Host") != HOST) or urlsplit(
            self.path
        ).path != "/":
            return self.send_error(404)
        self.reply(
            render_index(),
            "text/html; charset=utf-8",
        )

    def do_POST(self):
        if (
            (not PREVIEW and self.headers.get("Host") != HOST)
            or self.headers.get("Origin") != (PREVIEW or "http://" + HOST)
            or self.headers.get("X-WireAtlas") != KEY
            or self.path not in ("/sample", "/trace", "/venn", "/inventory")
        ):
            return self.send_error(403)
        try:
            size = int(self.headers.get("Content-Length", 0))
            if not 0 <= size <= 50 * 1024**2:
                return self.send_error(413)
            raw = sample() if self.path == "/sample" else self.rfile.read(size)
            if self.path != "/sample" and not raw.startswith(
                (b"%PDF-", b"\x89PNG", b"\xff\xd8", b"II*\0", b"MM\0*")
            ):
                return self.reply(b"{}", status=415)
            if self.path == "/inventory":
                return self.reply(json.dumps(inventory(raw)).encode())
            selection = json.loads(self.headers.get("X-Pages", "null"))
            result = json.dumps(
                analyze(raw, venn=self.path == "/venn", selected=selection)
            ).encode()
        except Exception:
            return self.reply(b"{}", status=422)
        self.reply(result)


if __name__ == "__main__":
    print("Open", PREVIEW or "http://" + HOST, flush=True)
    address = ("0.0.0.0", 3000) if PREVIEW else ("127.0.0.1", 8765)
    HTTPServer(address, Handler).serve_forever()
