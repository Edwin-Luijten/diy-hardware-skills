#!/usr/bin/env bash
# Slice-check STLs with the OrcaSlicer CLI (tested with OrcaSlicer 2.5.4 on macOS).
# Usage: slice_check.sh <machine.json> <process.json> <filament.json> export/*.stl
# Writes export/slice/<part>/plate_1.gcode + plate_1.statistics.json + profiles.txt and prints time/weight.
# The bundled profiles in ../profiles are CHECK-ONLY (generic Marlin, 256 mm cube): don't print their G-code.
# Prints PROFILES: USER or PROFILES: CHECK-ONLY (if any bundled profile is used).
set -uo pipefail
[ $# -ge 4 ] || { echo "usage: slice_check.sh machine.json process.json filament.json part.stl..."; exit 2; }
M="$1"; P="$2"; F="$3"; shift 3
python3 - "$M" machine "$P" process "$F" filament <<'PY' || exit 1
import json, sys
a = sys.argv[1:]
for path, want in zip(a[::2], a[1::2]):
    try:
        got = json.load(open(path)).get("type")
    except FileNotFoundError:
        sys.exit(f"FAIL {want} profile not found: {path}")
    except (ValueError, AttributeError) as e:
        sys.exit(f"FAIL {want} profile is not a JSON object: {path} ({e})")
    if got != want:
        sys.exit(f'FAIL {path}: "type" is {got!r}, expected {want!r} (order: machine, process, filament)')
PY
bundled="$(cd "$(dirname "$0")/../profiles" 2>/dev/null && pwd -P)"
label="USER"
for f in "$M" "$P" "$F"; do
  [ "$(cd "$(dirname "$f")" && pwd -P)" = "$bundled" ] && label="CHECK-ONLY (bundled — do not print G-code)"
done
echo "PROFILES: $label"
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
  rm -f "$out/plate_1.statistics.json" "$out/plate_1.gcode"  # never read a previous run's results
  echo "$label" > "$out/profiles.txt"
  if "$ORCA" --slice 0 --arrange 1 --load-settings "$M;$P" --load-filaments "$F" \
       --export-statistics --outputdir "$out" "$stl" > "$out/orca.log" 2>&1; then
    if stats="$(python3 - "$out/plate_1.statistics.json" 2>&1 <<'PY'
import json, sys
p = sys.argv[1]
try:
    s = json.load(open(p))["summary"]
    t, w, n = (s[k] for k in ("time", "weight", "layer_count"))
except FileNotFoundError:
    sys.exit("no plate_1.statistics.json written")
except (ValueError, KeyError, TypeError) as e:
    sys.exit(f"plate_1.statistics.json unreadable or missing summary.time/weight/layer_count ({type(e).__name__}: {e})")
if not all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in (t, w, n)) or t <= 0 or n <= 0 or w < 0:
    sys.exit(f"plate_1.statistics.json has implausible values: time={t!r} weight={w!r} layer_count={n!r}")
print(f"{t/60:.0f} min, {w:.1f} g, {n} layers")
PY
)"; then
      echo "OK   $stl: $size mm, $stats"
    else
      echo "FAIL $stl: OrcaSlicer exited 0 but $stats; see $out/orca.log"
      fails=$((fails+1))
    fi
  else
    echo "FAIL $stl: slicing failed, see $out/orca.log: $(grep -v '^$' "$out/orca.log" | tail -2 | tr '\n' ' ')"
    fails=$((fails+1))
  fi
done
[ $fails -eq 0 ] && echo "RESULT: PASS" || { echo "RESULT: FAIL ($fails)"; exit 1; }
