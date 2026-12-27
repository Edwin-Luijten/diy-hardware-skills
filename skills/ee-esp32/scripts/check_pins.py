#!/usr/bin/env python3
"""Check the pin-assignment table in reference/electronics_spec.md.

Usage: python3 check_pins.py [reference/electronics_spec.md]

Reads "MCU family: esp32|esp32s3|esp32c3|other" (spelling like ESP32-S3 or ESP32 C3 is
normalised) and "Wi-Fi used: yes|no" lines and the table whose header contains "GPIO" and "Direction". FAIL = will not work / breaks boot
or flash, or the row is malformed or untagged; WARN = works only with care (document it in
the Notes column). GPIO cells must be one pin ("GPIO21", "IO21" or "21"; for other MCU
families also port names like "PA5", "P0.04", "P1_02" or "GP5"); power rows use
GND/3V3/5V/VIN/EN in the GPIO cell, or leave it "-" with power/GND in Signal or Direction.
Pin data: ESP-IDF stable GPIO pages + ESP32/S3/C3 datasheets "Boot Configurations",
checked 2026-12-22:
  https://docs.espressif.com/projects/esp-idf/en/stable/esp32/api-reference/peripherals/gpio.html
  https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/gpio.html
  https://docs.espressif.com/projects/esp-idf/en/stable/esp32c3/api-reference/peripherals/gpio.html
"""
import re
import sys

CHIPS = {
    "esp32": {
        "strap": {0, 2, 5, 12, 15},
        "flash": {6, 7, 8, 9, 10, 11},
        "flash_psram_maybe": {16, 17},  # PSRAM on WROVER-class modules
        "input_only": {34, 35, 36, 37, 38, 39},  # GPI: no internal pull-up/pull-down
        "no_pull": {34, 35, 36, 37, 38, 39},
        "invalid": {20, 24, 28, 29, 30, 31},  # not in ESP-IDF "34 physical GPIO pins" list
        "adc2": {0, 2, 4, 12, 13, 14, 15, 25, 26, 27},
        "adc2_wifi_conflict": True,
        "debug": {1: "UART0 TX (boot log / USB-serial)", 3: "UART0 RX (USB-serial)",
                  12: "JTAG", 13: "JTAG", 14: "JTAG", 15: "JTAG"},
        "max": 39,
    },
    "esp32s3": {
        "strap": {0, 3, 45, 46},
        "flash": {26, 27, 28, 29, 30, 31, 32},
        "flash_psram_maybe": {33, 34, 35, 36, 37},  # octal flash/PSRAM (e.g. R8 parts)
        "input_only": set(),
        "no_pull": set(),
        "invalid": {22, 23, 24, 25},  # GPIO0~21 and GPIO26~48 exist
        "adc2": set(range(11, 21)),
        "adc2_wifi_conflict": None,  # not verified for S3 here: check the ADC limitations page
        "debug": {19: "USB-JTAG (USB pins)", 20: "USB-JTAG (USB pins)"},
        "max": 48,
    },
    "esp32c3": {
        "strap": {2, 8, 9},
        "flash": {12, 13, 14, 15, 16, 17},
        "flash_psram_maybe": set(),
        "input_only": set(),
        "no_pull": set(),
        "invalid": set(),  # GPIO0~21 all exist
        "adc2": {5},
        "adc2_wifi_conflict": None,
        "debug": {18: "USB-JTAG (USB pins)", 19: "USB-JTAG (USB pins)"},
        "max": 21,
    },
}


TAGS = ("VERIFIED", "MEASURED", "ESTIMATED", "ASSUMED", "UNKNOWN")
GPIO_RE = re.compile(r"^\s*(?:gpio|io)?\s*(\d+)\s*$", re.I)
# Other MCU families: one port/pin name such as PA5, PB12, PD2, P0.04, P1_02 or GP5.
OTHER_PIN_RE = re.compile(r"^\s*(P[A-Z]\d{1,2}|P\d{1,2}[._]\d{1,2}|GP\d{1,3})\s*$", re.I)
POWER_RE = re.compile(r"^\s*(gnd|ground|vss|3v3|3\.3\s*v|5\s*v|vin|vbus|vcc|vdd|bat|en|chip_pu|rst|reset)\s*$", re.I)
OUTPUT_DIR = re.compile(r"\bout|\bi\s*/\s*o\b|\bio\b|bidir|inout|\bboth\b", re.I)
POWER_WORD = re.compile(r"\b(gnd|ground|3v3|3\.3\s*v|5\s*v|vin|vbus|power)\b", re.I)


def field(text, name):
    m = re.search(rf"^\W*{name}\W*:\s*\**\s*([\w-]+(?:[ \t]+[\w-]+)*)", text, re.I | re.M)
    return m.group(1).lower() if m else None


def table(text):
    hdr, rows = None, []
    for line in text.splitlines():
        if not line.lstrip().startswith("|"):
            if hdr and rows:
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
        rows.append(dict(zip(hdr, cells + [""] * (len(hdr) - len(cells)))))
    return rows


