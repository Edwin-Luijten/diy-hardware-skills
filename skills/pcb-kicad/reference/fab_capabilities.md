# Fab Capabilities — 2-layer FR-4 standard service (load when setting DRC rules)

_Checked 2026-12-22 from the vendors' capability pages. Prices and limits change; re-open the page before ordering and update this table._

| Spec | PCBWay | JLCPCB (2-layer, 1 oz) |
|---|---|---|
| Min trace / space | 0.1 / 0.1 mm | 0.10 / 0.10 mm |
| Min drill | 0.15 mm (holes < 0.2 mm cost extra) | 0.15 mm |
| Via (hole / pad Ø) | annular ring 0.15 mm; min via Ø UNVERIFIED | 0.15 / 0.25 mm (smaller options are conditional) |
| PTH annular ring | see page | 0.18 mm absolute min, 0.25 mm recommended |
| Thickness options | 0.2–3.2 mm (incl. 1.6) | 0.4, 0.6, 0.8, 1.0, 1.2, 1.6, 2.0 mm |
| Source | [pcbway.com/capabilities.html](https://www.pcbway.com/capabilities.html) | [jlcpcb.com/capabilities/pcb-capability](https://jlcpcb.com/capabilities/pcb-capability) |

All values `VERIFIED` against those pages on the date above unless marked UNVERIFIED.

## Suggested hobby rules (ASSUMED — margin above the minimums, not a fab requirement)
- Signal trace/space 0.2 / 0.2 mm; via 0.3 mm drill / 0.6 mm pad; PTH annular ring ≥ 0.25 mm.
- Power traces: compute with the [bundled trace width calculator](../scripts/trace_width.py) (IPC-2221) from the real current in `electronics_spec.md`; never below these signal rules.
- Board: 1.6 mm FR-4, HASL or ENIG, any solder-mask colour (colour can affect price/lead time — check the page).
Using rules well above the minimums keeps the board cheap and easy to hand-solder and rework.
