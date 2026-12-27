#!/usr/bin/env python3
"""Regression tests for check_sketch.py. Stdlib only.
Usage from the plugin root: python3 skills/concept-sketcher/tests/test_check_sketch.py
"""
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(__file__)
SCRIPT = os.path.join(HERE, "..", "scripts", "check_sketch.py")
TEMPLATE = os.path.join(HERE, "..", "templates", "blueprint_sketch.svg")
SVG = '<svg xmlns="http://www.w3.org/2000/svg" {attrs}><text>{label}</text><text>{note}</text></svg>'


def run_path(path):
    p = subprocess.run([sys.executable, SCRIPT, path], capture_output=True, text=True)
    return p.returncode, p.stdout


def run(attrs='viewBox="0 0 10 10"', label="SCHEMATIC · NOT TO SCALE", note="PIVOT ASSUMED", raw=None):
    with tempfile.NamedTemporaryFile("w", suffix=".svg", delete=False) as f:
        f.write(raw if raw is not None else SVG.format(attrs=attrs, label=label, note=note))
    try:
        return run_path(f.name)
    finally:
        os.unlink(f.name)


class CheckSketch(unittest.TestCase):
    def test_template_passes(self):
        rc, out = run_path(TEMPLATE)
        self.assertEqual(rc, 0, out)

    def test_minimal_ok(self):
        rc, out = run(label="Schematic - not-to-scale")
        self.assertEqual(rc, 0, out)

    def test_invalid_xml(self):
        rc, out = run(raw="<svg><text>NOT TO SCALE</svg>")
        self.assertEqual(rc, 1)
        self.assertIn("not readable XML", out)

    def test_not_svg_root(self):
        rc, out = run(raw='<html viewBox="0 0 1 1"><text>NOT TO SCALE</text></html>')
        self.assertIn("not <svg>", out)

    def test_missing_viewbox(self):
        rc, out = run(attrs='width="10"')
        self.assertEqual(rc, 1)
        self.assertIn("no viewBox", out)

    def test_missing_not_to_scale(self):
        rc, out = run(label="SCHEMATIC")
        self.assertEqual(rc, 1)
        self.assertIn("NOT TO SCALE", out)

    def test_dimension_callouts_fail(self):
        for note in ("WIDTH 120 mm", "3.5mm gap", "0,8 cm", "2 m cable"):
            rc, out = run(note=note)
            self.assertEqual(rc, 1, f"{note}: {out}")
            self.assertIn("dimension callout", out)

    def test_non_dimensions_ok(self):
        rc, out = run(note="M3 INSERT ASSUMED · ESP32-S3 · 2 VIEWS")
        self.assertEqual(rc, 0, out)


if __name__ == "__main__":
    unittest.main()
