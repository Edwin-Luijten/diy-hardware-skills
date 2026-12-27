---
name: concept-sketcher
description: Sketch a DIY hardware idea together before detailed design. Use when the user wants to sketch, visualize a rough concept, compare physical arrangements, revise an early layout, or turn a reference photo into a rough concept. Produces an annotated, not-to-scale blueprint-style SVG without locking down dimensions or making CAD.
---

# Skill: Concept Sketcher

Follow the [project standards](../project-architect/reference/project-standards.md).

**Inputs:** the user's idea and the current decision; read `reference/project_brief.md` and `reference/sources.md` if they exist. A completed brief is not required.
**Output:** `reference/concept_sketch.svg` in the target project; create a second SVG (`reference/concept_sketch_alt.svg`) only if a meaningful trade-off needs a side-by-side comparison. Start from [templates/blueprint_sketch.svg](templates/blueprint_sketch.svg), resolved relative to this installed `SKILL.md`; write the copy to the project, never to the plugin.

## Sketch together
1. Identify what the sketch should help decide. Ask only questions that would change the first sketch. Use the user's known parts and constraints; defer details that do not affect the choice.
2. Draw one rough, annotated SVG in the blueprint style below, using only views that clarify the decision. Mark proposed arrangements `ASSUMED` and missing facts `UNKNOWN`; don't infer real dimensions from the drawing.
3. Show the sketch and ask for feedback on the decision. Revise the existing SVG in place. If an unknown could reverse the choice, ask for the specific measurement or use [`research-refs`](../research-refs/SKILL.md) for that fact, then return to the sketch. Don't treat preference for a layout as proof it fits.
4. Once the user chooses a direction, hand off to [`project-architect`](../project-architect/SKILL.md) to complete the brief. Link the sketch in the brief; keep choices and open questions in the brief and measured/vendor facts in `reference/sources.md`. Refer back to those files instead of copying dimensions into the SVG. [`industrial-design`](../industrial-design/SKILL.md) develops the chosen direction into a design spec after the relevant research and electronics work.

For simple projects, skip the sketch when it won't change a decision. The user can also invoke this skill directly. A sketch isn't a design spec, a CAD model, or a substitute for verification before printing or ordering.

## Blueprint style
Every sketch uses this one style; don't offer alternatives.
- **Ground:** deep blueprint blue background (`#123f73`) with a faint minor and major grid and a thin inset border.
- **Lines:** pale, high-contrast ink (`#e8f1ff`) with a clear weight hierarchy: heaviest for silhouettes, medium for inner edges, thinnest and faint for construction, projection lines and leaders.
- **Dashes:** dashed lines for alternate positions, motion paths (with an arrowhead), and hidden or inferred geometry.
- **Labels:** short leaders and small uppercase labels; a lighter blue (`#a9c4ec`) for evidence tags and view names. The drawing dominates; keep text to labels, one decision question and one assumptions/unknowns line.
- **Honesty:** show **SCHEMATIC · NOT TO SCALE** under the title. Tag uncertain items `ASSUMED` or `UNKNOWN`. Never add dimensions, tolerances, specifications or a precision title block.

## Choose views by the decision
- Front ¾ from the user's side: reach, screen or face, overall proportions.
- Rear ¾: pivots, cable exits and slack, rear access.
- Elevated ¾ or plan: footprint, horizontal sweep or rotation, desk clearance.
- Orthographic elevation or plan when alignment and profile are clearer than perspective.

Use one consistent model across views: the same parts, proportions, pivot and cable topology. Show one to three views; label each.

## Reference photos
Use a photo only as a visual reference for form. Never embed or trace it, and don't reproduce logos, branding or product names in the drawing. Draw only what is visible; label inferred or hidden features as such, and leave geometry the photo can't show dashed or blank rather than guessing.

## Check before showing
Run `python3 "<SKILL_DIR>/scripts/check_sketch.py" reference/concept_sketch.svg` from the project root (replace `<SKILL_DIR>` with this installed skill's absolute directory). It fails on invalid SVG, a missing `viewBox` or NOT TO SCALE label, and metric dimension callouts such as `120 mm`.

Open the SVG if a preview is available, for example in the Browser canvas with a `file://` URL to the project copy. The Browser can cache file URLs; if an edit doesn't appear, reopen the page, reload it, or preview a fresh temporary copy. The project SVG stays the canonical file. Check that labels are readable and unclipped, the open decision is clear, and no callout implies a fit or dimension you haven't verified.
