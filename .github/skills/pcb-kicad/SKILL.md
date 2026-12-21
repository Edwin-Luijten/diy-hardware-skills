---
name: pcb-kicad
description: Custom PCB design specialist for KiCad, design-for-manufacturing (DFM), and PCBWay/JLCPCB fabrication exports. Use only when designing a custom PCB rather than wiring off-the-shelf breakout modules.
---

# Skill: Custom PCB Design & Fabrication (KiCad)

## Core Philosophy
Prefer **KiCad** (open-source, industry standard) for custom carrier boards and shields. Default to **2-layer FR-4 (1.6 mm)** targeting **PCBWay** as the primary fab house (with **JLCPCB** as an optional alternative).

## DIY & Assembly Split
- **Bare Board + Hand Solder:** Use **0805** (or larger) SMD passives and standard 2.54 mm headers/JST connectors so the board is easy to hand-solder at home.
- **Partial Turnkey SMD (PCBWay):** Populate exact **MPN / Supplier / Part Number** fields on every KiCad schematic symbol to avoid quote delays or unwanted substitutions. Leave through-hole headers/connectors unpopulated (`DNP`) for home soldering—and **always manually verify the exported BOM CSV** so `DNP` parts aren't accidentally included.

## Design & Layout Rules
1. **Schematic First:** Validate power rails, decoupling capacitors (100 nF near every IC VCC pin), pull-up/pull-down resistors (e.g., ESP32 `EN`/`IO0`/strapping pins), and reverse-polarity or ESD protection on USB/external inputs.
2. **DFM Defaults (2-layer):**
   - Minimum trace width / clearance: **>= 0.15 mm (6 mil)** for signals; size power traces for current draw + margin (e.g., >= 0.5–1.0 mm for 5V/3.3V rails).
   - Continuous ground pour on the bottom layer with stitching vias where needed.
   - **RF Keep-Out:** Zero copper pours, traces, or mounting holes directly under ESP32 PCB/ceramic antennas.
3. **Mechanical Handoff:** Export a **STEP 3D model** of the populated PCB into `export/` so `cad-freecad` and `render-blender` can verify enclosure clearances and render it directly in `exploded_view.png`.

## Fabrication Checklist (`export/pcb/`)
Before ordering on PCBWay:
- ERC (Electrical Rules Check) and DRC (Design Rules Check) pass with zero unresolved errors.
- Export via **PCBWay Fabrication Toolkit for KiCad** (local zip of Gerber + Drill, BOM CSV, and Pick-and-Place/POS CSV) or standard `File -> Plot` + `Generate Drill Files` + `Fabrication Outputs`.
- Inspect the Gerber zip in KiCad's **GerbView** (or PCBWay's online viewer) and verify `DNP` exclusions and total quantities in the BOM CSV.
