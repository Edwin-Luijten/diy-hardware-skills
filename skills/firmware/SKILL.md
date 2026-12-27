---
name: firmware
description: Firmware for the project's microcontroller using ESPHome (Home Assistant), Arduino or PlatformIO. Use when the user asks for firmware, code, a sketch, ESPHome YAML, sensor readout, display/LED/motor control, OTA, Wi-Fi or Home Assistant integration for the chosen board. Uses the pin table from reference/electronics_spec.md and compiles as the check.
---

# Skill: Firmware

Follow the [project standards](../project-architect/reference/project-standards.md). Run commands from the target project root and keep firmware files there; in commands, replace `<SKILL_DIR>` with the absolute directory containing this installed `SKILL.md`.

**Inputs:** `reference/electronics_spec.md` (MCU family and exact board, pin table, peripherals, power), `reference/project_brief.md` (behaviour, platform choice), library/component docs.
**Outputs:** `firmware/` — `<name>.yaml` (ESPHome) or a PlatformIO project (`platformio.ini`, `src/`) or an Arduino sketch (`<name>/<name>.ino`); secrets in `firmware/secrets.yaml` or `.env`, git-ignored.
**Done when:** it compiles cleanly with the command below and `check_firmware_pins.py` passes (every pin in the code matches the pin table).

## Choose the platform
- **ESPHome:** ESP32/ESP8266/RP2040 devices that live in Home Assistant with standard sensors/outputs. Least code.
- **PlatformIO:** custom logic, multiple environments, reproducible library versions.
- **Arduino CLI:** simple sketches when the user already uses the Arduino IDE.
Record the choice in the brief's decision log.

## Rules
- **Pins come from `electronics_spec.md` only.** Define them once at the top (substitutions / `#define` / constants) with the signal names from the pin table. If the code needs a pin not in the table, update the spec first and re-run `check_pins.py`. Use silicon `GPIO<n>` numbers, not board aliases (`D4`, `A0`, `LED_BUILTIN`, `BUILTIN_LED`); note the board's silkscreen label in a comment or the spec's Notes/Wiring.
- **Component config from docs:** look up each ESPHome component / Arduino library in its current documentation; don't invent options or I2C addresses. Note the doc URL in a comment next to non-obvious settings.
- **Pin library versions** (`platformio.ini` `lib_deps` with versions; ESPHome `esphome:` min_version if relevant). Before adding a library or tool, tell the user the candidate version and ask.
- **Secrets** (Wi-Fi, API keys) never in committed files: use `!secret` / an untracked header, and add it to `.gitignore`.
- Strapping pins: don't drive them at boot in a way that conflicts with the notes in the pin table.

## Verify (compile)
```sh
esphome compile firmware/<name>.yaml                       # ESPHome
pio run -d firmware                                         # PlatformIO
arduino-cli compile --fqbn <vendor:arch:board> firmware/<name>   # Arduino; get the FQBN from `arduino-cli board listall`
```
Then check pin parity against the spec:
```sh
python3 "<SKILL_DIR>/scripts/check_firmware_pins.py" firmware --spec reference/electronics_spec.md
```
It FAILs on any GPIO in firmware (`GPIO<n>`, ESPHome `pin:`/`number:` keys, C/C++ `#define ..PIN.. <n>` or `..pin.. = <n>;`, comments ignored) that isn't in the pin table, and WARNs on assigned GPIOs the firmware never uses. It also FAILs on board aliases used as pins (`D<n>`, `A<n>`, `LED_BUILTIN`, `BUILTIN_LED` in YAML pin keys, C/C++ pin defines/assignments, `pinMode`/`digitalWrite`/`digitalRead`/`analogRead`/`analogWrite`): replace them with the `GPIO<n>` from `electronics_spec.md` and keep the silkscreen label in a comment or the spec's Notes/Wiring.

Command syntax from [esphome.io CLI](https://esphome.io/guides/cli/), [PlatformIO `pio run`](https://docs.piolabs.com/reference/cli/pio-run) and [arduino-cli compile](https://arduino.github.io/arduino-cli/1.6/commands/arduino-cli_compile/). If none is installed, say the compile check was skipped and ask before installing one.

Tested 2026-12-22 on macOS with a minimal ESP32 (`esp32dev`) blink/GPIO example; all three compiled:
- **ESPHome 2026.12.2:** `esp32: board: esp32dev` built with ESP-IDF 6.1.1 (ESPHome's choice when no `framework:` is set). The first compile downloads ESP-IDF and its toolchain into the user cache, which takes several minutes. `!secret` needs a `secrets.yaml` next to the YAML; for a compile check without real credentials, use placeholder values in that git-ignored file. Builds go to `.esphome/` (git-ignored).
- **PlatformIO 6.2.0:** `platform = espressif32`, `board = esp32dev`, `framework = arduino` resolved to espressif32 9.0.0, downloaded on the first `pio run`. Pin `platform = espressif32@<version>` for reproducible builds. Arduino `src/*.cpp` files need `#include <Arduino.h>`. Builds go to `.pio/` (git-ignored).
- **arduino-cli 1.6.1** + core `esp32:esp32` 4.0.0: FQBN `esp32:esp32:esp32` is "ESP32 Dev Module". Build output stays in arduino-cli's cache, not the sketch folder.

## Stop and ask when
- The exact board/variant (flash size, PSRAM, USB chip) is unknown.
- Behaviour isn't specified (update intervals, thresholds, what happens on power loss).
