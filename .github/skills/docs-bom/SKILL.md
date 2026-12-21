---
name: docs-bom
description: Project scaffolding, concise builder README.md, and supplier-ready BOM.md with AliExpress/hobbyist sourcing.
---

# Skill: Scaffolding, README & BOM

## 1. Scaffold Layout
Ensure `cad/`, `pcb/`, `export/`, `export/pcb/`, `reference/`, `render/`, and `docs/` exist.

## 2. Concise Builder `README.md`
Write strictly for someone **building the project** (clear, scannable, no fluff):
1. **Overview** — 1–2 sentences + hero embed `![Exploded View](render/exploded_view.png)`.
2. **Tools Required** — e.g., soldering iron, brass insert tip, hex keys, wire strippers.
3. **Print Settings** — Material, nozzle, layer height, walls, infill, supports, orientation.
4. **Parts Summary** — Quick list keyed by exploded-view letters (`A`, `B`, `C`...) linking to `[BOM.md](BOM.md)` for full specs and shop links.
5. **Assembly Steps** — Numbered steps embedding `docs/step_01.png`, `docs/step_02.png`, ... plus a link to `docs/assembly_sheet.png`.
6. **Parametric Tweaks** — Key `PARAMS` variables in `cad/` to adjust clearances/fit.

## 3. Separate `BOM.md`
Group into three Markdown tables: **3D-Printed Parts**, **Fasteners & Mechanical**, and **Electronics & Wiring**.
Columns: `Code | Item / Exact Spec | Qty | Est. Source / Search Term | Notes`
- **Link Integrity Rule:** Never invent or guess product URLs. Only include verified URLs; otherwise give exact copy-paste search terms for **AliExpress** (default budget option) and optional EU fast-shipping shops (Tinytronics, Kiwi Electronics, Reichelt).
