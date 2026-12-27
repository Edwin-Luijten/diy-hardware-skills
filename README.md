# DIY Hardware & 3D Printing Skills

An [Agent Plugins 1.0](https://agent-plugins.org/) skills-only plugin for DIY hardware: design parts you can make at home, check them with real tools, and record what you verified.

## Install and use

The marketplace must be published to the GitHub repository before the install steps below will work.

**Copilot CLI** (a build that supports Agent Plugins 1.0):

```sh
copilot plugin marketplace add Edwin-Luijten/diy-hardware-skills
copilot plugin install diy-hardware-skills@diy-hardware-skills
```

**GitHub Copilot app:** Open **Customize**, use the marketplace settings beside the marketplace dropdown, and add `https://github.com/Edwin-Luijten/diy-hardware-skills`. Find `diy-hardware-skills` in **Browse** and select **Install**.

Open a session in your hardware project's folder. Ask for a project brief to start from scratch or ask for a specific skill, such as `cad-freecad` for a parametric enclosure. No instructions or skill files need to be copied into the project. If useful, copy or merge the optional `.gitignore` separately.

For local development without installing, run `copilot --plugin-dir "/absolute/path/to/diy-hardware-skills"` from a separate project and use `/skills list` to check discovery.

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
Every number, pin, part and link carries a tag — `VERIFIED`, `MEASURED`, `ESTIMATED`, `ASSUMED` or `UNKNOWN` — defined in the [bundled project standards](skills/project-architect/reference/project-standards.md) and carried through CAD `PARAMS` comments and `BOM.md`. Final prints and orders require critical values to be `VERIFIED` or `MEASURED`.

## Verification Loops
Use the prerequisites below only for the skills you run. Resolve `scripts/`, `templates/`, and `profiles/` relative to the installed skill's `SKILL.md`. Run checks from the target project root using absolute paths to bundled scripts, so project inputs and outputs stay in the project.

| Skill | Check | Tool |
|---|---|---|
| research-refs | `scripts/fetch_ref.py` downloads + logs sources (URL, date, SHA-256) | python3 |
| ee-esp32 | `scripts/check_pins.py` — strapping/flash/input-only/ADC2 pins | python3 |
| pcb-kicad | `scripts/kicad_checks.sh` — ERC, DRC, Gerber/drill/pos/BOM/STEP; `scripts/trace_width.py` (IPC-2221) | kicad-cli 8/9/10 |
| cad-freecad | `scripts/validate_freecad.FCMacro` — validity, build volume, walls, interference, STEP vs spec, PARAMS tags; `scripts/tolerance_coupon_freecad.FCMacro` | freecadcmd |
| print-prep | `scripts/slice_check.sh` — manifold, slice, time/weight | OrcaSlicer CLI |
| firmware | `esphome compile` / `pio run` / `arduino-cli compile` | per platform |
| render-blender | `scripts/render_blender.py` (self-checking) + `scripts/check_images.py` | blender -b |
| docs-bom | `scripts/check_docs.py` — image links, BOM sources/tags/dates | python3 |

Scripts need only the named tool (FreeCAD/Blender scripts use their bundled Python; others use the Python standard library). If a tool isn't installed, the skill reports the check as skipped.

Run the bundled regression checks from the plugin checkout:

```sh
python3 skills/ee-esp32/tests/test_check_pins.py
bash skills/pcb-kicad/tests/test_kicad_checks.sh
bash skills/print-prep/tests/test_slice_check.sh
bash skills/cad-freecad/tests/test_validate_freecad.sh
```

Only the last test requires FreeCAD (`FREECADCMD` can point to the executable). The KiCad test uses `zip` and `unzip`; the first three tests do not need CAD tools.

## Naming Convention
Put generator scripts in `cad/` as `<part>_freecad.py` and `<scene>_blender.py`. Follow the bundled [FreeCAD](skills/cad-freecad/reference/script-rules.md) and [Blender](skills/render-blender/reference/script-rules.md) script rules.

Create project directories only as needed: `cad/`, `pcb/`, `export/` (including `export/mesh/` and `export/pcb/`), `reference/`, `firmware/`, `render/`, and `docs/`. The template doesn't ship empty project directories.

## What's Included
- `.gitignore` — FreeCAD, Blender, KiCad, firmware build, slicer output, Python and OS noise.
- [`plugin.json`](plugin.json) — plugin manifest; [`.github/plugin/marketplace.json`](.github/plugin/marketplace.json) — single-entry marketplace.
- [`skills/`](skills/) — all 11 skills with their scripts, templates and references, including shared project standards and CAD script rules.

Tested on macOS with FreeCAD 26.3 (`freecadcmd`), Blender 5.2 LTS, OrcaSlicer 2.5.4, KiCad 10.0.9 (`kicad-cli`, end-to-end on a small test board), ESPHome 2026.12.2, PlatformIO 6.2.0 and arduino-cli 1.6.1 with esp32:esp32 4.0.0 (each compiled a minimal ESP32 example). KiCad 8/9 and PrusaSlicer steps follow their upstream docs but weren't run here.
