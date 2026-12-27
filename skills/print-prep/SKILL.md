---
name: print-prep
description: FDM print preparation for exported parts — orientation, supports, seams, brims, material and slicer profiles, plus a headless OrcaSlicer slice check (manifold, time, filament). Use when the user asks how to print a part, which orientation/supports/infill/walls to use, to slice, to estimate print time or filament, or to fill in README print settings.
---

# Skill: Print Preparation

Follow the [project standards](../project-architect/reference/project-standards.md). Run commands from the target project root; in commands, replace `<SKILL_DIR>` with the absolute directory containing this installed `SKILL.md`.

**Inputs:** `export/*.stl` (or `.3mf`), `reference/design_spec.md` (visible faces, colours, textured plate), `reference/project_brief.md` (printer, materials), `reference/fit_log.md`.
**Outputs:** a print-settings table per part (for `docs-bom`'s README), slice results in `export/slice/<part>/` (G-code + `plate_1.statistics.json`).
**Done when:** every part slices without errors, orientation/support choices are written down with a reason, and each setting is marked `tested` or `suggested`.

## Decide per part
1. **Orientation:** largest flat face on the bed; loads along layers, not across them (layer lines are the weak direction); holes that need to be round lie horizontal in the XY plane; cosmetic faces up or against a textured plate as `design_spec.md` says.
2. **Supports:** avoid by design first (chamfers, ≤ 45° overhangs, short bridges, split parts). If needed, say where and which type, and whether removal scars a visible face.
3. **Walls/infill:** enough perimeters around inserts and screw holes for the boss wall in PARAMS; infill is rarely the strength driver for small enclosures.
4. **Material:** PLA for indoor prototypes; PETG for warmth, snap-fits and mild outdoor use; ASA for UV/outdoor if the user's printer can do it (enclosure). Take temperatures from the filament maker, not from memory.
5. **Bed adhesion / elephant foot:** brim for tall thin parts; bottom chamfer in CAD against elephant foot.

## Verify
```sh
bash "<SKILL_DIR>/scripts/slice_check.sh" <machine.json> <process.json> <filament.json> export/*.stl
```
- Checks OrcaSlicer's `--info` manifold flag, slices headlessly, and prints time, weight and layer count from `--export-statistics`. A part FAILs if `plate_1.statistics.json` is missing, malformed or lacks those values, even when OrcaSlicer exits 0; old results are deleted before each slice.
- **Ask once for the user's real profiles** (machine, process, filament JSON) and record the paths in the brief. OrcaSlicer saves user presets under `user/<id>/machine|process|filament/` in its config folder: macOS `~/Library/Application Support/OrcaSlicer/`, Windows `%APPDATA%\OrcaSlicer\`, Linux `~/.config/OrcaSlicer/`. Bambu Studio typically uses the same layout under a `BambuStudio` folder. Only the macOS OrcaSlicer layout was checked here; confirm the others on the user's machine. `<id>` is `default` or the cloud account ID; the folders stay empty until the user saves a preset. Whether presets that `inherits` a system preset slice from the CLI unchanged is **not verified**; if slicing fails, say so and fall back.
- **Fallback only:** the bundled check-only profiles (generic Marlin, 256³ mm, 0.4 nozzle, 0.2 mm, PETG), in this order: `<SKILL_DIR>/profiles/check_machine_256.json <SKILL_DIR>/profiles/check_process_0.20.json <SKILL_DIR>/profiles/check_filament_petg.json`. They prove the part slices and give rough time/weight. The script prints `PROFILES: USER` or `PROFILES: CHECK-ONLY (bundled — do not print G-code)`; report that label with the result. **Don't print check-only G-code.**
- The script fails fast if a profile is missing or its JSON `"type"` is not machine, process, filament in that order.
- Tested on OrcaSlicer 2.5.4 (macOS): slicing and statistics work; `--export-3mf` worked on its own but failed when combined with `--slice`/`--outputdir`, so export a 3MF in a separate run if needed. `--strict` and `result.json` warnings are documented as Linux-only for the JSON part.
- PrusaSlicer has a CLI too; its upstream wiki page is unmaintained, so read `prusa-slicer --help` before scripting it. Not tested here.
- No slicer CLI available → say the slice check was skipped and give `suggested` settings only.

## Stop and ask when
- The printer model/build volume or material isn't known.
- A part needs supports on a cosmetic face — offer a split or reorientation (with `industrial-design`/`cad-freecad`).
