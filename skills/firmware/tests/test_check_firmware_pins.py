#!/usr/bin/env python3
"""Regression tests for check_firmware_pins.py. Stdlib only.
Usage from the plugin root: python3 skills/firmware/tests/test_check_firmware_pins.py
"""
import os
import subprocess
import sys
import tempfile
import unittest

SCRIPT = os.path.join(os.path.dirname(__file__), "..", "scripts", "check_firmware_pins.py")
SPEC = ("MCU family: esp32\n\n| Signal | GPIO | Direction | Notes | Tag |\n|---|---|---|---|---|\n"
        "| SDA | GPIO21 | io | | ASSUMED |\n| SCL | GPIO22 | out | | ASSUMED |\n| Ground | GND | power | | VERIFIED |\n")


def run(files, spec=SPEC):
    with tempfile.TemporaryDirectory() as d:
        os.makedirs(os.path.join(d, "reference"))
        with open(os.path.join(d, "reference", "electronics_spec.md"), "w") as f:
            f.write(spec)
        for name, text in files.items():
            p = os.path.join(d, "firmware", name)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "w") as f:
                f.write(text)
        p = subprocess.run([sys.executable, SCRIPT], cwd=d, capture_output=True, text=True)
    return p.returncode, p.stdout


class CheckFirmwarePins(unittest.TestCase):
    def test_esphome_matching_pins_pass(self):
        rc, out = run({"dev.yaml": "i2c:\n  sda: GPIO21\n  scl:\n    number: 22\n"})
        self.assertEqual(rc, 0, out)

    def test_esphome_unknown_pin_fails(self):
        rc, out = run({"dev.yaml": "i2c:\n  sda: GPIO21\n  scl: GPIO22\noutput:\n  - platform: gpio\n    pin: 4\n"})
        self.assertEqual(rc, 1, out)
        self.assertIn("GPIO4 used at", out)

    def test_comments_ignored(self):
        yaml = "i2c:\n  sda: GPIO21  # was GPIO5\n  scl: GPIO22\n# pin: 13\n"
        cpp = ("#define SDA_PIN 21\n// #define LED_PIN 2\n/* GPIO15\n */\nconst int sclPin = 22;\n")
        rc, out = run({"a.yaml": yaml, "src/main.cpp": cpp})
        self.assertEqual(rc, 0, out)

    def test_arduino_define_and_assign_fail(self):
        for code, g in (("#define LED_PIN 2\n", 2), ("const uint8_t buttonPin = 0;\n", 0), ("pinMode(GPIO_NUM_5, OUTPUT);\n", 5)):
            rc, out = run({"s/s.ino": "#define SDA_PIN 21\n#define SCL_PIN 22\n" + code})
            self.assertEqual(rc, 1, f"{code}: {out}")
            self.assertIn(f"GPIO{g} used at", out)

    def test_unused_spec_pin_warns(self):
        rc, out = run({"dev.yaml": "i2c:\n  sda: GPIO21\n"})
        self.assertEqual(rc, 0, out)
        self.assertIn("WARN GPIO22 (SCL)", out)

    def test_build_dirs_skipped(self):
        rc, out = run({"dev.yaml": "x: GPIO21\ny: GPIO22\n", ".pio/libdeps/x.h": "#define LED_PIN 2\n"})
        self.assertEqual(rc, 0, out)

    def test_no_firmware_fails(self):
        rc, out = run({})
        self.assertEqual(rc, 1)
        self.assertIn("no GPIO references", out)


if __name__ == "__main__":
    unittest.main()
