# Electronics Spec

_Updated: YYYY-MM-DD · Tags per `.github/copilot-instructions.md` · Consumed by `cad-freecad`, `pcb-kicad`, `firmware`, `docs-bom`_

MCU family: esp32
Wi-Fi used: yes
Board / module (exact variant, see sources.md): UNKNOWN

## Block Diagram
Short text or Mermaid: power in → regulator → MCU → peripherals.

## Mechanical Envelopes (read by `validate_freecad.py --spec`)
L/W/H are the **bare** part (must match its STEP bbox). Add clearances in the next table.
| Module | STEP file | L | W | H | Tag | Source |
|---|---|---|---|---|---|---|
| MCU board | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | |

## Mounting & Clearances
| Module | Mounting holes (Ø, X/Y from board origin) | Standoff height | Top clearance (tallest part + plug) | Bottom clearance (solder joints, pins) | Tag | Source |
|---|---|---|---|---|---|---|

## Connectors & Cable Exits
| Connector | Position on board | Plug body size / bend room | Cable exit direction | Tag | Source |
|---|---|---|---|---|---|

## Keep-Out Zones
| Zone | What | Size / rule | Tag | Source (module datasheet / vendor HW design guide, section) |
|---|---|---|---|---|
| Antenna | No metal, inserts, screws, copper or dense infill | UNKNOWN — copy from module datasheet | UNKNOWN | |
| Sensor | Airflow / light / sound path | | | |

## Pin Assignment (checked by `check_pins.py`)
| Signal | GPIO | Direction | Peripheral / net | Notes (boot level, shared bus, pull-ups) | Tag |
|---|---|---|---|---|---|
| I2C SDA | GPIO21 | io | BME280 | shared: I2C bus, 4.7k pull-up on breakout | ASSUMED |

## Power Budget
| Load | Voltage | Typical mA | Peak mA | Duty / notes | Source | Tag |
|---|---|---|---|---|---|---|
| MCU + Wi-Fi | 3.3 V | | | TX bursts | datasheet section | UNKNOWN |
| **Total** | | | | | | |

Supply: <source> rated <mA>, margin ≥ 25 % over total peak (ASSUMED design margin). Battery: <capacity> → runtime <h> = capacity / average current (show the maths).

## Protection & Safety
- Reverse polarity / fuse / ESD on external inputs:
- Logic levels (3.3 V vs 5 V) and any level shifters:
- Mains: none / isolated module (certified part, separation in enclosure):

## Wiring
| From | To | Wire gauge / colour | Connector | Notes |
|---|---|---|---|---|
