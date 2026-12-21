---
name: cad-freecad
description: Parametric FreeCAD Python scripting and DfAM engineer for 3D-printed mechanical parts and enclosures.
---

# Skill: FreeCAD Parametric CAD & DfAM

## Core Philosophy
Treat **FreeCAD as the single source of truth** for all functional geometry, mating tolerances, mounting holes, and load-bearing features.

## Hardware & Clearance Defaults
- **Printer Envelope:** 256 × 256 × 256 mm | 0.4 mm nozzle | 0.2 mm layer height
- **Materials:** PLA (rigid prototypes), PETG (functional/compliant snaps)
- **Clearances:**
  - Press fit: 0.10–0.15 mm/side
  - Slip fit: 0.20–0.25 mm/side
  - Moving hinges / printed threads: 0.35–0.45 mm/side
  - Fasteners: Standard metric bulk sizes (M2/M3/M4) + standard brass heat-set insert pockets (e.g., M3 D4.6 × L4.0)

## Workflow
1. **Spec-Before-Code:** Read `reference/electronics_spec.md` and `reference/sources.md` if present. Summarize function, list missing critical dimensions with sensible defaults, and flag DfAM risks (overhangs >45°, bridges, walls <1.2 mm, sharp internal stress corners).
2. **Parametric Scripts (`cad/`):**
   - Put all key dimensions and clearances in a top-level `PARAMS` dict (and optionally an `App::Spreadsheet` named `Params`).
   - **Avoid the Topological Naming Problem:** Never reference faces/edges by hardcoded indices (`Face12`, `Edge7`) after booleans; use coordinates, datums, or normal/bounding-box filters.
   - Prefer chamfers over fillets on bottom/overhanging edges.
   - Validate with `shape.isValid()` and include export toggles for `.step` and `.stl` into `export/`.
3. **Test First:** Recommend a quick tolerance coupon (e.g., insert pocket or snap-fit test) before printing the full enclosure.
