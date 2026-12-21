---
applyTo: "cad/**/*blender*.py"
---

# Blender Python (`bpy`) Script Rules
- Always set scene units to Metric / Millimeters at script start (`scene.unit_settings.system = 'METRIC'`, `scene.unit_settings.scale_length = 0.001`).
- Always apply scale (`bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)`) before beveling, booleaning, or exporting.
- Prefer non-destructive modifiers (`BEVEL`, `BOOLEAN`, `SOLIDIFY`, `SUBSURF`) over fragile manual vertex edits.
- Never silently alter functional mounting dimensions in Blender; update `cad/` FreeCAD `PARAMS` first.
