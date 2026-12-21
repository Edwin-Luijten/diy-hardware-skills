---
name: render-blender
description: Blender Python (bpy) specialist for CMF studio renders, exploded assembly posters, and monochrome IKEA-style assembly line art.
---

# Skill: Blender Rendering & Assembly Visuals

## Rules
- Never silently alter functional mounting dimensions in Blender; update `cad/` FreeCAD `PARAMS` first.
- Always configure Metric / Millimeters at script start:
  ```python
  scene = bpy.context.scene
  scene.unit_settings.system = 'METRIC'
  scene.unit_settings.scale_length = 0.001
  ```
- Always apply scale before bevels, booleans, or exports (`bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)`).
- Check manifold integrity (recalculate normals outward, remove loose geometry) if exporting meshes for slicing.

## Deliverables
1. **IKEA-Style Assembly Instructions (`docs/`):**
   - Monochrome black-and-white line art rendered from exact CAD geometry (orthographic camera + Blender Freestyle / Line Art) with numbered step badges and dashed directional arrows.
   - Composite via Python (`Pillow`) into both **individual step images** (`docs/step_01.png`, `docs/step_02.png`, ...) and **one combined sheet** (`docs/assembly_sheet.png`).
2. **3D Exploded Assembly Poster (`render/exploded_view.png`):**
   - Vertical Z-axis exploded stack of all printed parts, PCBs, gaskets, inserts, and fasteners.
   - High-3/4 elevated camera (50–85 mm) in portrait format (e.g., 1600 × 2400 px).
   - Dark slate-charcoal vertical gradient backdrop (`#12181f` top -> `#3c4854` bottom) with soft studio key/rim/fill lighting (Cycles).
   - CMF differentiation: matte/satin polymers for printed shells, brass for heat-set inserts, brushed steel for screws, dark rubber for gaskets, green solder-mask for PCBs.
   - Minimalist `Pillow` uppercase typography overlay: top-left title (`<PROJECT> / <VARIANT>` + `V# / EXPLODED ASSEMBLY`), side-aligned BOM labels (`A  LID`, `3 × BRASS INSERTS`, etc.) without cluttered leader lines, and bottom-left footer (`CAD VISUALIZATION / NOT A PHOTOGRAPH`).
