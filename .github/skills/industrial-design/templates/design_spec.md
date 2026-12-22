# Design Spec

_Updated: YYYY-MM-DD · Tags per `.github/copilot-instructions.md` · Consumed by `cad-freecad`, `print-prep`, `render-blender`, `docs-bom`_

## Intent
Three words for the character (e.g. "calm, compact, tool-like") and one reference image or product description the user agreed on.

## Overall Form
| Item | Value | Tag | Why |
|---|---|---|---|
| Outer size L × W × H (mm) | | ASSUMED | fits electronics_spec envelopes + walls |
| Proportion / silhouette | | | |
| Footprint & mounting (desk / wall / handheld / DIN) | | | |

## Radius & Chamfer System
| Use | Size (mm) | Notes |
|---|---|---|
| Outer vertical corners | | Same everywhere |
| Top edges | | Fillet OK on top |
| Bed-facing edges | | Chamfer (no overhang) |
| Internal corners | | Stress relief |

## Parting Lines, Splits & Fastening
| Seam / split | Location | Why there | Hidden how | Print orientation of each piece |
|---|---|---|---|---|
| Base / lid | | | e.g. reveal groove, lip | |

| Fastener | Location | Visible? | Insert / screw (BOM code) |
|---|---|---|---|

## Interaction & Usability
| Element | Position | Reach / visibility check | Tag |
|---|---|---|---|
| Button | | | |
| Status LED / light pipe | | | |
| Label / icon (embossed, debossed, multi-colour) | | | |
| Cable exit + strain relief | | | |
| Grip / feet / wall mount | | | |

## Colour, Material & Finish (read by render_blender.py)
| Part | Mesh file | Colour (hex) | Finish | Filament (brand, colour name, material) | Print surface / texture | Tag |
|---|---|---|---|---|---|---|
| Base | export/mesh/base.glb | #2f3640 | matte | UNKNOWN | textured PEI (bottom) | ASSUMED |
| Lid | export/mesh/lid.glb | #e8e6e1 | satin | UNKNOWN | smooth top | ASSUMED |
| Inserts | export/mesh/inserts.stl | #b08d57 | brass | brass insert | — | ASSUMED |

Finish keywords the renderer understands: matte, satin, gloss, silk, brass, steel, rubber, pcb. Hex values are render approximations of the filament colour; tag them `VERIFIED` only if the filament maker publishes the hex.

## FDM Constraints Check
- [ ] No unsupported overhang > 45° on visible faces in the chosen orientation
- [ ] Cosmetic faces are top surfaces or against the build plate, not support-scarred
- [ ] Every split part fits the build volume
- [ ] Text/icons: depth and stroke width printable with the nozzle (check on the mock-up)
- [ ] Multi-colour features: printer has AMS/MMU, or the design uses a filament swap at a layer height

## Mock-up
Low-detail print (no inserts, thin walls, fast profile) to check size, hand feel, button reach and label legibility. Result:
