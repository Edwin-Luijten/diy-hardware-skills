---
name: research-refs
description: Hardware research and reference-gathering specialist. Use at the start of a project to find datasheets, mechanical drawings, verified dimensions, KiCad footprints, and existing STEP/STL 3D models for off-the-shelf components.
---

# Skill: Component Research & Reference Gathering

## Core Principle
Never guess or rely on memory for physical dimensions, pinouts, or mounting hole spacing. Gather authoritative sources into `reference/` before `ee-esp32` or `cad-freecad` begins.

## What to Look For (Priority Order)
1. **Official Product Pages, Datasheets & Docs:** Check the manufacturer's or distributor's product page, wiki, or GitHub repo first—many provide exact mechanical drawings, PDFs, and official **3D CAD models (`.step`/`.iges`/`.stl`)** directly alongside the datasheet.
2. **Third-Party CAD & EDA Repositories (Fallback):** If no official 3D model is provided, check **GrabCAD**, **SnapMagic / Ultra Librarian**, **Printables**, **KiCad's 3D package library**, or community GitHub repos.
3. **CAD/EDA Footprints:** Existing KiCad symbols/footprints (`.kicad_sym`, `.kicad_mod`) if designing a custom PCB.
4. **Community Gotchas:** Known board revision differences (e.g., clone vs. original hole spacing or shifted USB-C ports common on AliExpress variants).

## Output Format (`reference/sources.md`)
Save all findings in `reference/sources.md` with:
- **Component Table:** `Part | Key Dimensions (mm) | Mounting Holes | Source / Link | 3D Model / Footprint Available? | Confidence`
- **Confidence Tag:** Mark each dimension strictly as:
  - `VERIFIED` (from official datasheet/drawing or STEP file)
  - `ESTIMATED` (from photo/clone listing — **flag for caliper check before printing final enclosure**)
- **Link Integrity Rule:** Never invent URLs. Only include verified links returned by search/tools; otherwise list the exact site and search term to check manually.
