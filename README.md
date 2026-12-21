# DIY Hardware & 3D Printing Skills Template

Drop the `.github/` folder and `.gitignore` into any hardware/3D-printing repository to give GitHub Copilot (and other `SKILL.md`-compatible agents) a modular, DIY-focused engineering workflow.

## Recommended Pipeline
`project-architect` → `research-refs` → `ee-esp32` → `pcb-kicad` *(optional)* → `cad-freecad` → `render-blender` → `docs-bom`

## What's Included
- `.gitignore` — Clean rules for FreeCAD, Blender, KiCad, Python, and OS noise.
- `.github/copilot-instructions.md` — Repo-wide DIY rules, folder layout, and skill routing.
- `.github/instructions/freecad.instructions.md` — Automatic path-scoped rules for FreeCAD scripts.
- `.github/instructions/blender.instructions.md` — Automatic path-scoped rules for Blender scripts.
- `.github/skills/project-architect/SKILL.md` — Sparring partner for trade-offs, requirements, and project briefs.
- `.github/skills/research-refs/SKILL.md` — Component datasheets, official 3D models, and verified dimensions.
- `.github/skills/ee-esp32/SKILL.md` — General DIY electronics, antenna/sensor keep-out, and soldering checks.
- `.github/skills/pcb-kicad/SKILL.md` — KiCad custom PCB design and PCBWay-first fabrication exports.
- `.github/skills/cad-freecad/SKILL.md` — Parametric FreeCAD Python + DfAM standards.
- `.github/skills/render-blender/SKILL.md` — Exploded view studio poster + IKEA-style line-art steps.
- `.github/skills/docs-bom/SKILL.md` — Project scaffolding, concise builder `README.md`, and `BOM.md`.
