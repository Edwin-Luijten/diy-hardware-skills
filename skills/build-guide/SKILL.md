---
name: build-guide
description: Walk the user through a DIY hardware build one step at a time, from idea through the workbench. Use for "walk me through", "guide me", "hold my hand", "where are we?", "what's next?", "I'm new to this", or when the user returns after parts arrive or a test print finishes.
---

# Skill: Build Guide

Follow the [project standards](../project-architect/reference/project-standards.md). Work from the target project root. Replace `<SKILL_DIR>` inline with the absolute directory containing this installed `SKILL.md`.

## Coach one step at a time

1. **Run `python3 "<SKILL_DIR>/scripts/check_status.py"` first on every guided turn.** Ground progress in current handoffs, not chat memory. It also runs the fast offline checkers whose inputs exist (`check_pins.py`, `check_firmware_pins.py`, `check_sketch.py`, `check_images.py`, `check_docs.py`) and prints a `CHECK` line for each. Read the relevant files before interpreting missing facts, `UNKNOWN` or `ESTIMATED` counts, or the `NEXT:` suggestion. A file on disk is not proof that the corresponding step passed.
2. **Ask about depth once.** If `reference/project_brief.md` doesn't record a preference, ask **Guided (beginner-friendly)** or **Concise (experienced)**, unless the user already gave a clear preference. Record `Coaching depth: Guided` or `Coaching depth: Concise` there once the brief exists; carry the answer into the initial brief if it does not yet exist. Guided mode explains unfamiliar terms and gives small, concrete bench instructions; Concise mode gives the action, acceptance check and what to report.
3. **Show a short progress map and one next action.** Say what's done, what's blocked and why. For digital work, load the named specialist's installed `SKILL.md` using the [routing list](../project-architect/reference/project-standards.md#pipeline--skill-routing); don't repeat its rules. For bench work, give an observable task and ask for one useful result: e.g. measure mounting-hole centres with calipers and report the spacing, print the coupon and report the best-fitting hole, or dry-fit the parts and report where they touch. Distinguish an action the user needs to do from work the agent can do now.
4. **Confirm the build type; the rest follows.** Record `Build type: electronics | mechanical | quick-print` in the brief (default `electronics`). `mechanical` skips `ee-esp32, pcb-kicad, firmware`; `quick-print` (a printed part with nothing to buy or wire) also skips `concept-sketcher, research-refs, industrial-design, render-blender`. Optional stages such as `pcb-kicad`, `concept-sketcher` and `render-blender` never block when unused, so don't ask the user to list stages. Don't skip checks for work still in scope. Check only the tools needed for the upcoming action; verify upstream versions and get approval before installing anything.
5. **Record results in the existing owning handoff.** Record measurements, ordered variants, and bench outcomes where the specialist expects them. Don't create a progress file or duplicate the handoff facts. Then rerun the inspector.

## Readiness gates

Reconfirm gates before recommending an order, final print or power-up. `READY` means evidence is recorded, not permission to act or a guarantee of safety. If inputs or scope changed, rerun the affected checks and append a new result. `N/A` is for work out of scope, not an unperformed check.

| Gate | Required evidence before proceeding |
| --- | --- |
| **Order** | Confirm exact parts and clone variants in `sources.md`, including how to identify the correct variant. No critical order item may be `UNKNOWN`, estimated, assumed or untagged. Check the sourced power budget in `electronics_spec.md` if electronics are in scope. For a custom PCB, run `kicad_checks.sh` successfully and review the current fabrication exports. |
| **Print** | Before the final print, critical mating and mounting dimensions must be `VERIFIED` or `MEASURED`, `validate_freecad.FCMacro --final` must pass, and `slice_check.sh` must pass on the final parts and profiles. Record the measured tolerance coupon result in `fit_log.md`, or record the user's explicit waiver and why; don't infer a waiver from a missing file or skipped stage. A small, intentionally experimental coupon is a step toward the final-print gate, not a final print. |
| **Power-up** | The Power Budget table in `electronics_spec.md` has sourced or measured currents with no `UNKNOWN` or `ESTIMATED` rows, and `Power budget reviewed` passes. `check_pins.py` and, unless firmware is out of scope, `check_firmware_pins.py` must pass (the inspector runs both). With power disconnected, confirm supply voltage, polarity, wiring and fusing/protection for the actual hardware. The first test is outside the enclosure; start with a suitable current-limited supply if appropriate. Never claim a powered test passed before the user reports the result. |

Slow tools and bench work are recorded by hand as one plain Markdown line in the owning handoff, outside code fences, for example `Bench wiring reviewed: PASS - 3.3 V checked, no shorts` or `slice_check.sh: PASS 2026-12-27 - 42 g`. A bullet, a date and a note are optional; `PASS`/`FAIL` is case-insensitive. Append a new line after each rerun: the last line for a label counts, so a later `FAIL` blocks. If a dated line is older than a file it depends on, the inspector prints a `WARN` to re-verify rather than blocking; `git` checkouts change file times, so use judgment. A `WARN` that a part was sliced with the bundled check-only profiles means re-slicing with the user's printer profiles before the final print.

| Handoff | Labels |
| --- | --- |
| `reference/sources.md` | `Order parts reviewed` |
| `reference/electronics_spec.md` | `Power budget reviewed`, `kicad_checks.sh`, `Bench wiring reviewed` |
| `reference/fit_log.md` | `Critical mating dimensions reviewed`, `validate_freecad.FCMacro --final`, `Coupon results reviewed` (or `Coupon explicitly waived`), `slice_check.sh` |

Unresolved tags still block regardless of these lines: `UNKNOWN` in `sources.md`, `electronics_spec.md` or `BOM.md` blocks the order gate, and `UNKNOWN`/`ESTIMATED` in `design_spec.md` blocks the print gate.

## Stop and ask when

- A critical fact is missing, a specialist check fails or can't run, or a user decision changes scope, fit, spend or safety. Ask for the exact decision or evidence that unblocks the next action.
- Actual parts, wiring, voltages or measurements disagree with the handoffs. Stop before ordering, printing the final part or applying power; route to the owning specialist.

## Verify

Rerun `python3 "<SKILL_DIR>/scripts/check_status.py"` after the handoff changes. Confirm its status and next action against the actual files and specialist results. Exit 0 means inspection ran, even when gates are blocked.
