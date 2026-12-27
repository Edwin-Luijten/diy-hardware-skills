# <Project name>

One or two sentences on what it is and does.

![Exploded view](render/exploded_view.png)

## Tools
Soldering iron (+ insert tip for heat-set inserts), wire strippers, hex keys, …

## Print Settings
| Part | Material | Layer | Walls | Infill | Supports | Orientation | Status |
|---|---|---|---|---|---|---|---|
| A Base | PETG | 0.2 mm | 4 | 20 % | none | opening up | suggested |

`tested` = printed and fitted on <printer>, <date>. `suggested` = not yet printed by us.

## Parts
A Base · B Lid · F1 Inserts × 4 · E1 MCU board — full specs and sources in [BOM.md](BOM.md).

## Assembly
1. Press the inserts (F1) into A with the iron at the filament's recommended temperature.
   ![Step 1](docs/step_01.png)
2. …

Full sheet: [docs/assembly_sheet.png](docs/assembly_sheet.png)

## Firmware
See [firmware/](firmware/) — how to flash, in two or three lines.

## Adjusting the Fit
Edit `PARAMS` in `cad/<part>_freecad.py` (e.g. `insert_hole_d`, `lid_clearance`) and run `freecadcmd cad/<part>_freecad.py`. Measured values are in `reference/fit_log.md`.
