---
name: research-refs
description: Hardware research and reference gathering. Use for a targeted question during concept sketching, after the project brief, or whenever you need a datasheet, pinout, mechanical drawing, mounting-hole pattern, board dimensions, KiCad footprint, or STEP/STL model for an off-the-shelf part. Downloads sources into reference/ and writes reference/sources.md with confidence tags.
---

# Skill: Component Research & References

Follow the [project standards](../project-architect/reference/project-standards.md). Run commands from the target project root; set `SKILL_DIR` to the absolute directory containing this installed `SKILL.md` and resolve bundled files there.

**Inputs:** an open question from the user, `reference/project_brief.md` or a concept sketch. A draft brief is enough for a targeted lookup.
**Outputs:** `reference/sources.md` from [templates/sources.md](templates/sources.md); downloaded datasheets/STEP files in `reference/` (`reference/datasheets/`, `reference/models/`).
**Done when:** a targeted lookup records the requested fact or a measurement request in `reference/sources.md`. For full research, every part in the brief has a row, every critical dimension is `VERIFIED`, `MEASURED` or `UNKNOWN` (with a measurement request), and open questions are answered or carried forward.

## Core rule
Never take dimensions, pinouts or hole spacing from memory. Use the confidence tags in the project standards. If you can't find a value, write `UNKNOWN` and ask the user to measure the part they have — don't estimate silently.

## Where to look (in order)
1. Manufacturer product page, datasheet, mechanical drawing, GitHub/wiki (often includes official STEP files).
2. Distributor pages (Mouser, DigiKey, LCSC) for datasheets and drawings.
3. Model libraries: KiCad 3D package library, SnapMagic/Ultra Librarian, GrabCAD, Printables. Community models are `ESTIMATED` until checked against a datasheet or calipers.
4. AliExpress listings and forums: only for clone variants and gotchas; values from them are `ESTIMATED`.

## Rules
- **Download, don't just link.** Save each datasheet/STEP with `python3 "$SKILL_DIR/scripts/fetch_ref.py" <url> reference/datasheets/<file>`. It records URL, date, size and SHA-256 in `reference/sources.md`. If the download fails (login wall, JS page), record the URL and say so.
- **Clones are separate rows.** AliExpress variants of the same board (e.g. different USB connector, hole spacing, antenna, board colour or chip revision) get their own row, with the marking/photo cue that identifies them. Ask the user which one they have.
- **Cite every number** with the document and page/figure it came from.
- **Check a STEP model's bounding box against the datasheet** (see the [`cad-freecad` validator's `--spec` option](../cad-freecad/SKILL.md#verify-run-every-time)). A mismatch means the model or the datasheet reading is wrong.
- Record the answer in the "Answered Questions" table and link it from the brief if applicable. Return to `concept-sketcher` if the answer was needed to compare layouts.

## Stop and ask when
- A critical value is `UNKNOWN` or only `ESTIMATED`: list exactly what to measure, where, and with what tool.
- Several clone variants exist and you can't tell which one the user has.

## Verify
- Every downloaded file listed in `sources.md` exists in `reference/`.
- No row has a dimension without a tag and a source.
