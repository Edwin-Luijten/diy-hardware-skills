#!/usr/bin/env bash
# Regression test for kicad_checks.sh with a fake kicad-cli: a stale Gerber from an earlier
# run must not end up in the next zip, and a non-generated folder must not be deleted.
# Usage from the plugin root: bash skills/pcb-kicad/tests/test_kicad_checks.sh (needs bash, zip, unzip)
set -euo pipefail
script="$(cd "$(dirname "$0")/.." && pwd)/scripts/kicad_checks.sh"
work="$(mktemp -d)"; trap 'rm -rf "$work"' EXIT
mkdir -p "$work/bin" "$work/proj/pcb"
cat > "$work/bin/kicad-cli" <<'FAKE'
#!/usr/bin/env bash
# Fake: writes files named after $LAYERS into the -o dir (gerbers/drill) or the -o file.
o=""; prev=""; for a in "$@"; do [ "$prev" = "-o" ] && o="$a"; prev="$a"; done
case "$*" in
  version) echo "fake 9.0";;
  *"export gerbers"*) for l in ${LAYERS:-F_Cu B_Cu Edge_Cuts}; do echo g > "$o/board-$l.gbr"; done;;
  *"export drill"*) echo d > "$o/board.drl";;
  *) [ -n "$o" ] && echo x > "$o";;
esac
FAKE
chmod +x "$work/bin/kicad-cli"
cd "$work/proj"; touch pcb/board.kicad_sch pcb/board.kicad_pcb
run() { PATH="$work/bin:$PATH" bash "$script" pcb/board >/dev/null; }
LAYERS="F_Cu B_Cu Edge_Cuts In1_Cu" run
LAYERS="F_Cu B_Cu Edge_Cuts" run
files="$(unzip -Z1 export/pcb/board-gerbers.zip | sort | tr '\n' ' ')"
case "$files" in *In1_Cu*) echo "FAIL: stale layer in zip: $files"; exit 1;; esac
[ ! -e export/pcb/board-gerbers/board-In1_Cu.gbr ] || { echo "FAIL: stale layer in folder"; exit 1; }
[ -z "$(ls -A export/pcb | grep '^\.board-run' || true)" ] || { echo "FAIL: temp dir left behind"; exit 1; }
rm -rf export/pcb/board-gerbers && mkdir export/pcb/board-gerbers && echo mine > export/pcb/board-gerbers/keep.txt
if run; then echo "FAIL: overwrote a folder it did not create"; exit 1; fi
[ -f export/pcb/board-gerbers/keep.txt ] || { echo "FAIL: user file deleted"; exit 1; }
echo "PASS: kicad_checks.sh ($files)"
