#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Static delivery server: gzip, ETag/304, staged cache, security headers,
and /api/motion-config so motion parameters are served, not hardcoded.

Usage:
    python3 serve.py --dir <artifact dir> --port 8080
    python3 serve.py --dir <artifact dir> --port 0     # prints BOUND_PORT=<n>
"""

import argparse
import gzip
import hashlib
import json
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

MIME = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "text/javascript; charset=utf-8",
    ".json": "application/json; charset=utf-8",
    ".svg": "image/svg+xml",
    ".md": "text/markdown; charset=utf-8",
}
MOTION_CONFIG = {
    "duration": {"standard": 200, "enter": 320},
    "spring": {"k": 220, "c": 26},
    "version": "1",
}


def make_handler(root):
    root = os.path.abspath(root)

    class Handler(BaseHTTPRequestHandler):
        server_version = "mq"
        sys_version = ""

        def log_message(self, fmt, *args):
            sys.stderr.write("srv %s\n" % (fmt % args))

        def _common(self):
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header(
                "Content-Security-Policy",
                "default-src 'self'; style-src 'self'; script-src 'self'; img-src 'self' data:; base-uri 'none'",
            )

        def _json(self, payload, status=200):
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self._common()
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            parsed = urlparse(self.path)
            if parsed.path == "/api/motion-config":
                query = parse_qs(parsed.query)
                payload = dict(MOTION_CONFIG)
                payload["reduced"] = query.get("reduced", ["0"])[0] in ("1", "true")
                self._json(payload)
                return

            if parsed.path == "/favicon.ico":
                self.send_response(204)
                self.send_header("Cache-Control", "public, max-age=86400")
                self._common()
                self.end_headers()
                return

            target = parsed.path
            if target == "/":
                target = "/index.html"
            full = os.path.normpath(os.path.join(root, target.lstrip("/")))
            if not full.startswith(root) or not os.path.isfile(full):
                self._json({"error": "not found"}, 404)
                return

            with open(full, "rb") as fh:
                data = fh.read()
            etag = '"%s"' % hashlib.sha1(data).hexdigest()[:16]
            immutable = "/assets/" in ("/" + target) or "-h" in os.path.basename(target)
            cache = "public, max-age=31536000, immutable" if immutable else "no-cache"

            if (self.headers.get("If-None-Match") or "").strip() == etag:
                self.send_response(304)
                self.send_header("ETag", etag)
                self.send_header("Cache-Control", cache)
                self.send_header("Vary", "Accept-Encoding")
                self._common()
                self.end_headers()
                return

            accepts = "gzip" in (self.headers.get("Accept-Encoding") or "")
            body = gzip.compress(data, 6) if accepts and len(data) > 512 else data
            self.send_response(200)
            self.send_header("Content-Type", MIME.get(os.path.splitext(full)[1].lower(), "application/octet-stream"))
            self.send_header("Content-Length", str(len(body)))
            self.send_header("ETag", etag)
            self.send_header("Cache-Control", cache)
            self.send_header("Vary", "Accept-Encoding")
            self._common()
            if body is not data:
                self.send_header("Content-Encoding", "gzip")
            self.end_headers()
            self.wfile.write(body)

    return Handler


def make_server(root, port=0):
    return ThreadingHTTPServer(("127.0.0.1", port), make_handler(root))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dir", default=".")
    parser.add_argument("--port", type=int, default=0)
    args = parser.parse_args()
    server = make_server(args.dir, args.port)
    print("BOUND_PORT=%d" % server.server_address[1], flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
