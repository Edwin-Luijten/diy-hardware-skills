#!/usr/bin/env bash
# Regression test for validate_freecad.FCMacro --final: unchecked envelope rows (UNKNOWN STEP,
# no STEP, non-numeric L/W/H, ESTIMATED tag) and a missing --spec/--params must FAIL in
# final mode and only WARN otherwise; every repeated --params is checked; STEP paths
# resolve relative to the project root or the spec's folder.
# Usage from the plugin root: bash skills/cad-freecad/tests/test_validate_freecad.sh (needs freecadcmd; FREECADCMD=/path overrides)
set -uo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"; v="$here/scripts/validate_freecad.FCMacro"
fc="${FREECADCMD:-$(command -v freecadcmd || echo /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd)}"
[ -x "$fc" ] || { echo "SKIP: freecadcmd not found (set FREECADCMD)"; exit 2; }
work="$(mktemp -d)"; trap 'rm -rf "$work"' EXIT; cd "$work"; mkdir -p export cad reference
cat > mk.py <<'PY'
import Part
Part.makeBox(30, 20, 5).exportStep("export/mod.step")
PY
"$fc" mk.py >/dev/null 2>&1; [ -s export/mod.step ] || { echo "FAIL: could not make test STEP"; exit 1; }
printf 'PARAMS = {\n    "wall": 2.0,  # VERIFIED test\n}\n' > cad/p_freecad.py
spec() { printf '| Module | STEP file | L | W | H | Tag | Source |\n|---|---|---|---|---|---|---|\n%s\n' "$1" > reference/spec.md; }
t=0
check() {  # name expected_rc expected_text args...
  name="$1" want="$2" text="$3"; shift 3
  out="$("$fc" "$v" --pass "$*" 2>&1)"; rc=$?
  [ $rc -ne 0 ] && rc=1
  if [ $rc -ne "$want" ] || ! grep -q -- "$text" <<<"$out"; then echo "FAIL [$name] rc=$rc: $(grep -E 'FAIL|WARN|RESULT' <<<"$out" | tr '\n' ' ')"; t=1; fi
}
F="--params cad/p_freecad.py --spec reference/spec.md"
spec "| Board | export/mod.step | 30 | 20 | 5 | VERIFIED | test |"
check good-final 0 "RESULT: PASS" "$F --final"
spec "| Board | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | |"
check unknown-final 1 "no STEP model yet" "$F --final"
check unknown-draft 0 "WARN spec row 'Board': no STEP model yet" "$F"
spec "| Board | - | 30 | 20 | 5 | VERIFIED | |"
check nostep-final 1 "no STEP model — envelope" "$F --final"
spec "| Board | export/mod.step | 30 | 20 | ? | VERIFIED | |"
check nonnumeric-final 1 "non-numeric L/W/H" "$F --final"
spec "| Board | export/mod.step | 30 | 20 | 5 | ESTIMATED | |"
check estimated-final 1 "tag is 'ESTIMATED'" "$F --final"
check estimated-draft 0 "RESULT: PASS" "$F"
printf '# no table\n' > reference/spec.md
check notable-final 1 "no envelope table" "$F --final"
check nospec-final 1 "--final needs --spec" "--params cad/p_freecad.py --final"
check specnone-final 0 "RESULT: PASS" "--params cad/p_freecad.py --spec none --final"
check noparams-final 1 "--final needs --params" "--spec none --final"
printf 'PARAMS = {\n    "gap": 0.2,  # ASSUMED test\n}\n' > cad/q_freecad.py
check multi-params-final 1 "q_freecad.py: not ready" "--params cad/p_freecad.py --params cad/q_freecad.py --spec none --final"
check multi-params-both 1 "== PARAMS cad/p_freecad.py" "--params cad/p_freecad.py --params cad/q_freecad.py --spec none --final"
mkdir -p reference/models && cp export/mod.step reference/models/mod.step
spec "| Board | models/mod.step | 30 | 20 | 5 | VERIFIED | test |"
check spec-relative-step 0 "OK   spec models/mod.step" "$F --final"
[ $t -eq 0 ] && echo "PASS: validate_freecad.FCMacro --final" || exit 1