def main() -> int:
    path = sys.argv[1] if len(sys.argv) > 1 else "reference/electronics_spec.md"
    text = open(path, encoding="utf-8").read()
    chip = re.sub(r"[\s_-]+", "", field(text, "MCU family") or "")
    wifi = field(text, "Wi-Fi used") in ("yes", "y", "true")
    rows = table(text)
    if not rows:
        print(f"FAIL {path}: no pin table (header needs 'GPIO' and 'Direction' columns)")
        return 1
    c = CHIPS.get(chip or "")
    if not c:
        print(f"INFO MCU family '{chip}' has no built-in rules; only pin-name, duplicate and tag checks run. "
              "Check boot/strapping, flash, input-only and debug pins against the datasheet in "
              "reference/datasheets/ and note the section in the Notes column.")
    fails = warns = 0
    if not any(k in ("tag", "confidence") for k in rows[0]):
        fails += 1
        print(f"FAIL {path}: pin table has no Tag column ({', '.join(TAGS)})")
    used = {}
    for r in rows:
        signal = next((v for k, v in r.items() if "signal" in k or "function" in k), "?")
        gcell = next(v for k, v in r.items() if "gpio" in k)
        direction = next((v for k, v in r.items() if "direction" in k), "").lower()
        notes = " ".join(v for k, v in r.items() if "note" in k).lower()
        tag_key = next((k for k in r if k in ("tag", "confidence")), None)
        tag = r.get(tag_key, "") if tag_key else ""
        m = GPIO_RE.match(gcell)
        other = None if (m or c) else OTHER_PIN_RE.match(gcell)
        if not m and not other:
            if POWER_RE.match(gcell) or (gcell in ("", "-", "—", "n/a", "N/A") and POWER_WORD.search(signal + " " + direction)):
                continue  # explicit power/GND/EN rows
            fails += 1
            example = "'GPIO21'" if c else "'GPIO21', 'PA5', 'P0.04' or 'GP5'"
            print(f"FAIL row '{signal}': GPIO '{gcell}' is not one pin like {example} (power rows: write GND/3V3/5V/VIN/EN)")
            continue
        if m:
            g = int(m.group(1))
            where = f"GPIO{g} ({signal})"
        else:
            g = other.group(1).upper()
            if g.startswith("GP"):
                g = int(g[2:])  # RP2040 GP5 is GPIO5
            elif dot := re.match(r"P(\d+)[._](\d+)$", g):
                g = f"P{int(dot[1])}.{int(dot[2]):02d}"  # P0_4, P0.4 and P0.04 are one pin
            where = f"{'GPIO' if isinstance(g, int) else ''}{g} ({signal})"

        def F(msg):
            nonlocal fails
            fails += 1
            print(f"FAIL {where}: {msg}")

        def W(msg):
            nonlocal warns
            warns += 1
            print(f"WARN {where}: {msg}")

        if g in used and used[g] != signal and "shared" not in notes:
            F(f"also assigned to {used[g]} (mark 'shared' in Notes if intentional, e.g. a bus)")
        used.setdefault(g, signal)
        if tag_key is None:
            pass  # reported once above
        elif not tag:
            F("missing tag")
        elif tag.upper() not in TAGS:
            F(f"unknown tag '{tag}' (use one of {', '.join(TAGS)})")
        if not c:
            continue
        if g > c["max"] or g in c["invalid"]:
            F(f"{chip} has no GPIO{g} (ESP-IDF GPIO summary)")
        if g in c["flash"]:
            F("connected to SPI flash on modules; do not use")
        if g in c["flash_psram_maybe"]:
            W("used by flash/PSRAM on some modules; check your exact module variant")
        if g in c["input_only"] and OUTPUT_DIR.search(direction):
            F(f"input-only pin used as output/bidirectional (Direction '{direction}')")
        if g in c["no_pull"]:
            W("no internal pull-up/pull-down; add an external resistor if the input can float")
        if g in c["strap"]:
            if "boot" in notes or "strap" in notes:
                W("strapping pin; Notes acknowledge boot level — confirm the attached circuit can't pull it the wrong way at reset")
            else:
                W("strapping pin; add a Notes entry stating the required boot level and why the circuit is safe")
        context = " ".join(v for k, v in r.items() if k not in ("tag", "confidence") and "gpio" not in k).lower()
        if g in c["adc2"] and re.search(r"\badc|analog", context):
            if c["adc2_wifi_conflict"] and wifi:
                F("ADC2 pin can't be read while Wi-Fi is active; use an ADC1 pin")
            elif c["adc2_wifi_conflict"] is None:
                W("ADC2 pin; check the ESP-IDF ADC hardware limitations for this chip before relying on it with Wi-Fi")
        if g in c["debug"]:
            W(f"{c['debug'][g]} — using it disables that function")
    print(f"\nRESULT: {'FAIL' if fails else 'PASS'} ({fails} fail, {warns} warn, {len(used)} GPIOs, chip={chip}, wifi={wifi})")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
