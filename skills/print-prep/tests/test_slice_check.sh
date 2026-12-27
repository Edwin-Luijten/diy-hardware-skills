#!/usr/bin/env bash
# Regression test for slice_check.sh with a fake OrcaSlicer: exit 0 alone is not success;
# a missing, malformed or incomplete plate_1.statistics.json must FAIL, and so must missing or
# swapped profiles.
# Usage from the plugin root: bash skills/print-prep/tests/test_slice_check.sh (needs bash, python3)
set -uo pipefail
script="$(cd "$(dirname "$0")/.." && pwd)/scripts/slice_check.sh"
work="$(mktemp -d)"; trap 'rm -rf "$work"' EXIT
cat > "$work/orca" <<'FAKE'
#!/usr/bin/env bash
if [ "$1" = "--info" ]; then printf 'size_x = 10\nsize_y = 10\nsize_z = 5\nmanifold = yes\n'; exit 0; fi
o=""; prev=""; for a in "$@"; do [ "$prev" = "--outputdir" ] && o="$a"; prev="$a"; done
case "$FAKE_STATS" in
  ok)        echo '{"summary":{"time":600,"weight":3.2,"layer_count":25}}' > "$o/plate_1.statistics.json";;
  bad_json)  echo '{"summary":' > "$o/plate_1.statistics.json";;
  no_key)    echo '{"summary":{"time":600}}' > "$o/plate_1.statistics.json";;
  zero)      echo '{"summary":{"time":0,"weight":0,"layer_count":0}}' > "$o/plate_1.statistics.json";;
  missing)   ;;
esac
exit 0
FAKE
chmod +x "$work/orca"; cd "$work"; touch part.stl
for k in machine process filament; do printf '{"type": "%s"}' "$k" > "$k.json"; done
t=0
check() {  # mode expected_rc expected_text
  out="$(FAKE_STATS=$1 ORCA="$work/orca" bash "$script" machine.json process.json filament.json part.stl 2>&1)"; rc=$?
  if [ $rc -ne "$2" ] || ! grep -q "$3" <<<"$out"; then echo "FAIL [$1] rc=$rc: $out"; t=1; fi
}
check ok 0 "OK   part.stl: 10.0 x 10.0 x 5.0 mm, 10 min, 3.2 g, 25 layers"
check bad_json 1 "unreadable"
check no_key 1 "missing summary"
check zero 1 "implausible"
FAKE_STATS=ok ORCA="$work/orca" bash "$script" machine.json process.json filament.json part.stl >/dev/null  # leave a good file behind
check missing 1 "no plate_1.statistics.json"   # stale file from the previous run must not count
out="$(FAKE_STATS=ok ORCA="$work/orca" bash "$script" process.json machine.json filament.json part.stl 2>&1)"
{ [ $? -eq 1 ] && grep -q "expected 'machine'" <<<"$out"; } || { echo "FAIL [swapped] $out"; t=1; }
out="$(FAKE_STATS=ok ORCA="$work/orca" bash "$script" machine.json process.json nope.json part.stl 2>&1)"
{ [ $? -eq 1 ] && grep -q "filament profile not found" <<<"$out"; } || { echo "FAIL [missing-profile] $out"; t=1; }
out="$(FAKE_STATS=ok ORCA="$work/orca" bash "$script" machine.json process.json filament.json part.stl 2>&1)"
grep -q "^PROFILES: USER$" <<<"$out" || { echo "FAIL [user-label] $out"; t=1; }
prof="$(cd "$(dirname "$script")/../profiles" && pwd)"
out="$(FAKE_STATS=ok ORCA="$work/orca" bash "$script" "$prof/check_machine_256.json" "$prof/check_process_0.20.json" "$prof/check_filament_petg.json" part.stl 2>&1)"
grep -q "^PROFILES: CHECK-ONLY" <<<"$out" || { echo "FAIL [check-only-label] $out"; t=1; }
grep -q "^CHECK-ONLY" export/slice/part/profiles.txt || { echo "FAIL [profiles.txt] $(cat export/slice/part/profiles.txt)"; t=1; }
[ $t -eq 0 ] && echo "PASS: slice_check.sh" || exit 1
