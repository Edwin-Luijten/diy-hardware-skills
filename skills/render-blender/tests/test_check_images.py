#!/usr/bin/env python3
"""Regression tests for check_images.py with synthetic PNGs. Stdlib only.
Usage from the plugin root: python3 skills/render-blender/tests/test_check_images.py
"""
import os
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib

SCRIPT = os.path.join(os.path.dirname(__file__), "..", "scripts", "check_images.py")


def chunk(typ, data):
    return struct.pack(">I", len(data)) + typ + data + struct.pack(">I", zlib.crc32(typ + data))


def encode(rows, ft, bpp):
    """Apply PNG filter type ft (0-4) to each row, as an encoder would."""
    out, prev = b"", bytes(len(rows[0]))
    for row in rows:
        f = bytearray()
        for x, v in enumerate(row):
            a = row[x - bpp] if x >= bpp else 0
            b = prev[x]
            c = prev[x - bpp] if x >= bpp else 0
            if ft == 0:
                p = 0
            elif ft == 1:
                p = a
            elif ft == 2:
                p = b
            elif ft == 3:
                p = (a + b) >> 1
            else:
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                p = a if pa <= pb and pa <= pc else (b if pb <= pc else c)
            f.append((v - p) & 255)
        out += bytes([ft]) + bytes(f)
        prev = row
    return out


def png(w, h, pixel, ft=0, ctype=2):
    """pixel(x, y) -> tuple of channel values; ctype 2 = RGB, 0 = grey."""
    chans = {0: 1, 2: 3}[ctype]
    rows = [bytes(v for x in range(w) for v in pixel(x, y)) for y in range(h)]
    ihdr = struct.pack(">IIBBBBB", w, h, 8, ctype, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(encode(rows, ft, chans))) + chunk(b"IEND", b""))


def stripes(x, y):
    v = 255 if (x // 4 + y // 4) % 2 else 20
    return (v, v // 2, 255 - v)


def solid(x, y):
    return (120, 130, 140)


def run(*args, files=None):
    with tempfile.TemporaryDirectory() as d:
        paths = []
        for name, data in (files or {}).items():
            p = os.path.join(d, name)
            with open(p, "wb") as f:
                f.write(data)
            paths.append(p)
        p = subprocess.run([sys.executable, SCRIPT, *args, *paths], capture_output=True, text=True)
    return p.returncode, p.stdout


class CheckImages(unittest.TestCase):
    def test_non_blank_passes_with_every_filter(self):
        for ft in range(5):
            rc, out = run("--size", "32x24", files={"a.png": png(32, 24, stripes, ft)})
            self.assertEqual(rc, 0, f"filter {ft}: {out}")
            self.assertIn("OK", out)

    def test_greyscale_non_blank_passes(self):
        rc, out = run(files={"g.png": png(16, 16, lambda x, y: ((x * 16) % 256,), 4, ctype=0)})
        self.assertEqual(rc, 0, out)

    def test_solid_fails_blank_with_every_filter(self):
        # A broken filter decoder would turn a solid image into noise and pass it.
        for ft in range(5):
            rc, out = run(files={"s.png": png(32, 24, solid, ft)})
            self.assertEqual(rc, 1, f"filter {ft}: {out}")
            self.assertIn("looks blank", out)

    def test_size_mismatch_fails(self):
        rc, out = run("--size", "1600x2400", files={"a.png": png(32, 24, stripes, 1)})
        self.assertEqual(rc, 1, out)
        self.assertIn("size 32x24, want 1600x2400", out)

    def test_missing_file_fails(self):
        rc, out = run("/nonexistent/render.png")
        self.assertEqual(rc, 1, out)
        self.assertIn("missing", out)

    def test_non_png_fails(self):
        rc, out = run(files={"x.png": b"GIF89a not a png"})
        self.assertEqual(rc, 1, out)
        self.assertIn("not a PNG", out)

    def test_truncated_png_fails(self):
        data = png(32, 24, stripes, 4)
        rc, out = run(files={"t.png": data[: len(data) // 2]})
        self.assertEqual(rc, 1, out)
        self.assertIn("FAIL", out)


if __name__ == "__main__":
    unittest.main()
