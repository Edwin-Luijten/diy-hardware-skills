#!/usr/bin/env python3
"""Regression tests for check_pins.py. Stdlib only.
Usage from the plugin root: python3 skills/ee-esp32/tests/test_check_pins.py
"""
import os
import subprocess
import sys
import tempfile
import unittest

SCRIPT = os.path.join(os.path.dirname(__file__), "..", "scripts", "check_pins.py")
HDR = ("MCU family: esp32\nWi-Fi used: yes\n\n"
       "| Signal | GPIO | Direction | Peripheral / net | Notes | Tag |\n|---|---|---|---|---|---|\n")


def run(rows, header=HDR):
    with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False) as f:
        f.write(header + rows)
    try:
        p = subprocess.run([sys.executable, SCRIPT, f.name], capture_output=True, text=True)
    finally:
        os.unlink(f.name)
    return p.returncode, p.stdout


class CheckPins(unittest.TestCase):
    def test_clean_row_passes(self):
        rc, out = run("| I2C SDA | GPIO21 | io | BME280 | shared: I2C bus | ASSUMED |\n")
        self.assertEqual(rc, 0, out)

    def test_missing_tag_fails(self):
        rc, out = run("| LED | GPIO21 | out | LED1 | | |\n")
        self.assertEqual(rc, 1)
        self.assertIn("missing tag", out)

    def test_unknown_tag_fails(self):
        rc, out = run("| LED | GPIO21 | out | LED1 | | GUESS |\n")
        self.assertEqual(rc, 1)
        self.assertIn("unknown tag", out)

    def test_no_tag_column_fails(self):
        hdr = "MCU family: esp32\n\n| Signal | GPIO | Direction |\n|---|---|---|\n"
        rc, out = run("| LED | GPIO21 | out |\n", header=hdr)
        self.assertEqual(rc, 1)
        self.assertIn("no Tag column", out)

    def test_malformed_gpio_fails(self):
        for cell in ("GPIO21/22", "TBD", "", "D4"):
            rc, out = run(f"| LED | {cell} | out | LED1 | | ASSUMED |\n")
            self.assertEqual(rc, 1, f"{cell!r}: {out}")
            self.assertIn("is not one pin", out)

    def test_power_rows_skipped(self):
        rows = ("| Ground | GND | power | | | VERIFIED |\n"
                "| Supply | 3V3 | power | | | VERIFIED |\n"
                "| 5 V in | - | power | USB | | VERIFIED |\n")
        rc, out = run(rows)
        self.assertEqual(rc, 0, out)

    def test_adc2_found_via_peripheral_column(self):
        rc, out = run("| Pot | GPIO25 | in | ADC2_CH8 potentiometer | | ASSUMED |\n")
        self.assertEqual(rc, 1)
        self.assertIn("ADC2 pin can't be read while Wi-Fi", out)

    def test_adc1_pin_ok(self):
        rc, out = run("| Pot | GPIO34 | in | ADC1_CH6 potentiometer | | ASSUMED |\n")
        self.assertEqual(rc, 0, out)


if __name__ == "__main__":
    unittest.main()
