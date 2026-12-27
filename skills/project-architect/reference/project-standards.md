# Hardware & 3D Printing Project Standards

## Core DIY Principle
Every project must be **100% buildable at home** with:
- An FDM printer — default 256 × 256 × 256 mm build volume, 0.4 mm nozzle, 0.2 mm layers, PLA/PETG. If the user's printer differs, record it in `reference/project_brief.md` and use that everywhere.
- Hand soldering (iron, solder, heat-shrink, basic hand tools).
- Off-the-shelf parts from **AliExpress**, plus EU hobby shops (Tinytronics, Kiwi Electronics, Reichelt).
- Optional custom PCBs from **PCBWay** (primary) or JLCPCB.

Don't propose CNC machining, injection moulding or fine-pitch SMD reflow unless the user asks.

## Truthfulness: Confidence Tags (single source of truth)
Every physical number, pin, part number, URL and capability claim carries one tag. Use the same tags in `sources.md`, `electronics_spec.md`, `design_spec.md`, CAD `PARAMS` comments, `BOM.md` and the builder README.

| Tag | Meaning | OK for final print/order? |
|---|---|---|
| `VERIFIED` | Read from an official datasheet, drawing, STEP model or vendor page **you actually opened**; cite it. | Yes |
| `MEASURED` | Measured by the user on the real part (calipers, test print). Record who/when. | Yes |
| `ESTIMATED` | Derived from photos, clone listings, forum posts or scaling. | No — measure or verify first |
| `ASSUMED` | A starting default or design choice with no source (e.g. an untested clearance). | Only for coupons/drafts |
| `UNKNOWN` | Not found. Ask the user to measure; never fill in a guess. | No |

Rules:
- Never invent dimensions, URLs, part numbers, prices or tool capabilities. When unsure write `UNKNOWN` and ask.
- A URL is `VERIFIED` only if a tool returned it in this session. Otherwise give the site plus an exact search term.
- Before a final print or PCB order, every **critical** value (mating, mounting, clearance, keep-out) must be `VERIFIED` or `MEASURED`.

## Project Folder Layout
Create these directories in the target project only as needed or when explicitly asked to scaffold them. Don't add placeholder files.

- `cad/` — FreeCAD (`.FCStd`), Blender (`.blend`) and generator scripts. Name scripts `<part>_freecad.py` and `<scene>_blender.py` and follow the script rules linked by `cad-freecad` and `render-blender`.
- `pcb/` — KiCad project (only with a custom PCB).
- `export/` — Print-ready `.step`, `.stl`, `.3mf`; `export/mesh/` for render meshes; `export/pcb/` for fab outputs.
- `reference/` — Datasheets, STEP models, `project_brief.md`, optional `concept_sketch.svg`, `sources.md`, `electronics_spec.md`, `design_spec.md`, `fit_log.md`.
- `firmware/` — ESPHome YAML or PlatformIO/Arduino project.
- `render/` — Studio renders, `exploded_view.png`.
- `docs/` — Assembly diagrams (`step_01.png`…, `assembly_sheet.png`).
- Root — `README.md` (builder guide) and `BOM.md`.

## Pipeline & Skill Routing
Load the matching installed skill before starting work. Each skill lists its inputs, outputs, verification step and when to stop and ask.

Use [`build-guide`](../../build-guide/SKILL.md) as an optional step-by-step coach across stages 1–11. It reads the actual handoffs and routes to the next specialist or bench task without adding a progress file.

Start with the idea and constraints that affect the first decision. Sketch if useful, loop through targeted research if a missing fact affects the choice, then complete the brief after the user chooses a direction. Continue with the relevant research and electronics before detailing the design. Sketching is optional and doesn't replace fit or evidence checks.

1. Idea, trade-offs, requirements, budget → `project-architect`; rough annotated layout and iteration → `concept-sketcher` *(optional, also usable directly)*
2. Datasheets, dimensions, STEP models, pinouts → `research-refs`
3. MCU/electronics selection, wiring, power, pin map → `ee-esp32`
4. Custom PCB, KiCad, Gerbers, PCBWay/JLCPCB *(optional)* → `pcb-kicad`
5. Look and feel, ergonomics, colours/finishes, part splits → `industrial-design`
6. Enclosure geometry, FreeCAD Python, DfAM → `cad-freecad`
7. Tolerance coupons, test-print measurements, PARAMS updates → `fit-check`
8. Print orientation, supports, slicer profiles → `print-prep`
9. ESPHome / Arduino / PlatformIO code → `firmware`
10. Renders, exploded view, IKEA-style line art → `render-blender`
11. Scaffolding, `README.md`, `BOM.md` → `docs-bom`

## Working Rules
- **Close the loop:** finish each skill by running its check (scripts in the skill's `scripts/` folder or the named CLI) and report pass/fail. If a tool isn't installed, say which check was skipped; don't claim it passed.
- Read the upstream hand-off files instead of re-asking questions they already answer.
- Before installing any tool or package, tell the user the candidate version and ask.
- Resolve bundled files relative to the installed `SKILL.md` (or the file that links them). Run tools from the target project root using absolute paths to bundled scripts and profiles. Command examples write `<SKILL_DIR>` for the skill's installed directory: substitute the absolute path inline in each command, because shell variables don't persist between agent shell calls. Keep project inputs and outputs in the target project, not the plugin.
