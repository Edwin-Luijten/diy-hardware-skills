---
applyTo: "cad/**/*blender*.py"
---

# Blender Python (`bpy`) Script Rules
(Deliverables and art direction live in `.github/skills/render-blender/SKILL.md`; these are the per-script rules.)

- Must run headless: `blender -b --factory-startup -P cad/<scene>_blender.py --python-exit-code 1 -- <args>`. Read script args after `--` in `sys.argv`.
- Import only meshes exported from CAD (`export/mesh/*.glb|.stl|.obj`). Never model or resize functional geometry in Blender; change FreeCAD `PARAMS` and re-export.
- Set Metric / millimetres at the start (`unit_settings.system = 'METRIC'`, `scale_length = 0.001`). CAD exports are in mm, so imported objects are in mm.
- Apply scale (`bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)`) before bevels, booleans or exports.
- Prefer non-destructive modifiers over manual vertex edits.
- Engine names differ between versions (EEVEE is `BLENDER_EEVEE_NEXT` in 4.2–4.x and `BLENDER_EEVEE` again in 5.x). Pick from what exists at runtime; don't hard-code one.
- Take colours/materials from `reference/design_spec.md`.
- After rendering, run `.github/skills/render-blender/scripts/check_images.py` on the outputs.
