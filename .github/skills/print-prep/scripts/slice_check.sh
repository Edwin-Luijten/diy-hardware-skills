#!/usr/bin/env bash
# Slice-check STLs with the OrcaSlicer CLI (tested with OrcaSlicer 2.5.4 on macOS).
# Usage: slice_check.sh <machine.json> <process.json> <filament.json> export/*.stl
# Writes export/slice/<part>/plate_1.gcode + plate_1.statistics.json and prints time/weight.
# The bundled profiles in ../profiles are CHECK-ONLY (generic Marlin, 256 mm cube): don't print their G-code.
set -uo pipefail
[ $# -ge 4 ] || { echo "usage: slice_check.sh machine.json process.json filament.json part.stl..."; exit 2; }
M="$1"; P="$2"; F="$3"; shift 3
ORCA="${ORCA:-}"
for c in "$ORCA" orca-slicer OrcaSlicer /Applications/OrcaSlicer.app/Contents/MacOS/OrcaSlicer; do
  [ -n "$c" ] && command -v "$c" >/dev/null 2>&1 && { ORCA="$c"; break; }
done
command -v "$ORCA" >/dev/null 2>&1 || { echo "SKIP: OrcaSlicer CLI not found (set ORCA=/path/to/orca-slicer)"; exit 2; }
fails=0
for stl in "$@"; do
  name="$(basename "${stl%.*}")"; out="export/slice/$name"; mkdir -p "$out"
  info="$("$ORCA" --info "$stl" 2>&1)"
  size="$(echo "$info" | awk -F' = ' '/^size_[xyz]/{printf "%s%.1f", (n++?" x ":""), $2}')"
  if ! echo "$info" | grep -q "manifold = yes"; then echo "FAIL $stl: not manifold per OrcaSlicer"; fails=$((fails+1)); fi
  if "$ORCA" --slice 0 --arrange 1 --load-settings "$M;$P" --load-filaments "$F" \
       --export-statistics --outputdir "$out" "$stl" > "$out/orca.log" 2>&1; then
    stats="$(python3 -c "import json,sys;s=json.load(open(sys.argv[1]))['summary'];print(f\"{s['time']/60:.0f} min, {s['weight']:.1f} g, {s['layer_count']} layers\")" "$out/plate_1.statistics.json" 2>/dev/null)"
    echo "OK   $stl: $size mm, $stats"
  else
    echo "FAIL $stl: slicing failed, see $out/orca.log: $(grep -v '^$' "$out/orca.log" | tail -2 | tr '\n' ' ')"
    fails=$((fails+1))
  fi
done
[ $fails -eq 0 ] && echo "RESULT: PASS" || { echo "RESULT: FAIL ($fails)"; exit 1; }
