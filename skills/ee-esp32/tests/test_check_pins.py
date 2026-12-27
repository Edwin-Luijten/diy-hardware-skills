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

    def test_chip_name_variants_apply_rules(self):
        for name in ("ESP32-S3", "esp32_s3", "ESP32 S3"):
            hdr = HDR.replace("esp32", name, 1)
            rc, out = run("| X | GPIO26 | out | flash | | ASSUMED |\n", header=hdr)
            self.assertEqual(rc, 1, f"{name}: {out}")
            self.assertIn("SPI flash", out)
            self.assertIn("chip=esp32s3", out)
        rc, out = run("| X | GPIO12 | out | | | ASSUMED |\n", header=HDR.replace("esp32", "ESP32-C3", 1))
        self.assertIn("SPI flash", out)

    def test_nonexistent_gpio_fails(self):
        for chip, g in (("esp32", 20), ("esp32", 24), ("esp32", 30), ("ESP32-S3", 22), ("ESP32-S3", 25)):
            rc, out = run(f"| X | GPIO{g} | out | | | ASSUMED |\n", header=HDR.replace("esp32", chip, 1))
            self.assertEqual(rc, 1, f"{chip} GPIO{g}: {out}")
            self.assertIn(f"has no GPIO{g}", out)
        rc, out = run("| X | GPIO21 | out | | | ASSUMED |\n", header=HDR.replace("esp32", "ESP32-S3", 1))
        self.assertEqual(rc, 0, out)

    def test_input_only_output_or_bidirectional_fails(self):
        for d in ("out", "output", "io", "I/O", "in/out", "bidir", "bidirectional", "inout"):
            rc, out = run(f"| X | GPIO35 | {d} | | | ASSUMED |\n")
            self.assertEqual(rc, 1, f"{d}: {out}")
            self.assertIn("input-only", out)

    def test_other_mcu_pin_names(self):
        for chip in ("stm32", "nrf52", "rp2040", "other"):
            hdr = HDR.replace("esp32", chip, 1)
            rows = "".join(f"| S{i} | {p} | out | | | ASSUMED |\n" for i, p in
                           enumerate(("PA5", "pb12", "PD2", "P0.04", "P1_02", "GP5", "GPIO6", "IO7", "8")))
            rc, out = run(rows, header=hdr)
            self.assertEqual(rc, 0, f"{chip}: {out}")
            self.assertIn("reference/datasheets/", out)

    def test_other_mcu_duplicates_case_insensitive(self):
        hdr = HDR.replace("esp32", "stm32", 1)
        for a, b in (("PA5", "pa5"), ("P0.04", "P0_4"), ("GP5", "GPIO5")):
            rc, out = run(f"| LED | {a} | out | | | ASSUMED |\n| BTN | {b} | in | | | ASSUMED |\n", header=hdr)
            self.assertEqual(rc, 1, f"{a}/{b}: {out}")
            self.assertIn("also assigned to LED", out)

    def test_other_mcu_rejects_multi_pin_and_prose(self):
        hdr = HDR.replace("esp32", "nrf52", 1)
        for cell in ("PA5/PA6", "PA5, PA6", "pin 5 maybe", "D4", "PA"):
            rc, out = run(f"| LED | {cell} | out | | | ASSUMED |\n", header=hdr)
            self.assertEqual(rc, 1, f"{cell!r}: {out}")
            self.assertIn("is not one pin", out)

    def test_other_mcu_still_needs_tags(self):
        rc, out = run("| LED | PA5 | out | | |\n", header=HDR.replace("esp32", "stm32", 1))
        self.assertEqual(rc, 1)
        self.assertIn("missing tag", out)

    def test_esp32_rejects_port_names(self):
        rc, out = run("| LED | PA5 | out | | | ASSUMED |\n")
        self.assertEqual(rc, 1)
        self.assertIn("is not one pin like 'GPIO21'", out)

    def test_input_only_warns_no_pull(self):
        rc, out = run("| Button | GPIO36 | in | | | ASSUMED |\n")
        self.assertEqual(rc, 0, out)
        self.assertIn("no internal pull-up/pull-down", out)


if __name__ == "__main__":
    unittest.main()
