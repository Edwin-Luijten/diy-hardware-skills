---
name: cad-freecad
description: Parametric FreeCAD Python (headless freecadcmd) for 3D-printed enclosures, brackets, mounts and mechanical parts. Use when the user asks to model, design or modify a printable part, enclosure, lid, case, bracket, insert boss, snap-fit or clearance; to export STEP/STL/3MF; or to check fit against a PCB or module STEP. Applies DfAM rules and validates geometry, build volume, walls and interference.
---

# Skill: FreeCAD Parametric CAD & DfAM

Follow the [project standards](../project-architect/reference/project-standards.md) and [FreeCAD script rules](reference/script-rules.md). Run commands from the target project root; in commands, replace `<SKILL_DIR>` with the absolute directory containing this installed `SKILL.md`.

**Inputs:** `reference/electronics_spec.md` (envelopes, holes, keep-outs, connector access), `reference/design_spec.md` (form, splits, radii, finishes), `reference/sources.md`, `reference/fit_log.md` (measured clearances, if any), module STEP files in `reference/models/`.
**Outputs:** `cad/<part>_freecad.py`, `export/<part>.step`, `export/<part>.stl`, `export/mesh/<part>.glb` (render input), optional `export/assembly.step` with parts in assembled position.
**Done when:** the validator passes, every `PARAMS` entry is tagged, and the open `ESTIMATED`/`ASSUMED`/`UNKNOWN` values are listed for the user.

FreeCAD is the single source of truth for functional geometry. Blender and docs consume its exports.

## Workflow
1. **Spec before code.** Read the inputs. List missing critical dimensions as `UNKNOWN` and ask; don't invent defaults for mating geometry. Flag DfAM risks: overhangs > 45°, long bridges, thin walls, sharp internal corners under load, holes on vertical faces (they print oval), and parts taller than the build volume.
2. **Start from** [templates/part_freecad.py](templates/part_freecad.py): tagged `PARAMS`, coordinate-based edge selection, and STEP/STL/GLB export.
3. **Fits.** Take hole and clearance values from `reference/fit_log.md` (`MEASURED`) when present. Otherwise use [reference/inserts_and_clearances.md](reference/inserts_and_clearances.md) — vendor insert holes (not insert OD) and starting clearances tagged `ASSUMED` — and recommend a coupon first.
4. **Assembly check.** Place module STEP models (from `research-refs` or `pcb-kicad`) at their mounted positions and export each part in assembled position to check interference.
5. **Export** and run the checks below.

## Defaults (override from the brief)
- Build volume 256 × 256 × 256 mm, 0.4 mm nozzle, 0.2 mm layers, PLA/PETG (`ASSUMED` unless the brief says otherwise).
- Fasteners: M2/M3/M4 screws with heat-set inserts. M3 + Ruthex/CNC Kitchen insert → model a 4.0 mm hole target with ≥ 1.6 mm wall (VERIFIED vendor data, see reference file).

## Verify (run every time)
```sh
freecadcmd cad/<part>_freecad.py
freecadcmd "<SKILL_DIR>/scripts/validate_freecad.FCMacro" --pass \
  "export/*.step export/*.stl --build-volume 256,256,256 --min-wall 1.2 \
   --spec reference/electronics_spec.md --interfere export/asm_base.step export/asm_pcb.step \
   --params cad/<part>_freecad.py"
```
- freecadcmd forwards **one** token after `--pass`, so quote all arguments together.
- The bundled helpers use `.FCMacro` so FreeCAD executes them without writing Python bytecode into the plugin.
- Checks: `isValid`, positive volume, fits the build volume in some orientation, sampled wall thickness (heuristic; WARN only), closed manifold STL, interference volume, module STEP bbox vs `electronics_spec.md` L/W/H, and PARAMS tags.
- Repeat `--params` once per `cad/*_freecad.py` in multi-part projects; each script is checked. STEP paths in the spec resolve from the project root or the spec's folder.
- Add `--final` before a final print. It fails closed: it needs both `--params` and `--spec` (`--spec none` only if there are no bought modules), and fails on any `ESTIMATED`/`ASSUMED`/`UNKNOWN`/untagged PARAMS value and on any envelope row with no STEP, `UNKNOWN`/non-numeric L/W/H, or a tag other than `VERIFIED`/`MEASURED`. Without `--final` these envelope gaps are WARNs. Clearances become `MEASURED` through `fit-check`.
- Cross-check meshes in the slicer too (`print-prep`); FreeCAD's mesh checker can be stricter than slicers.

## Stop and ask when
- A mating/mounting dimension is `UNKNOWN` or `ESTIMATED` and the user wants a final print.
- The part won't fit the build volume and needs a split (coordinate with `industrial-design` on where the seam goes).

## Tolerance coupons
```sh
freecadcmd "<SKILL_DIR>/scripts/tolerance_coupon_freecad.FCMacro" --pass \
  "--name m3_insert --nominal 4.0 --below 0.2 --above 0.2 --step 0.1 --depth 6.5"
```
Hole *n* from the notched end has *n* dimples. Print it in the final material and orientation, then use `fit-check`.
