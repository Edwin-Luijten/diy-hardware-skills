---
name: render-blender
description: Headless Blender (bpy) renders of the real CAD exports — product/studio shots, exploded-view posters, CMF colour previews, and monochrome IKEA-style assembly line art for docs. Use when the user asks for a render, hero image, exploded view, assembly diagram, step images, instruction sheet, colour/material preview, or anything in render/ or docs/. Never invents or edits geometry.
---

# Skill: Blender Renders & Assembly Visuals

Follow the [project standards](../project-architect/reference/project-standards.md) and [Blender script rules](reference/script-rules.md). Run commands from the target project root; set `SKILL_DIR` to the absolute directory containing this installed `SKILL.md` and resolve bundled files there.

**Inputs:** meshes from `cad-freecad` in `export/mesh/` (GLB/STL/OBJ/PLY — Blender has no STEP import), CMF table in `reference/design_spec.md`, part letters from `BOM.md`.
**Outputs:** `render/exploded_view.png`, optional `render/<name>.png` studio shots; `docs/step_01.png`… and `docs/assembly_sheet.png`; scene scripts as `cad/<scene>_blender.py`.
**Done when:** every output passes `check_images.py` and the per-part sizes printed at import match the CAD bounding boxes.

## Truth rule
Render only what CAD exported. If a part is missing or looks wrong, fix it in FreeCAD and re-export; don't model it in Blender. Images must be labelled as CAD visualisation, not photos.

## Workflow
1. Make sure the meshes are fresh: re-run the FreeCAD scripts if any `PARAMS` changed.
2. Render with the reusable script (written for Blender 4.2+; only tested on 5.2 LTS):
   ```sh
   blender -b --factory-startup --python-exit-code 1 -P "$SKILL_DIR/scripts/render_blender.py" -- \
     --parts "export/mesh/*" --mode exploded --out render/exploded_view.png --size 1600x2400
   blender -b --factory-startup --python-exit-code 1 -P "$SKILL_DIR/scripts/render_blender.py" -- \
     --parts "export/mesh/*" --mode studio --out render/hero.png --size 2400x1600
   blender -b --factory-startup --python-exit-code 1 -P "$SKILL_DIR/scripts/render_blender.py" -- \
     --parts export/mesh/base.glb export/mesh/pcb.glb --mode lineart --stack --out docs/step_01.png --size 1600x1200
   ```
   For a project-specific scene, copy it to `cad/<scene>_blender.py` and edit there.
   - `exploded`/`studio`: Cycles if available, else EEVEE; CMF colours/finishes from `design_spec.md` (table columns `Mesh file`, `Colour (hex)`, `Finish`); dark slate background (`--background`), 3-point area lights scaled to the model.
   - `lineart`: white emissive fill + Freestyle black lines, orthographic camera. Grease Pencil Line Art (object type `GREASEPENCIL`, modifier `LINEART` since 4.3) is an alternative when you need editable strokes; Freestyle is simpler headless.
   - One step image per assembly step: pass only the parts present at that step.
3. **Overlays** (titles, part letters, step badges, arrows, "CAD VISUALIZATION / NOT A PHOTOGRAPH" footer) and the combined `docs/assembly_sheet.png`: composite with Pillow if it's installed. If not, ask the user before installing it.

## Version notes
- EEVEE's engine id is `BLENDER_EEVEE_NEXT` in 4.2–4.x and `BLENDER_EEVEE` in 5.0+ ([4.2 API](https://docs.blender.org/api/4.2/bpy.types.RenderSettings.html), [5.0 API](https://docs.blender.org/api/5.0/bpy.types.RenderSettings.html)); the script picks whichever exists.
- Scene unit scale is 0.001 (1 BU = 1 mm). The glTF importer converts metres to scene units; STL/OBJ/PLY arrive as mm. Light power therefore scales with model size² (handled in the script).
- An empty factory scene has no Freestyle linestyle; without one Blender reports "strokes set empty" (handled in the script).

## Verify
```sh
python3 "$SKILL_DIR/scripts/check_images.py" --size 1600x2400 render/exploded_view.png
python3 "$SKILL_DIR/scripts/check_images.py" docs/step_*.png docs/assembly_sheet.png
```
The render script also self-checks size and blankness and exits 1 on failure. Then open one image and look at it: parts present, colours right, nothing clipped.

## Stop and ask when
- `design_spec.md` has no CMF table (ask, or render neutral grey and say so).
- A part in the BOM has no exported mesh.
