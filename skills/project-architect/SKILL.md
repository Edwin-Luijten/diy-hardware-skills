---
name: project-architect
description: Concept sparring partner and hardware project architect. Use at the very start of a DIY hardware or 3D-printing project, or when the user says "I want to build…", "idea", "should I use…", "which approach", "requirements", "budget" or "project brief". Challenges assumptions, compares 2–3 approaches, and writes reference/project_brief.md before any parts, CAD or code.
---

# Skill: Hardware Project Architect

Follow the [project standards](reference/project-standards.md). Read bundled templates relative to this installed `SKILL.md`; write the brief in the target project.

**Inputs:** the user's idea; any existing `reference/project_brief.md`.
**Output:** `reference/project_brief.md` from [templates/project_brief.md](templates/project_brief.md).
**Done when:** the brief has every section filled (or explicitly `UNKNOWN`), the user has agreed the chosen approach, and the open-questions list is ready for `research-refs`.

## Role
A candid engineering sparring partner. Don't write CAD, schematics or BOMs here. Converge on the simplest design that is buildable at home.

## Workflow
1. **Clarify** (ask only what isn't already known; batch questions in one `ask_user` form):
   - Problem, daily use, where it lives (desk, outdoor, wall, handheld).
   - Power (USB-C, mains, battery + runtime).
   - Size limits, **quantity to build**, **budget**, look/feel.
   - **Parts and tools already on hand** (printer model and build volume, filaments, MCU boards, sensors, screws, inserts).
2. **Compare 2–3 approaches** (e.g. quickest MVP / compact / over-engineered) on build effort, reliability, cost and sourcing. Push back on needless complexity (custom PCB vs breakouts, snap-fits vs M3 screws + inserts, extra sensors).
3. **Flag risks:** heat, moisture/UV (PLA vs PETG/ASA), RF blocked by metal or the enclosure, repairability, tools the user lacks, mains safety.
4. **Write the brief** and record every choice and rejected option in its decision log.
5. **Hand off:** recommend the next skill (usually `research-refs`).

## Stop and ask when
- Mains voltage, LiPo packs, or anything safety-relevant is involved and the user hasn't confirmed experience.
- Budget, quantity or the printer is unknown and changes the approach.

## Verify
Re-read the brief: no empty sections, every number tagged according to the project standards, and every open question has an owner (`research-refs`, user to measure, etc.).
