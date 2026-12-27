---
name: industrial-design
description: Industrial design for FDM-printed products — form language, proportions, radius/chamfer system, parting lines and part splits, hidden screws and seams, cable exits, button/LED/label placement, ergonomics, mounting, and colour/material/finish (filament colours, silk/matte, multi-colour, textured plates). Use after research-refs/ee-esp32 and before cad-freecad, or when the user asks how the product should look or feel, wants it to look less "3D printed", or asks about colours, finishes, branding or usability.
---

# Skill: Industrial Design for FDM

Follow the [project standards](../project-architect/reference/project-standards.md). Read bundled templates relative to this installed `SKILL.md`; write the design spec in the target project.

**Inputs:** `reference/project_brief.md`, the chosen concept sketch if any, `reference/electronics_spec.md` (envelopes, connectors, keep-outs, LEDs/buttons), `reference/sources.md`.
**Output:** `reference/design_spec.md` from [templates/design_spec.md](templates/design_spec.md). `cad-freecad` builds it, `print-prep` orients it, `render-blender` colours it.
**Done when:** every section is filled or marked `UNKNOWN`, the FDM checklist is ticked, the user agreed the direction, and a mock-up print is recommended.

## Principles
1. **One form language.** Pick a small set of radii/chamfers and reuse them. Consistent edges read as designed; random ones read as hobby. Fillets on top edges, chamfers on bed-facing edges.
2. **Proportions from the inside out.** Start from the electronics envelopes and the real clearances, then make the outer size deliberate (aligned faces, even margins), not just "box + wall".
3. **Deliberate seams.** Put parting lines where a step, groove or reveal hides the layer-line mismatch. Splits follow print orientation: each piece gets its cosmetic face up or on the plate, no supports on visible faces, layer lines along the long, visible direction.
4. **Hide hardware.** Screws from the bottom or behind a removable cover/feet; inserts in the hidden half; cable exits at the back with strain relief; vents as a pattern that also reads as detail.
5. **Usability.** Buttons where the hand naturally is and reachable without lifting the device; LEDs visible from the use position (light pipes or thin walls); labels embossed/debossed or multi-colour, sized for the nozzle; stable footprint (rubber feet), wall-mount keyhole if needed.
6. **Colour, material, finish.** Choose filament type and colour per part (matte PLA hides layer lines better than gloss; silk shows them; dark colours hide flaws more than light ones — confirm on the mock-up rather than trusting these generalisations). Two-colour via filament swap at a layer, AMS/MMU, or separate parts. Textured PEI gives a finished bottom/face. Record real filament names when known; hex values are render approximations.
7. **FDM reality.** Every decision must print on the user's printer: overhangs, bridges, minimum feature size, build volume. If a look needs supports on a visible face, change the look.

## Workflow
1. Develop the direction the user chose. If none is chosen, agree one before detailing the spec; offer alternatives only where a trade-off is still open. A sketch is not evidence of dimensions or fit.
2. Fill `design_spec.md`: form, radius system, splits/seams, fasteners, interaction, CMF table (with the `Mesh file` names `cad-freecad` will export).
3. Recommend a **low-detail mock-up print** (fast profile, no inserts) to check size, grip, reach and readability before detailed CAD.

## Verify
- Re-read against `electronics_spec.md`: every connector reachable, antenna keep-out free of metal and seams with fasteners, buttons aligned to switch positions.
- Tick the FDM checklist in the template. Anything unchecked needs a reason.

## Stop and ask when
- The user hasn't chosen between directions.
- A colour/finish depends on filament the user doesn't have (ask what they own).
