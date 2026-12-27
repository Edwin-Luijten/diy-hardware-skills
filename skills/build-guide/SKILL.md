---
name: build-guide
description: Walk the user through a DIY hardware build one step at a time, from idea through the workbench. Use for "walk me through", "guide me", "hold my hand", "where are we?", "what's next?", "I'm new to this", or when the user returns after parts arrive or a test print finishes.
---

# Skill: Build Guide

Follow the [project standards](../project-architect/reference/project-standards.md). Work from the target project root. Replace `<SKILL_DIR>` inline with the absolute directory containing this installed `SKILL.md`.

## Coach one step at a time

1. **Run `python3 "<SKILL_DIR>/scripts/check_status.py"` first on every guided turn.** Ground progress in current handoffs, not chat memory. Read the relevant files before interpreting missing facts, `UNKNOWN` or `ESTIMATED` counts, or the `NEXT:` suggestion. A file on disk is not proof that the corresponding step passed.
2. **Ask about depth once.** If `reference/project_brief.md` doesn't record a preference, ask **Guided (beginner-friendly)** or **Concise (experienced)**, unless the user already gave a clear preference. Record `Coaching depth: Guided` or `Coaching depth: Concise` there once the brief exists; carry the answer into the initial brief if it does not yet exist. Guided mode explains unfamiliar terms and gives small, concrete bench instructions; Concise mode gives the action, acceptance check and what to report.
3. **Show a short progress map and one next action.** Say what's done, what's blocked and why. For digital work, load the named specialist's installed `SKILL.md` using the [routing list](../project-architect/reference/project-standards.md#pipeline--skill-routing); don't repeat its rules. For bench work, give an observable task and ask for one useful result: e.g. measure mounting-hole centres with calipers and report the spacing, print the coupon and report the best-fitting hole, or dry-fit the parts and report where they touch. Distinguish an action the user needs to do from work the agent can do now.
4. **Confirm scope, then skip what's irrelevant.** Record `Skipped stages: <comma-separated skill names>` in the brief. A mechanical-only build may skip `ee-esp32, pcb-kicad, firmware`; a breakout build may skip `pcb-kicad`; a simple bracket may skip `concept-sketcher, industrial-design, render-blender`. Don't skip checks for work still in scope. Check only the tools needed for the upcoming action; verify upstream versions and get approval before installing anything.
5. **Record results in the existing owning handoff.** Record measurements, ordered variants, and bench outcomes where the specialist expects them. Don't create a progress file or duplicate the handoff facts. Then rerun the inspector.

## Readiness gates

Reconfirm gates before recommending an order, final print or power-up. `READY` means evidence is recorded, not permission to act or a guarantee of safety. If inputs or scope changed, rerun the affected checks even if file timestamps haven't changed. `N/A` is for work out of scope, not an unperformed check.

| Gate | Required evidence before proceeding |
| --- | --- |
| **Order** | Confirm exact parts and clone variants in `sources.md`, including how to identify the correct variant. No critical order item may be `UNKNOWN`, estimated, assumed or untagged. Check the sourced power budget in `electronics_spec.md` if electronics are in scope. For a custom PCB, run `kicad_checks.sh` successfully and review the current fabrication exports. |
| **Print** | Before the final print, critical mating and mounting dimensions must be `VERIFIED` or `MEASURED`, `validate_freecad.FCMacro --final` must pass, and `slice_check.sh` must pass on the final parts and profiles. Record the measured tolerance coupon result in `fit_log.md`, or record the user's explicit waiver and why; don't infer a waiver from a missing file or skipped stage. A small, intentionally experimental coupon is a step toward the final-print gate, not a final print. |
| **Power-up** | Run `check_pins.py` and, unless there is explicitly no project firmware, `check_firmware_pins.py`. With power disconnected, confirm supply voltage, polarity, wiring and fusing/protection for the actual hardware. The first test is outside the enclosure; start with a suitable current-limited supply if appropriate. Never claim a powered test passed before the user reports the result. |

Record evidence as plain Markdown lines outside of code fences, in the owning handoff next to its source rows or measurements: `Label: PASS <ISO 8601 timestamp with timezone> — <specific scope, evidence or result>`. Record `FAIL` in the same format if a rerun or review fails. Use the actual check time (after the inputs and outputs exist); append newer results below prior ones. The inspector uses the last entry and treats tool evidence older than the other relevant local files as unconfirmed. It cannot detect changes within the handoff containing the evidence; replace or invalidate affected entries whenever its underlying facts change.

| Handoff | Exact labels |
| --- | --- |
| `reference/sources.md` | `Order parts reviewed` |
| `reference/electronics_spec.md` | `Power budget reviewed`, `kicad_checks.sh`, `check_pins.py`, `check_firmware_pins.py`, `Bench wiring reviewed` |
| `reference/fit_log.md` | `Critical mating dimensions reviewed`, `validate_freecad.FCMacro --final`, `Coupon results reviewed` (or `Coupon explicitly waived`), `slice_check.sh` |

## Stop and ask when

- A critical fact is missing, a specialist check fails or can't run, or a user decision changes scope, fit, spend or safety. Ask for the exact decision or evidence that unblocks the next action.
- Actual parts, wiring, voltages or measurements disagree with the handoffs. Stop before ordering, printing the final part or applying power; route to the owning specialist.

## Verify

Rerun `python3 "<SKILL_DIR>/scripts/check_status.py"` after the handoff changes. Confirm its status and next action against the actual files and specialist results. Exit 0 means inspection ran, even when gates are blocked.
