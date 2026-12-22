---
applyTo: "cad/**/*freecad*.py"
---

# FreeCAD Python Script Rules
(Workflow and design defaults live in `.github/skills/cad-freecad/SKILL.md`; these are the per-script rules.)

- Put every key dimension and clearance in one top-level `PARAMS` dict. End each entry with a tag comment: `# <TAG> <source>`, e.g. `"pcb_w": 25.5,  # VERIFIED reference/sources.md#esp32-c3`. Tags are defined in `.github/copilot-instructions.md`.
- Must run headless: `freecadcmd cad/<part>_freecad.py`. Don't import `FreeCADGui` at top level; guard any GUI use with `if FreeCAD.GuiUp:`.
- Never reference faces/edges by index (`Face12`, `Edge7`) after booleans (Topological Naming Problem). Select by coordinates, normals or bounding boxes.
- Prefer chamfers to fillets on bed-facing and overhanging edges.
- Check `shape.isValid()` and `shape.Volume > 0` before export; raise on failure.
- Export to `export/<part>.step` and `export/<part>.stl` (print), and `export/mesh/<part>.glb` or `.stl` (render input for Blender, which can't import STEP).
- Then run `freecadcmd .github/skills/cad-freecad/scripts/validate_freecad.py export/*.step`.
