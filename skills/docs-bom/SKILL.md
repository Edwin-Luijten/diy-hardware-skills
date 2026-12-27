---
name: docs-bom
description: Project scaffolding plus the builder-facing README.md and supplier-ready BOM.md. Use when starting a new project folder, or when the user asks for a README, build guide, instructions, parts list, BOM, shopping list or shopping carts, grouping parts per shop, sourcing, AliExpress/Tinytronics/Reichelt links, or "document this project". Checks that every linked image exists and every BOM row has a verified link or a search term.
---

# Skill: Scaffolding, README & BOM

Follow the [project standards](../project-architect/reference/project-standards.md). Run commands from the target project root; in commands, replace `<SKILL_DIR>` with the absolute directory containing this installed `SKILL.md`.

**Inputs:** all hand-off files in `reference/`, `export/` part list, `render/` and `docs/` images, `reference/fit_log.md` and `print-prep` results (tested settings).
**Outputs:** folder scaffold when requested; `README.md` from [templates/README.md](templates/README.md); `BOM.md` from [templates/BOM.md](templates/BOM.md).
**Done when:** `check_docs.py` passes.

## 1. Scaffold
Create target project directories (`cad/`, `pcb/`, `export/`, `export/mesh/`, `export/pcb/`, `reference/`, `firmware/`, `render/`, `docs/`) as needed for files or when explicitly asked to scaffold them. Don't add placeholder files. Copy hand-off templates from the owning skills only when that skill runs.

## 2. README.md (for the person building it)
Overview + exploded view, tools, print settings, parts summary keyed by BOM codes, numbered assembly steps with `docs/step_NN.png`, firmware flashing in 2–3 lines, and which `PARAMS` to tweak for fit. Short and scannable.
- **Print settings** carry a Status: `tested` (printed and fitted; say on which printer and when) or `suggested` (not yet printed).
- Don't link images that haven't been rendered yet; render first or leave the step text-only.

## 3. BOM.md
Three tables: 3D-printed parts, fasteners & mechanical, electronics & wiring. Purchasable rows have `Source | Tag | Checked | Price (date)` columns.
- **Links:** include a URL only if a tool opened it this session (`VERIFIED`, with the date in `Checked`). Otherwise write `Search: <exact term>` for AliExpress, plus an EU shop (Tinytronics, Kiwi Electronics, Reichelt) where useful. Never construct shop URLs.
- **Specs:** exact, matching `sources.md` (e.g. insert OD × length and hole size, not "M3 insert").
- **Prices:** optional; only with the date seen, e.g. `€2.10 (2026-12-22)`.
- Carry `ESTIMATED`/`ASSUMED` tags through; the builder needs to know what's unconfirmed.
- **Order column (optional):** `BUY` (default, blank means `BUY`) or `HAVE` for parts already on hand (from the brief's parts list). `HAVE` rows need no source and are never put in a cart.
- **Shopping Carts (optional):** group the `BUY` rows into as few consumer/hobby shops as practical to cut shipping, e.g. one EU hobby shop (Tinytronics, Kiwi Electronics, Reichelt) for fast or critical parts and one AliExpress Choice cart for bulk fasteners and passives. Avoid company-only or high-minimum distributors unless the user asks. Per cart, record pack sizes (`need 4, buy 50-pack`) and the clone/variant cue from `sources.md`. Sum only dated, checked prices and add `+ shipping`; never guess shipping or totals.

## Verify
```sh
python3 "<SKILL_DIR>/scripts/check_docs.py"            # offline checks
python3 "<SKILL_DIR>/scripts/check_docs.py" --online   # also fetch each URL
```
Shops often return 403 to scripts; treat that as "check by hand", not as verified.

## Stop and ask when
- A part has no exact spec in `sources.md`/`electronics_spec.md` — go back to `research-refs` rather than writing a vague BOM line.
