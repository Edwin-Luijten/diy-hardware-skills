# Hardware & 3D Printing Project Standards

## Core DIY Principle
Every project in this repository must be **100% buildable at home** using:
- A standard FDM 3D printer (default envelope: 256 × 256 × 256 mm, 0.4 mm nozzle, 0.2 mm layers, PLA/PETG)
- Hand soldering (iron + solder, heat-shrink, basic hand tools)
- Off-the-shelf parts easily sourced from **AliExpress** (plus EU hobbyist shops like Tinytronics, Kiwi Electronics, or Reichelt)
- Optional custom PCBs manufactured via **PCBWay** (primary) or JLCPCB

Avoid recommending custom CNC machining, injection molding, or fine-pitch SMD reflow unless explicitly requested.

## Project Folder Layout
- `cad/` — Editable FreeCAD (`.FCStd`), Blender (`.blend`), and Python generator scripts
- `pcb/` — KiCad schematic, PCB layout, and project files (when using a custom PCB)
- `export/` — Print-ready `.step`, `.stl`, `.3mf`
- `export/pcb/` — Zipped Gerber + Drill files, BOM CSV, and Pick-and-Place CSV for PCBWay
- `reference/` — Datasheets, board dimensions, `project_brief.md`, `sources.md`, `electronics_spec.md`
- `render/` — CMF studio renders and `exploded_view.png`
- `docs/` — IKEA-style assembly diagrams (`step_01.png`… and `assembly_sheet.png`)
- Root: `README.md` (concise builder guide) and `BOM.md` (full parts list & sourcing)

## Skill Routing
Load the matching skill in `.github/skills/` before starting work:
- Idea exploration, trade-offs, requirements, project brief → `project-architect`
- Datasheets, dimensions, STEP/STL models, pinouts → `research-refs`
- Electronics, microcontrollers, wiring, breakout boards → `ee-esp32`
- Custom PCBs, KiCad, Gerbers, PCBWay/JLCPCB → `pcb-kicad`
- Enclosure, brackets, FreeCAD Python, DfAM → `cad-freecad`
- Exploded view render, CMF, IKEA line-art → `render-blender`
- Scaffolding, `README.md`, `BOM.md` → `docs-bom`
