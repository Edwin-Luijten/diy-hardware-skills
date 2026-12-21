---
applyTo: "cad/**/*freecad*.py"
---

# FreeCAD Python Script Rules
- Keep all key dimensions and clearances in a top-level `PARAMS` dict (and optionally write them to an `App::Spreadsheet` named `Params`).
- Never reference faces or edges by hardcoded indices (e.g., `Face12`, `Edge7`) after boolean operations; use coordinates, datums, or normal/bounding-box filters to avoid the Topological Naming Problem.
- Prefer chamfers over fillets on bottom and overhanging edges.
- Validate solid geometry with `shape.isValid()` before exporting `.step` or `.stl` into `export/`.
