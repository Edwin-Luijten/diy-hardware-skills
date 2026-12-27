#!/usr/bin/env python3
"""Check that firmware uses only the GPIOs assigned in reference/electronics_spec.md. Stdlib only.

Usage: python3 check_firmware_pins.py [firmware] [--spec reference/electronics_spec.md]
Scans *.yaml/*.yml (ESPHome) and *.ino/*.c/*.cpp/*.h/*.hpp under the firmware folder,
skipping comments and build folders (.esphome, .pio, build). Recognised pin references:
  GPIO<n> / GPIO_NUM_<n> anywhere; ESPHome keys such as `pin: 5`, `number: 5`, `sda: 21`;
  C/C++ `#define <NAME_WITH_PIN> <n>` and `<..pin..> = <n>;`.
FAIL: a firmware GPIO is not in the spec's pin table (update the spec first, then re-run
check_pins.py), or a board alias (D<n>, A<n>, LED_BUILTIN, BUILTIN_LED) is used as a pin in a
YAML pin key, a C/C++ pin #define/assignment, pinMode/digitalWrite/digitalRead/analogRead/
analogWrite, or anywhere as LED_BUILTIN/BUILTIN_LED. Aliases differ per board, so replace them
with the GPIO<n> from the spec and note the silkscreen label in a comment or the spec's
Notes/Wiring. WARN: a spec GPIO is never referenced in firmware.
"""
import argparse
import os
import re
import sys

YAML_EXT = (".yaml", ".yml")
C_EXT = (".ino", ".c", ".cpp", ".h", ".hpp")
SKIP_DIRS = {".esphome", ".pio", "build", ".git"}
SPEC_GPIO = re.compile(r"^\s*(?:gpio|io)?\s*(\d+)\s*$", re.I)
ANY_GPIO = re.compile(r"\bGPIO(?:_NUM)?_?\s*(\d+)\b", re.I)
YAML_KEY = re.compile(r"^\s*(?:-\s*)?\w*(?:pin|number|sda|scl)\w*\s*:\s*['\"]?(\d+)['\"]?\s*$", re.I | re.M)
C_DEFINE = re.compile(r"^\s*#\s*define\s+\w*PIN\w*\s+\(?(\d+)\)?\s*$", re.I | re.M)
C_ASSIGN = re.compile(r"\b\w*pin\w*\s*=\s*(\d+)\s*;", re.I)
ALIAS = r"(?:D\d+|A\d+|LED_BUILTIN|BUILTIN_LED)"
YAML_ALIAS = re.compile(rf"^\s*(?:-\s*)?\w*(?:pin|number|sda|scl)\w*\s*:\s*['\"]?({ALIAS})['\"]?\s*$", re.I | re.M)
C_ALIASES = (
    re.compile(rf"^\s*#\s*define\s+\w*PIN\w*\s+\(?({ALIAS})\)?\s*$", re.I | re.M),
    re.compile(rf"\b\w*pin\w*\s*=\s*({ALIAS})\s*;", re.I),
    re.compile(rf"\b(?:pinMode|digitalWrite|digitalRead|analogRead|analogWrite)\s*\(\s*({ALIAS})\b"),
    re.compile(r"\b(LED_BUILTIN|BUILTIN_LED)\b"),
)


def spec_pins(path):
    hdr, pins = None, {}
    for line in open(path, encoding="utf-8").read().splitlines():
        if not line.lstrip().startswith("|"):
            if hdr and pins:
                break
            hdr = None
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if hdr is None:
            low = [c.lower() for c in cells]
            if any("gpio" in c for c in low) and any("direction" in c for c in low):
                hdr = low
            continue
        if set(line.strip()) <= set("|-: "):
            continue
        row = dict(zip(hdr, cells))
        m = SPEC_GPIO.match(next((v for k, v in row.items() if "gpio" in k), ""))
        if m:
            pins.setdefault(int(m.group(1)), next((v for k, v in row.items() if "signal" in k), "?"))
    return pins


def strip_comments(text, ext):
    if ext in YAML_EXT:
        return re.sub(r"(^|\s)#.*", r"\1", text)
    # One left-to-right pass so "//" inside a string isn't a comment; keep newlines for line numbers.
    tok = re.compile(r'"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\'|//[^\n]*|/\*.*?\*/', re.S)
    return tok.sub(lambda m: '""' if m.group(0)[0] in "\"'" else "\n" * m.group(0).count("\n"), text)


def firmware_pins(root):
    found, aliases = {}, {}
    for d, dirs, files in os.walk(root):
        dirs[:] = [x for x in dirs if x not in SKIP_DIRS]
        for f in sorted(files):
            ext = os.path.splitext(f)[1].lower()
            if ext not in YAML_EXT + C_EXT or f.startswith("secrets"):
                continue
            path = os.path.join(d, f)
            text = strip_comments(open(path, encoding="utf-8", errors="replace").read(), ext)
            pats = (ANY_GPIO, YAML_KEY) if ext in YAML_EXT else (ANY_GPIO, C_DEFINE, C_ASSIGN)
            for pat in pats:
                for m in pat.finditer(text):
                    line = text.count("\n", 0, m.start()) + 1
                    found.setdefault(int(m.group(1)), f"{path}:{line}")
            for pat in (YAML_ALIAS,) if ext in YAML_EXT else C_ALIASES:
                for m in pat.finditer(text):
                    line = text.count("\n", 0, m.start()) + 1
                    aliases.setdefault(f"{path}:{line}", m.group(1))
    return found, aliases


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("firmware", nargs="?", default="firmware")
    ap.add_argument("--spec", default="reference/electronics_spec.md")
    a = ap.parse_args()
    if not os.path.exists(a.spec):
        print(f"FAIL {a.spec} not found")
        return 1
    spec = spec_pins(a.spec)
    if not spec:
        print(f"FAIL {a.spec}: no GPIO rows in a pin table (header needs 'GPIO' and 'Direction')")
        return 1
    fw, aliases = firmware_pins(a.firmware) if os.path.isdir(a.firmware) else ({}, {})
    if not fw and not aliases:
        print(f"FAIL {a.firmware}: no GPIO references found in firmware sources")
        return 1
    fails = len(aliases)
    for where, name in sorted(aliases.items()):
        print(f"FAIL board alias {name} at {where}: use the GPIO<n> from {a.spec}; "
              "note the silkscreen label in a comment or the spec's Notes/Wiring")
    for g, where in sorted(fw.items()):
        if g not in spec:
            fails += 1
            print(f"FAIL GPIO{g} used at {where} is not in the {a.spec} pin table")
    for g, signal in sorted(spec.items()):
        if g not in fw:
            print(f"WARN GPIO{g} ({signal}) is assigned in the spec but not referenced in firmware")
    print(f"\nRESULT: {'FAIL' if fails else 'PASS'} ({fails} fail, {len(fw)} firmware GPIOs, "
          f"{len(aliases)} aliases, {len(spec)} spec GPIOs)")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
