#!/usr/bin/env python3
"""Regression tests for fetch_ref.py against a local HTTP server. Stdlib only.
Usage from the plugin root: python3 skills/research-refs/tests/test_fetch_ref.py
"""
import http.server
import os
import subprocess
import sys
import tempfile
import threading
import unittest

SCRIPT = os.path.join(os.path.dirname(__file__), "..", "scripts", "fetch_ref.py")
FILES = {"/a.pdf": (b"%PDF-1.4 test", "application/pdf"),
         "/b.pdf": (b"%PDF-1.4 second", "application/pdf"),
         "/login": (b"<html>login</html>", "text/html; charset=utf-8"),
         "/empty.pdf": (b"", "application/pdf")}


class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        body, ctype = FILES.get(self.path, (b"", "text/plain"))
        self.send_response(200 if self.path in FILES else 404)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *_):
        pass


class FetchRef(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = http.server.HTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        cls.base = f"http://127.0.0.1:{cls.srv.server_address[1]}"

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def fetch(self, path, dest="reference/datasheets/x.pdf"):
        return subprocess.run([sys.executable, SCRIPT, self.base + path, dest],
                              cwd=self.tmp.name, capture_output=True, text=True)

    def sources(self):
        with open(os.path.join(self.tmp.name, "reference/sources.md")) as f:
            return f.read()

    def test_download_logged(self):
        p = self.fetch("/a.pdf")
        self.assertEqual(p.returncode, 0, p.stderr)
        with open(os.path.join(self.tmp.name, "reference/datasheets/x.pdf"), "rb") as f:
            self.assertEqual(f.read(), FILES["/a.pdf"][0])
        self.assertIn("| reference/datasheets/x.pdf | " + self.base + "/a.pdf |", self.sources())

    def test_html_rejected(self):
        p = self.fetch("/login")
        self.assertEqual(p.returncode, 1)
        self.assertIn("returned HTML", p.stderr)

    def test_empty_rejected(self):
        p = self.fetch("/empty.pdf")
        self.assertEqual(p.returncode, 1)
        self.assertIn("0 bytes", p.stderr)
        self.assertFalse(os.path.exists(os.path.join(self.tmp.name, "reference/datasheets/x.pdf")))

    def test_refetch_replaces_row(self):
        self.fetch("/a.pdf")
        self.fetch("/b.pdf", "reference/datasheets/other.pdf")
        p = self.fetch("/b.pdf")
        self.assertEqual(p.returncode, 0, p.stderr)
        text = self.sources()
        self.assertEqual(text.count("| reference/datasheets/x.pdf |"), 1, text)
        self.assertIn("| reference/datasheets/x.pdf | " + self.base + "/b.pdf |", text)
        self.assertIn("| reference/datasheets/other.pdf |", text)


if __name__ == "__main__":
    unittest.main()
