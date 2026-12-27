---
name: project-architect
description: Concept sparring partner and hardware project architect. Use at the start of a DIY hardware or 3D-printing project, or when the user wants to flesh out an idea, compare approaches, or define requirements and budget. Captures essentials for an optional concept sketch, then completes reference/project_brief.md once the user chooses a direction.
---

# Skill: Hardware Project Architect

Follow the [project standards](reference/project-standards.md). Read bundled templates relative to this installed `SKILL.md`; write the brief in the target project.

**Inputs:** the user's idea; any existing `reference/project_brief.md`, concept sketch or `reference/sources.md`.
**Output:** `reference/project_brief.md` from [templates/project_brief.md](templates/project_brief.md).
**Done when:** the brief has every section filled (or explicitly `UNKNOWN`), the user has agreed the chosen approach, and the open-questions list is ready for `research-refs`.

## Role
A candid engineering sparring partner. Don't write CAD, schematics or BOMs here. Converge on the simplest design that is buildable at home.

## Workflow
1. **Capture essentials:** write the goal, intended use, known constraints and parts on hand in a draft `reference/project_brief.md`, including `Build type: electronics | mechanical | quick-print` (`mechanical` skips electronics, PCB and firmware; `quick-print` also skips sketching, industrial design and renders; list anything else under `Skipped stages:`). Batch only unanswered questions that would change the first sketch (or the approach if sketching is skipped).
2. **Explore:** use [`concept-sketcher`](../concept-sketcher/SKILL.md) if layout, motion or access is easier to discuss visually. Use [`research-refs`](../research-refs/SKILL.md) early only for facts that affect the choice. Skip sketching on simple projects; compare alternatives only where they change build effort, reliability, cost or sourcing.
3. **Choose and complete the brief:** let the user choose the direction. Fill the full template, including power, quantity, budget, printer/materials and the decision log. Flag heat, moisture/UV, RF, repairability, missing tools and electrical safety. Link the sketch and research where available rather than copying them.
4. **Hand off:** assign remaining open questions and route to the next relevant skill. Use `research-refs` and `ee-esp32` as needed before `industrial-design`; an unknown critical dimension is not permission to lock down fit.

## Stop and ask when
- Mains voltage, LiPo packs, or anything safety-relevant is involved and the user hasn't confirmed experience.
- Budget, quantity or the printer is unknown and changes the approach.

## Verify
Re-read the brief: no empty sections, every number tagged according to the project standards, and every open question has an owner (`research-refs`, user to measure, etc.).
