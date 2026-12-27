---
name: ee-esp32
description: Embedded electronics and microcontroller integration for any DIY build (ESP32/S3/C3, RP2040, Arduino-class boards, sensors, displays, motors, relays, LEDs, batteries). Use when choosing boards or modules, assigning GPIO pins, checking strapping/boot pins, sizing power supplies or batteries, wiring connectors, or defining antenna/sensor keep-outs. Writes reference/electronics_spec.md and checks the pin map.
---

# Skill: DIY Electronics & MCU Integration

Follow the [project standards](../project-architect/reference/project-standards.md). Run commands from the target project root; in commands, replace `<SKILL_DIR>` with the absolute directory containing this installed `SKILL.md`.

**Inputs:** `reference/project_brief.md`, `reference/sources.md` (exact board variants, datasheets).
**Output:** `reference/electronics_spec.md` from [templates/electronics_spec.md](templates/electronics_spec.md).
**Done when:** `check_pins.py` passes, the power budget has a source per load, every module has an envelope row with a STEP path or `UNKNOWN`, and keep-outs cite their source.

## Rules
1. **Hand-solderable first:** 2.54 mm headers, JST-PH/XH or Dupont, screw/lever terminals, perfboard, breakout modules. Warn before anything fine-pitch. Suggest `pcb-kicad` only if wiring gets unmanageable or the brief asks for it.
2. **Pins:** fill the pin table and run the checker. Chip gotchas with sources are in [reference/mcu_gotchas.md](reference/mcu_gotchas.md); load it when assigning pins.
3. **Power budget:** list every load with typical and peak current from its datasheet (`VERIFIED`) or a measurement (`MEASURED`). Include Wi-Fi TX peaks, motor stall, LED strips at full white. Size the supply/regulator with margin and show battery runtime maths.
4. **Antenna keep-out:** copy it from the module datasheet or the vendor's hardware design guide and cite the section. If the vendor gives none, mark it `ASSUMED` and say so. Keep screws, inserts, wiring and dense infill out of it.
5. **Mechanical hand-off:** envelopes (bare L/W/H matching the STEP model), mounting holes, top/bottom clearance (solder joints, header pins, tall caps, LiPo swelling room), plug bodies and cable bend room, sensor air/light paths, heat sources.
6. **Safety:** logic levels (3.3 V vs 5 V), reverse polarity and fusing on external power, ESD on exposed connectors. Mains only through a certified, enclosed module, with the separation stated; ask the user to confirm they're comfortable with mains work.
7. **Sourcing:** common, documented modules from AliExpress plus an EU hobby shop. Name the exact variant (sources.md row), not a family.

## Verify
```sh
python3 "<SKILL_DIR>/scripts/check_pins.py" reference/electronics_spec.md
```
Flags flash/PSRAM pins, input-only pins used as outputs, ADC2 + Wi-Fi (ESP32 classic), strapping pins without a boot-level note, USB/JTAG/UART pins, duplicate GPIOs, missing/unknown tags, and GPIO cells that aren't exactly one pin (power rows: `GND`/`3V3`/`5V`/`VIN`/`EN`). ADC use is detected from any column, including Peripheral / net. Silicon rules cover `esp32`, `esp32s3` and `esp32c3` (spellings like `ESP32-S3` work). Other MCU families (for example `stm32`, `nrf52`, `rp2040`) may use one port/pin name per cell (`PA5`, `P0.04`, `P1_02`, `GP5`, `GPIO5`) and get pin-name, duplicate and tag checks only; check boot, flash, input-only and debug pins against the datasheet saved in `reference/datasheets/` and note the section in Notes.

## Stop and ask when
- The user's exact board variant is unknown (clone pinouts differ).
- Peak current is unknown for a load that could brown out the supply.
- Mains voltage or LiPo charging is involved.
