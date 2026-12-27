---
name: fit-check
description: Turn tolerance coupons and test prints into MEASURED fit values. Use when the user has printed a coupon or test part, reports that something is too tight or loose, gives caliper measurements, or asks to calibrate clearances, insert holes, press/slip fits or screw holes for their printer. Records results in reference/fit_log.md and updates CAD PARAMS.
---

# Skill: Fit Check & Calibration

Follow the [project standards](../project-architect/reference/project-standards.md). Read bundled templates relative to this installed `SKILL.md`; write the fit log in the target project.

**Inputs:** coupon/test-print results from the user, `reference/fit_log.md`, `cad/*_freecad.py` PARAMS.
**Outputs:** `reference/fit_log.md` from [templates/fit_log.md](templates/fit_log.md); updated PARAMS values with `# MEASURED reference/fit_log.md#<row>` tags.
**Done when:** each critical fit in PARAMS is `MEASURED` for the current printer/material/orientation, and the parts were re-exported and re-validated.

## Workflow
1. **Make coupons** for each critical fit with [`cad-freecad`'s coupon generator](../cad-freecad/SKILL.md#tolerance-coupons) (insert holes, screw holes, pin/peg fits, lid slip fit). Print them in the **final material, colour and orientation** — all three change the result.
2. **Ask for results** in one `ask_user` form: which hole number fits best, which are too tight/loose, optional caliper readings. Don't guess results the user didn't give.
3. **Record** every result row in `fit_log.md`, including printer, slicer and profile.
4. **Update PARAMS**: set the value, retag `MEASURED`, cite the fit-log row. Apply a value only to the same printer/material/orientation it was measured on.
5. **Re-run** the part scripts and [`cad-freecad`'s validator](../cad-freecad/SKILL.md#verify-run-every-time) (with `--final` when the user wants the final print).
6. **After a full test print**, log measured vs design dimensions and fix the cause in CAD (not by scaling in the slicer).

## Rules
- One change at a time; reprint the coupon if the profile, nozzle or material changes.
- If the best fit is at the end of the coupon range, the range was wrong: make a new coupon centred on that end.
- Printed holes can come out different from the modelled size; record both modelled and measured values rather than "correcting" silently.

## Stop and ask when
- Results are ambiguous (e.g. two adjacent holes both "fine"): ask which one to use and why (insert pull-out vs easy assembly).
