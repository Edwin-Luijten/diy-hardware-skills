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

    def test_yaml_aliases_fail(self):
        for line in ("pin: D4", "number: A0", "sda: D4", "pin: LED_BUILTIN", "pin: 'D5'"):
            rc, out = run({"dev.yaml": f"i2c:\n  sda: GPIO21\n  scl: GPIO22\nx:\n  {line}\n"})
            self.assertEqual(rc, 1, f"{line}: {out}")
            self.assertIn("FAIL board alias", out)
            self.assertIn("GPIO<n>", out)

    def test_cpp_aliases_fail(self):
        base = "#define SDA_PIN 21\n#define SCL_PIN 22\n"
        for code in ("#define LED_PIN D4\n", "const int buttonPin = A0;\n", "pinMode(D4, OUTPUT);\n",
                     "digitalWrite(BUILTIN_LED, HIGH);\n", "int v = analogRead(A0);\n", "int led = LED_BUILTIN;\n"):
            rc, out = run({"s/s.ino": base + code})
            self.assertEqual(rc, 1, f"{code}: {out}")
            self.assertIn("FAIL board alias", out)

    def test_alias_only_firmware_reports_alias(self):
        rc, out = run({"s/s.ino": "void setup() { pinMode(LED_BUILTIN, OUTPUT); }\n"})
        self.assertEqual(rc, 1, out)
        self.assertIn("FAIL board alias LED_BUILTIN", out)
        self.assertNotIn("no GPIO references", out)

    def test_alias_false_positives_ignored(self):
        yaml = ("esphome:\n  name: d4\nesp8266:\n  board: d1_mini\nsensor:\n  - id: sensor_a0\n"
                "    name: \"A0 level\"\n    pin: GPIO21\n  # pin: D4\nx:\n  scl: GPIO22\n")
        cpp = ("#define SDA_PIN 21\n#define SCL_PIN 22\nuint8_t data_d4 = 0;\nint A0_offset = 3;\n"
               "// pinMode(D4, OUTPUT); LED_BUILTIN\nSerial.println(\"LED_BUILTIN on D4\");\n")
        rc, out = run({"a.yaml": yaml, "src/main.cpp": cpp})
        self.assertEqual(rc, 0, out)
        self.assertNotIn("alias", out.split("RESULT")[0])

    def test_alias_after_url_string_and_in_block_comment(self):
        base = "#define SDA_PIN 21\n#define SCL_PIN 22\n"
        rc, out = run({"s/s.ino": base + 'Serial.println("http://host"); pinMode(D4, OUTPUT);\n'})
        self.assertEqual(rc, 1, out)
        self.assertIn("FAIL board alias D4", out)
        rc, out = run({"s/s.ino": base + 'const char *u = "a/*b"; /* pinMode(D4, OUTPUT); */ char c = \'"\';\n'})
        self.assertEqual(rc, 0, out)


if __name__ == "__main__":
    unittest.main()
