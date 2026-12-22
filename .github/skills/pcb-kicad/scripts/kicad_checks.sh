#!/usr/bin/env bash
# ERC + DRC + fabrication exports with kicad-cli (KiCad 8 or 9).
# Usage: kicad_checks.sh pcb/<name>        (expects <name>.kicad_sch and <name>.kicad_pcb)
# Outputs: export/pcb/{erc.rpt,drc.json,gerbers/,<name>-gerbers.zip,<name>-pos.csv,<name>-bom.csv}
#          export/<name>_pcb.step  (for cad-freecad interference checks and Blender)
# Flags from docs.kicad.org/8.0 and /9.0 cli pages, checked 2026-12-22. Not run here (KiCad not installed).
set -euo pipefail
base="${1:?usage: kicad_checks.sh pcb/<name>}"
name="$(basename "$base")"
sch="$base.kicad_sch"; pcb="$base.kicad_pcb"
out="export/pcb"; mkdir -p "$out/gerbers" export
command -v kicad-cli >/dev/null || { echo "SKIP: kicad-cli not found (install KiCad 8+ and add kicad-cli to PATH)"; exit 2; }
kicad-cli version

echo "== ERC"
kicad-cli sch erc --exit-code-violations -o "$out/erc.rpt" "$sch" || { echo "FAIL ERC: see $out/erc.rpt"; exit 1; }
echo "== DRC (with schematic parity)"
kicad-cli pcb drc --exit-code-violations --schematic-parity --format json -o "$out/drc.json" "$pcb" \
  || { echo "FAIL DRC: see $out/drc.json"; exit 1; }

echo "== Fabrication exports"
kicad-cli pcb export gerbers -o "$out/gerbers/" "$pcb"
kicad-cli pcb export drill --format excellon --excellon-separate-th --generate-map -o "$out/gerbers/" "$pcb"
kicad-cli pcb export pos --format csv --units mm --side both -o "$out/$name-pos.csv" "$pcb"
kicad-cli sch export bom -o "$out/$name-bom.csv" "$sch"
kicad-cli pcb export step --subst-models --no-dnp -o "export/${name}_pcb.step" "$pcb"
(cd "$out/gerbers" && zip -q -r "../$name-gerbers.zip" .)

echo "== Sanity"
n=$(find "$out/gerbers" -type f | wc -l | tr -d ' ')
[ "$n" -ge 3 ] || { echo "FAIL: only $n files in gerbers/"; exit 1; }
for f in "$out/$name-gerbers.zip" "$out/$name-pos.csv" "$out/$name-bom.csv" "export/${name}_pcb.step"; do
  [ -s "$f" ] || { echo "FAIL: $f missing or empty"; exit 1; }
done
echo "PASS: ERC/DRC clean, $n gerber/drill files zipped. Now: open the zip in GerbView or the fab's viewer,"
echo "and check DNP parts are absent from $name-bom.csv and $name-pos.csv before ordering assembly."
