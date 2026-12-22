---
name: pcb-kicad
description: Custom PCB design in KiCad with DFM rules and PCBWay/JLCPCB fabrication outputs. Use only when a custom PCB, carrier board, shield or breakout is needed instead of wiring off-the-shelf modules — e.g. "design a PCB", "KiCad", "schematic", "Gerbers", "order boards", "PCBWay", "JLCPCB", "trace width", "DRC". Runs kicad-cli ERC/DRC and exports Gerbers, drill, position, BOM and STEP.
---

# Skill: Custom PCB Design & Fabrication (KiCad)

**Inputs:** `reference/electronics_spec.md` (pin table, power budget, connectors, keep-outs), `reference/sources.md` (footprints, datasheets), `reference/design_spec.md` (board outline and button/LED positions if they face the user).
**Outputs:** `pcb/<name>.kicad_pro/.kicad_sch/.kicad_pcb`; `export/pcb/<name>-*` (Gerber zip + folder, BOM CSV, position CSV, ERC/DRC reports); `export/<name>_pcb.step`.
**Done when:** `kicad_checks.sh` passes with zero ERC/DRC violations and the user has reviewed the Gerbers in a viewer.

## Defaults
- KiCad 8 or 9; 2-layer FR-4, 1.6 mm, PCBWay first, JLCPCB as alternative.
- DRC rules: start from [reference/fab_capabilities.md](reference/fab_capabilities.md) (verified fab minimums + suggested hobby margins). Set them in Board Setup → Design Rules before routing.
- Hand assembly: 0805 or larger passives, SOIC/SOT-23 or larger ICs, 2.54 mm headers and JST connectors. Warn before QFN/0402 or anything that needs reflow.
- Turnkey/partial assembly: fill MPN and supplier part number fields on every symbol; mark home-soldered parts DNP and confirm they are absent from the BOM and position CSVs.

## Design rules
1. **Schematic first:** a 100 nF decoupling cap at each IC supply pin plus bulk capacitance per the datasheet; pull-ups/downs on strapping/boot pins per `electronics_spec.md`; reverse polarity and ESD on external connectors.
2. **Power traces:** `python3 .github/skills/pcb-kicad/scripts/trace_width.py <amps> --rise 10` (IPC-2221, same formula as KiCad 8/9's calculator). Use the real current from the power budget. Newer KiCad builds document an IPC-2152-based calculator; if yours differs, use the wider result.
3. **Ground:** continuous ground pour on the bottom layer, stitching vias near layer changes.
4. **Antenna:** no copper, pours, traces or mounting holes in the module's antenna keep-out (from `electronics_spec.md`, sourced from the module datasheet). Put the antenna at the board edge or past it, as the module vendor recommends.
5. **Mechanical:** take board outline, mounting holes and connector positions from the enclosure plan; export STEP so `cad-freecad` can check interference.

## Verify
```sh
bash .github/skills/pcb-kicad/scripts/kicad_checks.sh pcb/<name>
```
Runs `kicad-cli sch erc`, `pcb drc --schematic-parity`, then exports Gerbers, Excellon drill (separate PTH/NPTH + map), position CSV (mm, both sides), BOM CSV and STEP (`--subst-models --no-dnp`), and zips the Gerbers. Every run exports into a fresh temp dir, so `export/pcb/<name>-gerbers.zip` only holds the current board's files; outputs are named per board. Exit 2 = kicad-cli missing (say the check was skipped). After it passes, open the zip in GerbView or the fab's online viewer. The PCBWay KiCad plugin is an alternative export path; this script is the scripted one.

## Stop and ask when
- A footprint isn't `VERIFIED` against the part's datasheet land pattern.
- The design needs parts that can't be hand-soldered, or assembly service choices (who solders what).
