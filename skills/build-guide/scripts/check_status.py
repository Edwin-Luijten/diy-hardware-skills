#!/usr/bin/env python3
"""Inspect a hardware project's handoffs and run the fast offline checkers.

Usage: python3 check_status.py [project_dir]
Reads the handoff files, runs the sibling read-only Python checks whose inputs exist
(pins, firmware pin parity, sketch, images, docs), and prints stage status, the three
readiness gates and one NEXT step. Slow tools and bench work are read from plain
Markdown records such as "slice_check.sh: PASS 2026-12-27 - 42 g". Exit 0 when the
inspection ran (even if gates are blocked), 1 if the project directory is missing.
"""

import argparse
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path
import re
import subprocess
import sys


SKILLS = Path(__file__).resolve().parents[2]
BRIEF = "reference/project_brief.md"
SOURCES = "reference/sources.md"
ELECTRONICS = "reference/electronics_spec.md"
DESIGN = "reference/design_spec.md"
FIT = "reference/fit_log.md"
TAGS = re.compile(r"\b(VERIFIED|MEASURED|ESTIMATED|ASSUMED|UNKNOWN)\b")
PRESETS = {
    "electronics": set(),
    "mechanical": {"ee-esp32", "pcb-kicad", "firmware"},
    "quick-print": {"concept-sketcher", "research-refs", "ee-esp32", "pcb-kicad", "industrial-design",
                    "firmware", "render-blender"},
}
STAGES = (
    ("project-architect", (BRIEF,), False),
    ("concept-sketcher", ("reference/concept_sketch*.svg",), True),
    ("research-refs", (SOURCES,), False),
    ("ee-esp32", (ELECTRONICS,), False),
    ("pcb-kicad", ("pcb/*.kicad_sch", "pcb/*.kicad_pcb", "export/pcb/*-gerbers.zip"), True),
    ("industrial-design", (DESIGN,), False),
    ("cad-freecad", ("cad/*_freecad.py", "cad/*.FCStd", "export/*.step", "export/*.stl", "export/*.3mf"), False),
    ("fit-check", (FIT, "export/coupons/*.stl"), False),
    ("print-prep", ("export/slice/*/plate_1.statistics.json",), False),
    ("firmware", ("firmware/**/*.yaml", "firmware/**/*.yml", "firmware/platformio.ini",
                  "firmware/**/*.ino", "firmware/**/*.cpp", "firmware/**/*.c",
                  "firmware/**/*.h", "firmware/**/*.hpp"), True),
    ("render-blender", ("render/*.png", "docs/step_*.png", "docs/assembly_sheet.png"), True),
    ("docs-bom", ("README.md", "BOM.md"), False),
)
STAMP = r"(\d{4}-\d{2}-\d{2}(?:[T ]\d{2}:\d{2}(?::\d{2}(?:\.\d+)?)?)?(?:Z|[+-]\d{2}:?\d{2})?)"


def markdown(text):
    fence = ""
    for line in text.splitlines():
        match = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", line)
        if fence:
            if match and match[1].startswith(fence) and not match[2].strip():
                fence = ""
        elif match:
            fence = match[1]
        else:
            yield line


def parse_stamp(text):
    try:
        stamp = datetime.fromisoformat(text.replace("Z", "+00:00").replace(" ", "T"))
    except ValueError:
        return None
    if len(text) == 10:
        stamp += timedelta(days=1)  # a date alone covers the whole day
    return stamp.timestamp()


def recorded(lines, label, inputs, warnings):
    """Latest 'Label: PASS|FAIL [date] [- note]' line; an old date only warns."""
    pattern = re.compile(rf"^\s*(?:[-*+]\s+)?{re.escape(label)}\s*[:\-–—]?\s*(PASS|FAIL)\b\s*{STAMP}?", re.I)
    entries = [match for line in lines if (match := pattern.match(line))]
    if not entries or entries[-1][1].upper() != "PASS":
        return False
    stamp = parse_stamp(entries[-1][2]) if entries[-1][2] else None
    newest = max(inputs, key=lambda f: f.stat().st_mtime, default=None)
    if stamp and newest and newest.stat().st_mtime > stamp:
        warnings.append(f"'{label}' is dated before {newest.name} changed; re-verify if its inputs changed")
    return True


def live(root, script, args):
    """Run a sibling checker from the project root; returns (passed, last summary line)."""
    path = SKILLS / script
    if not path.is_file():
        return False, f"{script} not found next to build-guide"
    try:
        run = subprocess.run([sys.executable, "-B", str(path), *args], cwd=root,
                             capture_output=True, text=True, timeout=120)
    except subprocess.TimeoutExpired:
        return False, "timed out"
    lines = [l for l in (run.stdout + run.stderr).splitlines() if l.strip()]
    summary = next((l for l in reversed(lines) if l.startswith("RESULT")), lines[-1] if lines else "")
    return run.returncode == 0, summary.strip()


