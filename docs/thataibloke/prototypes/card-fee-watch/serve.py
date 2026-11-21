#!/usr/bin/env python3
"""Local static server for the private prototype. Does not deploy anything."""
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
import json
import os
import sys
import threading

ROOT = os.path.dirname(os.path.abspath(__file__))
_visits = {"n": 0}
_lock = threading.Lock()


class Handler(SimpleHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=ROOT, **kwargs)

    def end_headers(self):
        self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def guess_type(self, path):
        if str(path).endswith(".webmanifest"):
            return "application/manifest+json"
        return super().guess_type(path)

    def _visit_path(self):
        return self.path.split("?", 1)[0].rstrip("/") == "/api/visit"

    def _discard_body(self):
        length = int(self.headers.get("Content-Length") or 0)
        if length:
            self.rfile.read(length)

    def _json(self, status, obj):
        body = json.dumps(obj).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Connection", "close")
        self.close_connection = True
        self.end_headers()
        self.wfile.write(body)
        self.wfile.flush()

    def do_OPTIONS(self):
        if self._visit_path():
            self.send_response(204)
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            return
        self.send_error(404)

    def do_POST(self):
        if self._visit_path():
            self._discard_body()
            with _lock:
                _visits["n"] += 1
            self._json(200, {"ok": True})
            return
        self.send_error(404)

    def do_GET(self):
        if self._visit_path():
            with _lock:
                n = _visits["n"]
            self._json(200, {"visits": n, "started": None})
            return
        return super().do_GET()


def main():
    host = "127.0.0.1"
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
    httpd = ThreadingHTTPServer((host, port), Handler)
    print(f"Serving {ROOT} at http://{host}:{port}/", flush=True)
    httpd.serve_forever()


if __name__ == "__main__":
    main()
