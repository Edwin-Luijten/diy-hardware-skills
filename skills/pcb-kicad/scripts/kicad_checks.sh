#!/usr/bin/env bash
# ERC + DRC + fabrication exports with kicad-cli (written for KiCad 8/9, tested on 10.0.9).
# Usage: kicad_checks.sh pcb/<name>        (expects <name>.kicad_sch and <name>.kicad_pcb)
# Outputs: export/pcb/{<name>-erc.rpt,<name>-drc.json,<name>-gerbers/,<name>-gerbers.zip,<name>-pos.csv,<name>-bom.csv}
#          export/<name>_pcb.step  (for cad-freecad interference checks and Blender)
# Each run exports into a fresh temp dir, so the zip only holds this run's Gerber/drill files.
# <name>-gerbers/ is replaced only if it carries this script's marker file; anything else is left alone.
# Flags from docs.kicad.org/8.0 and /9.0 cli pages and `kicad-cli <cmd> --help` on 10.0.9, checked 2026-12-22.
# Ran end-to-end on KiCad 10.0.9 (macOS) with a small 2-net test board; not run on 8/9.
# kicad-cli lookup: $KICAD_CLI, then PATH, then the macOS app bundle.
set -euo pipefail
base="${1:?usage: kicad_checks.sh pcb/<name>}"
name="$(basename "$base")"
sch="$base.kicad_sch"; pcb="$base.kicad_pcb"
out="export/pcb"; gdir="$out/$name-gerbers"; zipf="$out/$name-gerbers.zip"; marker=".kicad_checks-generated"
KICAD_CLI="${KICAD_CLI:-}"
for c in "$KICAD_CLI" kicad-cli /Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli; do
  [ -n "$c" ] && command -v "$c" >/dev/null 2>&1 && { KICAD_CLI="$(command -v "$c")"; break; }
done
command -v "$KICAD_CLI" >/dev/null 2>&1 || { echo "SKIP: kicad-cli not found (install KiCad 8+, add kicad-cli to PATH or set KICAD_CLI=/path/to/kicad-cli)"; exit 2; }
kicad-cli() { "$KICAD_CLI" "$@"; }
command -v zip >/dev/null || { echo "FAIL: zip not found"; exit 1; }
if [ -e "$gdir" ] && [ ! -f "$gdir/$marker" ]; then
  echo "FAIL: $gdir exists but was not made by this script; move it away and re-run"; exit 1
fi
mkdir -p "$out" export
tmp="$(mktemp -d "$out/.$name-run.XXXXXX")"
trap 'rm -rf "$tmp"' EXIT
kicad-cli version

echo "== ERC"
kicad-cli sch erc --exit-code-violations -o "$out/$name-erc.rpt" "$sch" || { echo "FAIL ERC: see $out/$name-erc.rpt"; exit 1; }
echo "== DRC (with schematic parity)"
kicad-cli pcb drc --exit-code-violations --schematic-parity --format json -o "$out/$name-drc.json" "$pcb" \
  || { echo "FAIL DRC: see $out/$name-drc.json"; exit 1; }

echo "== Fabrication exports"
mkdir "$tmp/gerbers"
kicad-cli pcb export gerbers -o "$tmp/gerbers/" "$pcb"
kicad-cli pcb export drill --format excellon --excellon-separate-th --generate-map -o "$tmp/gerbers/" "$pcb"
kicad-cli pcb export pos --format csv --units mm --side both -o "$tmp/$name-pos.csv" "$pcb"
kicad-cli sch export bom -o "$tmp/$name-bom.csv" "$sch"
kicad-cli pcb export step --subst-models --no-dnp -o "$tmp/${name}_pcb.step" "$pcb"
n=$(find "$tmp/gerbers" -type f | wc -l | tr -d ' ')
[ "$n" -ge 3 ] || { echo "FAIL: only $n Gerber/drill files exported"; exit 1; }
(cd "$tmp/gerbers" && zip -q -r "../gerbers.zip" .)
for f in "$tmp/gerbers.zip" "$tmp/$name-pos.csv" "$tmp/$name-bom.csv" "$tmp/${name}_pcb.step"; do
  [ -s "$f" ] || { echo "FAIL: $(basename "$f") missing or empty"; exit 1; }
done

echo "== Publish"
touch "$tmp/gerbers/$marker"
rm -rf "$gdir"
mv "$tmp/gerbers" "$gdir"
mv -f "$tmp/gerbers.zip" "$zipf"
mv -f "$tmp/$name-pos.csv" "$tmp/$name-bom.csv" "$out/"
mv -f "$tmp/${name}_pcb.step" "export/${name}_pcb.step"
[ -d "$out/gerbers" ] && echo "NOTE: $out/gerbers/ is from an older script version and is no longer used; delete it by hand."
echo "PASS: ERC/DRC clean, $n gerber/drill files in $zipf. Now: open the zip in GerbView or the fab's viewer,"
echo "and check DNP parts are absent from $name-bom.csv and $name-pos.csv before ordering assembly."
