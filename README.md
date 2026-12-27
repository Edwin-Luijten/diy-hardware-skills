# DIY Hardware & 3D Printing Skills Template

Drop the `.github/` folder and `.gitignore` into any hardware/3D-printing repository to give GitHub Copilot (and other `SKILL.md`-compatible agents) a modular, DIY-focused engineering workflow: buildable at home, checked by real tools, and honest about what's verified.

## Pipeline
```mermaid
flowchart LR
  A[project-architect] --> R[research-refs] --> E[ee-esp32] --> I[industrial-design] --> C[cad-freecad]
  E -. optional .-> K[pcb-kicad] --> C
  C <--> F[fit-check]
  C --> P[print-prep]
  E --> W[firmware]
  C --> B[render-blender] --> D[docs-bom]
  P --> D
```
Each skill states its inputs, outputs, definition of done and when to stop and ask. Hand-off files live in `reference/` (`project_brief.md` → `sources.md` → `electronics_spec.md` → `design_spec.md` → `fit_log.md`).

## Truthfulness
Every number, pin, part and link carries a tag — `VERIFIED`, `MEASURED`, `ESTIMATED`, `ASSUMED` or `UNKNOWN` — defined once in `.github/copilot-instructions.md` and carried through CAD `PARAMS` comments and `BOM.md`. Final prints and orders require critical values to be `VERIFIED` or `MEASURED`.

## Verification Loops
| Skill | Check | Tool |
|---|---|---|
| research-refs | `scripts/fetch_ref.py` downloads + logs sources (URL, date, SHA-256) | python3 |
| ee-esp32 | `scripts/check_pins.py` — strapping/flash/input-only/ADC2 pins | python3 |
| pcb-kicad | `scripts/kicad_checks.sh` — ERC, DRC, Gerber/drill/pos/BOM/STEP; `scripts/trace_width.py` (IPC-2221) | kicad-cli 8/9/10 |
| cad-freecad | `scripts/validate_freecad.py` — validity, build volume, walls, interference, STEP vs spec, PARAMS tags; `scripts/tolerance_coupon_freecad.py` | freecadcmd |
| print-prep | `scripts/slice_check.sh` — manifold, slice, time/weight | OrcaSlicer CLI |
| firmware | `esphome compile` / `pio run` / `arduino-cli compile` | per platform |
| render-blender | `scripts/render_blender.py` (self-checking) + `scripts/check_images.py` | blender -b |
| docs-bom | `scripts/check_docs.py` — image links, BOM sources/tags/dates | python3 |

Scripts need only the named tool (FreeCAD/Blender scripts use their bundled Python; others use the Python standard library). If a tool isn't installed, the skill reports the check as skipped.

Regression tests for the check scripts live in `<skill>/tests/` (`test_check_pins.py`, `test_kicad_checks.sh` and `test_slice_check.sh` use fakes and need no CAD tools (the real-tool runs are noted in each skill); `test_validate_freecad.sh` needs freecadcmd). Run them after editing a script.

## Naming Convention
Put generator scripts in `cad/` as `<part>_freecad.py` and `<scene>_blender.py` so the path-scoped rules in `.github/instructions/` apply automatically.

Create project directories only as needed: `cad/`, `pcb/`, `export/` (including `export/mesh/` and `export/pcb/`), `reference/`, `firmware/`, `render/`, and `docs/`. The template doesn't ship empty project directories.

## What's Included
- `.gitignore` — FreeCAD, Blender, KiCad, firmware build, slicer output, Python and OS noise.
- `.github/copilot-instructions.md` — DIY rules, confidence tags, folder layout, pipeline and skill routing.
- `.github/instructions/freecad.instructions.md` — Rules for `cad/**/*freecad*.py` scripts.
- `.github/instructions/blender.instructions.md` — Rules for `cad/**/*blender*.py` scripts.
- `.github/skills/project-architect/` — Sparring partner; `templates/project_brief.md` (parts on hand, budget, decision log, open questions).
- `.github/skills/research-refs/` — Datasheets, STEP models, verified dimensions; `templates/sources.md`, `scripts/fetch_ref.py`.
- `.github/skills/ee-esp32/` — MCU electronics, pin map, power budget, antenna keep-outs; `templates/electronics_spec.md`, `reference/mcu_gotchas.md`, `scripts/check_pins.py`.
- `.github/skills/pcb-kicad/` — KiCad custom PCBs; `reference/fab_capabilities.md` (PCBWay/JLCPCB), `scripts/kicad_checks.sh`, `scripts/trace_width.py`.
- `.github/skills/industrial-design/` — Form, splits, usability, colours/finishes; `templates/design_spec.md`.
- `.github/skills/cad-freecad/` — Parametric FreeCAD + DfAM; `templates/part_freecad.py`, `reference/inserts_and_clearances.md`, `scripts/validate_freecad.py`, `scripts/tolerance_coupon_freecad.py`.
- `.github/skills/fit-check/` — Coupon/test-print measurements → PARAMS; `templates/fit_log.md`.
- `.github/skills/print-prep/` — Orientation, supports, slicing; `scripts/slice_check.sh`, check-only `profiles/`.
- `.github/skills/firmware/` — ESPHome / PlatformIO / Arduino with compile check.
- `.github/skills/render-blender/` — Exploded view, studio and IKEA-style line art; `scripts/render_blender.py`, `scripts/check_images.py`.
- `.github/skills/docs-bom/` — Scaffolding, builder `README.md`, `BOM.md`; `templates/`, `scripts/check_docs.py`.

Tested on macOS with FreeCAD 26.3 (`freecadcmd`), Blender 5.2 LTS, OrcaSlicer 2.5.4, KiCad 10.0.9 (`kicad-cli`, end-to-end on a small test board), ESPHome 2026.12.2, PlatformIO 6.2.0 and arduino-cli 1.6.1 with esp32:esp32 4.0.0 (each compiled a minimal ESP32 example). KiCad 8/9 and PrusaSlicer steps follow their upstream docs but weren't run here.
