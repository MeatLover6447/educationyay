#!/usr/bin/env python3
"""Serve the Neverhood web port from this folder.

The folder is a normal web root: index.html and every game file are
served as-is. The two game files that exceed 100 MB (c.blb, t.blb) do
not exist as whole files - they are stored as 90 MB chunks
(c.blb.000, c.blb.001, ...) and stitched back together on the fly
while serving, so no single file in the folder is over 100 MB.

Usage:  python server.py [port]     (default port: 8000)
"""
import os
import sys
import webbrowser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))

# URL path -> (chunk files in order, size the stitched file must have)
STITCHED = {
    "/data/games/neverhood/c.blb": (
        ["data/games/neverhood/c.blb.000",
         "data/games/neverhood/c.blb.001",
         "data/games/neverhood/c.blb.002"],
        241856188,
    ),
    "/data/games/neverhood/t.blb": (
        ["data/games/neverhood/t.blb.000",
         "data/games/neverhood/t.blb.001",
         "data/games/neverhood/t.blb.002"],
        228979468,
    ),
}


class ConcatReader:
    """File-like object that reads sequentially across several files."""

    def __init__(self, paths):
        self._files = [open(p, "rb") for p in paths]
        self._idx = 0

    def read(self, n=-1):
        if n is None or n < 0:
            n = 1 << 30
        out = []
        remaining = n
        while remaining > 0 and self._idx < len(self._files):
            block = self._files[self._idx].read(remaining)
            if not block:
                self._idx += 1
                continue
            out.append(block)
            remaining -= len(block)
        return b"".join(out)

    def close(self):
        for f in self._files:
            try:
                f.close()
            except Exception:
                pass


def validate():
    """Fail fast if any chunk file is missing or has the wrong size."""
    problems = []
    for url, (rel_paths, expected) in STITCHED.items():
        total = 0
        for rel in rel_paths:
            full = os.path.join(HERE, rel)
            if not os.path.exists(full):
                problems.append(rel + " (missing)")
            else:
                total += os.path.getsize(full)
        if total and total != expected:
            problems.append("%s stitches to %d bytes, expected %d"
                            % (url, total, expected))
    for required in ("index.html", "scummvm.js", "scummvm.wasm",
                     "data/games/neverhood/index.json"):
        if not os.path.exists(os.path.join(HERE, required)):
            problems.append(required + " (missing)")
    if problems:
        raise SystemExit(
            "ERROR: the game folder is incomplete:\n  " +
            "\n  ".join(problems) +
            "\n\nKeep the whole folder together - do not move files out of it."
        )


class Handler(SimpleHTTPRequestHandler):
    def send_head(self):
        url = self.path.split("?", 1)[0].split("#", 1)[0]
        if url in STITCHED:
            return self._send_stitched(url)
        return super().send_head()

    def _send_stitched(self, url):
        rel_paths, expected = STITCHED[url]
        full = [os.path.join(HERE, rel) for rel in rel_paths]
        missing = [rel for rel, path in zip(rel_paths, full)
                   if not os.path.exists(path)]
        if missing:
            self.send_error(404, "Missing pieces: " + ", ".join(missing))
            return None
        size = sum(os.path.getsize(path) for path in full)
        if size != expected:
            self.send_error(500, "Stitched size %d, expected %d"
                            % (size, expected))
            return None

        etag = '"%s"' % "-".join(
            "%d-%d" % (os.path.getsize(p), int(os.path.getmtime(p)))
            for p in full)
        if self.headers.get("If-None-Match") == etag:
            self.send_response(304)
            self.send_header("ETag", etag)
            self.end_headers()
            return None

        self.send_response(200)
        self.send_header("Content-Type", "application/octet-stream")
        self.send_header("Content-Length", str(size))
        self.send_header("ETag", etag)
        self.send_header("Cache-Control", "public, max-age=3600")
        self.end_headers()
        return ConcatReader(full)


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    validate()

    def handler(*args):
        return Handler(*args, directory=HERE)

    try:
        httpd = ThreadingHTTPServer(("", port), handler)
    except OSError as exc:
        print("ERROR: cannot open port %d (%s)." % (port, exc))
        print("If the game server is already running, use that window.")
        return 1

    url = "http://localhost:%d/" % port
    print("Serving the Neverhood from this folder.")
    print("The two oversized game files are stitched from 90 MB chunks.")
    print("Open %s in your browser (opening it now)." % url)
    print("Close this window to stop the server.")
    try:
        webbrowser.open(url)
    except Exception:
        pass
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
    finally:
        httpd.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