def inspect(root):
    handoffs = {name: list(markdown((root / name).read_text(encoding="utf-8")))
                if (root / name).is_file() else []
                for name in (BRIEF, SOURCES, ELECTRONICS, DESIGN, FIT, "BOM.md")}
    counts = {
        name: Counter(TAGS.findall("\n".join(line for line in lines if "· Tags:" not in line)))
        for name, lines in handoffs.items()
    }
    warnings = []
    build = "electronics"
    for line in handoffs[BRIEF]:
        if match := re.match(r"^\s*(?:[-*] )?build type:\s*`?([\w-]+)", line, re.I):
            build = match[1].lower()
    if build not in PRESETS:
        warnings.append(f"unknown Build type '{build}' (use electronics, mechanical or quick-print); no preset applied")
    skipped = PRESETS.get(build, set())

    observed = {}
    for stage, patterns, _ in STAGES:
        observed[stage] = sorted({
            path for pattern in patterns for path in root.glob(pattern)
            if path.is_file() and path.stat().st_size
            and not any(p.startswith(".") or p == "build" for p in path.relative_to(root).parts)
            and not path.name.startswith("secrets")
        })

    def has(stage):
        return stage not in skipped and bool(observed[stage])

    def passed(name, label, *stages):
        inputs = [p for s in stages if s not in skipped for p in observed[s] if p != root / name]
        return recorded(handoffs[name], label, inputs, warnings)

    cad, pcb, ee, fw = "cad-freecad", "pcb-kicad", "ee-esp32", "firmware"
    fitting, slicing, research = "fit-check", "print-prep", "research-refs"
    sketch, render, docs = "concept-sketcher", "render-blender", "docs-bom"

    checks = {}
    if has(ee):
        checks[ee] = ("check_pins.py", live(root, "ee-esp32/scripts/check_pins.py", [ELECTRONICS]))
    if has(fw) and has(ee):
        checks[fw] = ("check_firmware_pins.py", live(root, "firmware/scripts/check_firmware_pins.py",
                                                     ["firmware", "--spec", ELECTRONICS]))
    if docs not in skipped and len(observed[docs]) == 2:
        checks[docs] = ("check_docs.py", live(root, "docs-bom/scripts/check_docs.py", []))
    if has(sketch):
        checks[sketch] = ("check_sketch.py", live(root, "concept-sketcher/scripts/check_sketch.py",
                                                  [p.relative_to(root).as_posix() for p in observed[sketch]]))
    if has(render):
        checks[render] = ("check_images.py", live(root, "render-blender/scripts/check_images.py",
                                                  [p.relative_to(root).as_posix() for p in observed[render]]))

    def ok(stage):
        return stage in checks and checks[stage][1][0]

    boards = {p.stem for p in observed[pcb] if p.suffix == ".kicad_pcb"}
    schematics = {p.stem for p in observed[pcb] if p.suffix == ".kicad_sch"}
    archives = {p.stem.removesuffix("-gerbers") for p in observed[pcb] if p.suffix == ".zip"}
    pcb_ok = bool(boards) and boards == schematics and boards <= archives and passed(
        ELECTRONICS, "kicad_checks.sh", pcb)
    meshes = {p.stem for p in observed[cad] if p.suffix.lower() in {".stl", ".3mf"}} if has(cad) else set()
    cad_ok = bool(meshes) and passed(FIT, "validate_freecad.FCMacro --final", cad)
    coupon_ok = passed(FIT, "Coupon results reviewed", fitting) or passed(FIT, "Coupon explicitly waived")
    sliced = {p.parent.name for p in observed[slicing]}
    slice_ok = bool(meshes) and meshes <= sliced and passed(FIT, "slice_check.sh", cad)
    for part in sorted(sliced & meshes):
        label = root / "export/slice" / part / "profiles.txt"
        if label.is_file() and label.read_text(encoding="utf-8").startswith("CHECK-ONLY"):
            warnings.append(f"export/slice/{part} used bundled check-only profiles; re-slice with the user's "
                            "printer profiles and never print the check-only G-code")

    order = []
    if research not in skipped and not (has(research) and passed(SOURCES, "Order parts reviewed", research)):
        order.append((research, "verify exact variants and critical order items"))
    if ee not in skipped and not (has(ee) and passed(ELECTRONICS, "Power budget reviewed", ee)):
        order.append((ee, "verify sourced power budget"))
    if has(pcb) and not pcb_ok:
        order.append((pcb, "run kicad_checks.sh and review fabrication exports"))
    # A review line can't override facts still tagged UNKNOWN in the order handoffs.
    for stage, name in ((research, SOURCES), (ee, ELECTRONICS), (docs, "BOM.md")):
        if stage not in skipped and counts[name]["UNKNOWN"]:
            order.append((stage, f"resolve {counts[name]['UNKNOWN']} UNKNOWN item(s) in {name}"))

    printing = []
    if cad not in skipped and not (cad_ok and passed(FIT, "Critical mating dimensions reviewed", cad)):
        printing.append((cad, "verify critical mating/mounting dimensions and run validate_freecad.FCMacro --final"))
    unsure = counts[DESIGN]["UNKNOWN"] + counts[DESIGN]["ESTIMATED"]
    if cad not in skipped and unsure:
        printing.append(("industrial-design", f"confirm {unsure} UNKNOWN/ESTIMATED dimension(s) in {DESIGN}"))
    if (fitting not in skipped or cad not in skipped or slicing not in skipped) and not coupon_ok:
        if fitting in skipped:
            printing.append((cad, "confirm and record the explicit tolerance coupon waiver"))
        else:
            printing.append((fitting, "print a tolerance coupon and record the measured fit, or record a waiver"))
    if slicing not in skipped and not slice_ok:
        printing.append((slicing, "run slice_check.sh on every final part"))

    budget, section = Counter(), False
    for line in handoffs[ELECTRONICS]:
        if re.match(r"^\s*#+\s", line):
            section = "power budget" in line.lower()
        elif section and line.lstrip().startswith("|") and not set(line.strip()) <= set("|-: "):
            budget["rows"] += 1
            budget.update(TAGS.findall(line))
    budget_rows = budget["rows"] - 1  # header row

    power = []
    if budget_rows < 1 or budget["UNKNOWN"] or budget["ESTIMATED"]:
        power.append((ee, "fill the Power Budget table in electronics_spec.md with sourced or measured currents "
                          "(no UNKNOWN or ESTIMATED rows)"))
    elif not passed(ELECTRONICS, "Power budget reviewed", ee):
        power.append((ee, "check the supply covers the peak current and record 'Power budget reviewed: PASS'"))
    if not ok(ee):
        power.append((ee, "fix check_pins.py failures" if ee in checks else "write the pin table in electronics_spec.md"))
    if fw not in skipped and not ok(fw):
        power.append((fw, "fix check_firmware_pins.py failures" if fw in checks else "write firmware for the pin table"))
    if not passed(ELECTRONICS, "Bench wiring reviewed", ee, fw, pcb):
        power.append((ee, "check voltage, polarity and fusing with power disconnected; bench-test outside the enclosure"))

    gates = (
        ("Order gate", order, {research, ee, pcb} <= skipped),
        ("Print gate", printing, {cad, fitting, slicing} <= skipped),
        ("Power-up gate", power, ee in skipped),
    )
    verified = {pcb: pcb_ok, cad: cad_ok, fitting: coupon_ok, slicing: slice_ok}
    blockers = {}
    for stage, (script, (good, _)) in checks.items():
        if not good:
            blockers[stage] = f"fix {script} failures"
    for _, items, na in gates:
        if not na:
            for skill, action in items:
                blockers.setdefault(skill, action)

    print(f"Project progress (build type: {build}; DONE means handoff present, review it before acting)")
    pending = []
    for stage, _, optional in STAGES:
        paths = observed[stage]
        tags = sum((counts.get(p.relative_to(root).as_posix(), Counter()) for p in paths), Counter())
        failing = stage in checks and not checks[stage][1][0]
        if stage in skipped:
            status = "SKIPPED"
        elif not paths and not (stage == fitting and coupon_ok):
            status = "OPTIONAL" if optional and not (stage == fw and has(ee)) else "TODO"
        elif failing or tags["UNKNOWN"] or tags["ESTIMATED"]:
            status = "BLOCKED" if failing or stage in blockers else "IN_PROGRESS"
        elif (stage in verified and not verified[stage]) or (stage == docs and len(paths) < 2):
            status = "IN_PROGRESS"
        else:
            status = "DONE"
        if status in {"TODO", "BLOCKED", "IN_PROGRESS"} or (status == "DONE" and stage in blockers):
            if stage == cad and fitting in blockers and meshes:
                pending.append((fitting, blockers[fitting]))
            else:
                pending.append((stage, blockers.get(stage, f"review or complete the {stage} handoff")))
        shown = ", ".join(p.relative_to(root).as_posix() for p in paths[:3]) or "no artifacts"
        if len(paths) > 3:
            shown += f" (+{len(paths) - 3} more)"
        print(f"{stage}: {status} - {shown}; UNKNOWN={tags['UNKNOWN']}, ESTIMATED={tags['ESTIMATED']}")

    for stage, (script, (good, summary)) in checks.items():
        print(f"CHECK {script}: {'PASS' if good else 'FAIL'} - {summary}")
    for label, items, na in gates:
        status = "N/A" if na else f"BLOCKED ({'; '.join(action for _, action in items)})" if items else "READY"
        print(f"{label}: {status}")
    for warning in dict.fromkeys(warnings):
        print(f"WARN {warning}")
    options = pending or list(blockers.items())
    skill, action = options[0] if options else ("build-guide", "confirm the user's next bench or assembly step")
    print(f"NEXT: {skill} - {action}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("project_dir", nargs="?", default=".", type=Path)
    root = parser.parse_args().project_dir
    if not root.is_dir():
        print(f"FAIL project directory does not exist or is not a directory: {root}")
        return 1
    try:
        inspect(root.resolve())
    except (OSError, UnicodeError) as error:
        print(f"FAIL cannot inspect {root}: {error}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
