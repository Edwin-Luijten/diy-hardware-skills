# Heat-Set Inserts & Clearances (load only when designing fits)

_Checked: 2026-12-22. Re-check vendor PDFs if a project buys a different brand or series._

## Heat-set inserts — vendor data
The **hole** is smaller than the insert **outer diameter (OD)**: the insert melts into the plastic. Model the vendor hole, never the OD.

| Insert | OD × length (mm) | Vendor hole Ø (mm) | Min wall around hole (mm) | Tag | Source |
|---|---|---|---|---|---|
| Ruthex M2 × 4 | 3.6 × 4 | 3.2 | 1.3 | VERIFIED | [Ruthex RX datasheet (2022, distributor mirror)](https://www.igo3d.com/mediafiles/Sonstiges/Ruthex/ruthex_Datenblatt_RX-Serie.pdf) |
| Ruthex M3 × 5.7 | 4.6 × 5.7 | 4.0 | 1.6 | VERIFIED | same |
| Ruthex M3 × 4 (short) | 4.6 × 4 | 4.0 | 1.6 | VERIFIED | same |
| Ruthex M4 × 8.1 | 6.3 × 8.1 | 5.6 | 2.1 | VERIFIED | same |
| Ruthex M5 × 9.5 | 7.1 × 9.5 | 6.4 | 2.6 | VERIFIED | same |
| CNC Kitchen M3 standard | 4.6 × 5.7 | 4.0 | 1.6 | VERIFIED | [CNC Kitchen insert dimensions PDF](https://www.cnckitchen.com/s/CNCKitchen_Heat-Set-Insert-Dimensions-and-Design-Guidelines.pdf) |
| CNC Kitchen M3 short | 4.6 × 3.0 | 4.0 | 1.6 | VERIFIED | same |
| Generic AliExpress insert | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | Measure OD/length; ask the seller for a drawing; run a coupon |

Notes:
- The Ruthex sheet is a 2022 revision from a distributor mirror; a newer revision was not checked.
- CNC Kitchen states the datasheet hole is the **finished** hole; the CAD value that prints to that size depends on your printer ([their test article](https://www.cnckitchen.com/blog/are-our-heat-set-insert-datasheets-wrong)). So in `PARAMS`, the vendor hole is `VERIFIED` as a target, and the modelled hole stays `ASSUMED` until a coupon makes it `MEASURED`.
- Pocket depth: insert length plus some room for displaced plastic. No vendor number was verified here; tag it `ASSUMED` and check on the coupon.
- Boss outer Ø ≥ hole Ø + 2 × min wall.

Coupon for inserts:
From the target project root, run the [bundled coupon generator](../scripts/tolerance_coupon_freecad.FCMacro) replacing `<SKILL_DIR>` with the installed `cad-freecad` directory: `freecadcmd "<SKILL_DIR>/scripts/tolerance_coupon_freecad.FCMacro" --pass "--name m3_insert --nominal 4.0 --below 0.2 --above 0.2 --step 0.1 --depth 6.5"`.

## Clearances — starting values only
No universal FDM tolerance exists. Prusa: there is no universal tolerance; print a test and adjust, and use **at least 0.3 mm as an initial gap for movable parts** ([Prusa: Modeling with 3D printing in mind](https://help.prusa3d.com/article/modeling-with-3d-printing-in-mind_164135)).

| Fit | Starting gap per side (mm) | Tag | Basis |
|---|---|---|---|
| Moving parts (hinges, sliders, print-in-place) | ≥ 0.3 | VERIFIED as a starting point | Prusa (above) |
| Slip fit (lid onto base, PCB into slot) | 0.2 | ASSUMED | Common hobby practice; not from an authoritative source |
| Press fit (pin into hole) | 0.1 | ASSUMED | Common hobby practice; not from an authoritative source |
| Screw clearance hole M2 / M3 / M4 | 2.4 / 3.4 / 4.5 Ø | ASSUMED | Hobby practice; ISO 273 medium values were not verified here |

Every clearance is printer-, material- and orientation-specific. Use these only to draw the first coupon, then replace them with `MEASURED` values via the `fit-check` skill.
