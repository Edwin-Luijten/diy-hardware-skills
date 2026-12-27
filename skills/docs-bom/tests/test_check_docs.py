#!/usr/bin/env python3
"""Regression tests for check_docs.py. Stdlib only.
Usage from the plugin root: python3 skills/docs-bom/tests/test_check_docs.py
"""
import os
import subprocess
import sys
import tempfile
import unittest

SCRIPT = os.path.join(os.path.dirname(__file__), "..", "scripts", "check_docs.py")
README_OK = "# Box\n\n## Print Settings\n| Part | Layer | Status |\n|---|---|---|\n| Lid | 0.2 | tested |\n"
BOM_HDR = "| Code | Item | Qty | Source | Checked | Price | Tag |\n|---|---|---|---|---|---|---|\n"


def run(readme=README_OK, bom=BOM_HDR + "| E1 | ESP32 | 1 | Search: ESP32 DevKit | | | ASSUMED |\n", files=()):
    with tempfile.TemporaryDirectory() as d:
        for name, text in (("README.md", readme), ("BOM.md", bom)):
            with open(os.path.join(d, name), "w") as f:
                f.write(text)
        for name in files:
            open(os.path.join(d, name), "w").close()
        p = subprocess.run([sys.executable, SCRIPT], cwd=d, capture_output=True, text=True)
    return p.returncode, p.stdout


class CheckDocs(unittest.TestCase):
    def test_clean_docs_pass(self):
        rc, out = run()
        self.assertEqual(rc, 0, out)

    def test_trailing_print_settings_validated(self):
        rc, out = run(readme=README_OK.replace("tested", "maybe"))
        self.assertEqual(rc, 1, out)
        self.assertIn("needs Status tested|suggested", out)

    def test_missing_local_link_fails(self):
        readme = README_OK + "\n![Hero](render/hero.png) [BOM](BOM.md) [ok](exists.md)\n"
        rc, out = run(readme=readme, files=("exists.md",))
        self.assertEqual(rc, 1, out)
        self.assertIn("link target missing: render/hero.png", out)
        self.assertNotIn("exists.md", out)

    def test_bom_row_checks(self):
        cases = {
            "| E1 | X | 1 | AliExpress | | | ASSUMED |": "no verified URL",
            "| E1 | X | 1 | https://example.com/x | | | VERIFIED |": "without a YYYY-MM-DD",
            "| E1 | X | 1 | Search: x | | | VERIFIED |": "VERIFIED needs an opened URL",
            "| E1 | X | 1 | Search: x | | €3 | ASSUMED |": "price without the date",
            "| E1 | X | 1 | Search: x | | | MAYBE |": "not one of",
        }
        for row, msg in cases.items():
            rc, out = run(bom=BOM_HDR + row + "\n")
            self.assertEqual(rc, 1, f"{row}: {out}")
            self.assertIn(msg, out)

    def test_dated_url_and_price_pass(self):
        rc, out = run(bom=BOM_HDR + "| E1 | X | 1 | https://example.com/x | 2026-12-27 | €3 (2026-12-27) | VERIFIED |\n")
        self.assertEqual(rc, 0, out)


if __name__ == "__main__":
    unittest.main()
