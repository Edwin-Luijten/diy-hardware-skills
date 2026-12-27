#!/usr/bin/env python3
"""Inspect a hardware project's handoffs without writing files or running tools."""

import argparse
from collections import Counter
from datetime import datetime
from pathlib import Path
import re


BRIEF = "reference/project_brief.md"
SOURCES = "reference/sources.md"
ELECTRONICS = "reference/electronics_spec.md"
DESIGN = "reference/design_spec.md"
FIT = "reference/fit_log.md"
TAGS = re.compile(r"\b(VERIFIED|MEASURED|ESTIMATED|ASSUMED|UNKNOWN)\b")
STAGES = (
    ("project-architect", (BRIEF,), False),
    ("concept-sketcher", ("reference/concept_sketch.svg", "reference/concept_sketch_alt.svg"), True),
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


def recorded(lines, label, inputs=()):
    """Use the latest handoff entry, and reject tool evidence older than its inputs."""
    pattern = re.compile(rf"^\s*(?:[-*] )?{re.escape(label)}: (PASS|FAIL) (\S+) — \S")
    entries = [match for line in lines if (match := pattern.match(line))]
    if not entries or entries[-1][1] != "PASS":
        return False
    try:
        stamp = datetime.fromisoformat(entries[-1][2].replace("Z", "+00:00"))
        return (stamp.tzinfo is not None
                and max((f.stat().st_mtime for f in inputs), default=0)
                <= stamp.timestamp() <= datetime.now().timestamp())
    except ValueError:
        return False


def inspect(root):
    handoffs = {name: list(markdown((root / name).read_text(encoding="utf-8")))
                if (root / name).is_file() else []
                for name in (BRIEF, SOURCES, ELECTRONICS, DESIGN, FIT, "BOM.md")}
    counts = {
        name: Counter(TAGS.findall("\n".join(line for line in lines if "· Tags:" not in line)))
        for name, lines in handoffs.items()
    }
    skipped = set()
    for line in handoffs[BRIEF]:
        match = re.match(r"^\s*(?:[-*] )?skipped stages:\s*(.*)$", line, re.I)
        if match:
            skipped = {name.strip(" \t`").lower() for name in match[1].split(",")}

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
        return recorded(handoffs[name], label,
                        (path for stage in stages if stage not in skipped for path in observed[stage]
                         if path != root / name))

    cad = "cad-freecad"
    pcb = "pcb-kicad"
    ee = "ee-esp32"
    fw = "firmware"
    fitting = "fit-check"
    slicing = "print-prep"
    research = "research-refs"
    boards = {p.stem for p in observed[pcb] if p.suffix == ".kicad_pcb"}
    schematics = {p.stem for p in observed[pcb] if p.suffix == ".kicad_sch"}
    archives = {p.stem.removesuffix("-gerbers") for p in observed[pcb] if p.suffix == ".zip"}
    pcb_ok = boards and boards == schematics and boards <= archives and passed(
        ELECTRONICS, "kicad_checks.sh", pcb)
    pins_ok = has(ee) and passed(ELECTRONICS, "check_pins.py", ee)
    parity_ok = has(fw) and passed(ELECTRONICS, "check_firmware_pins.py", ee, fw)
    meshes = {p.stem for p in observed[cad] if p.suffix.lower() in {".stl", ".3mf"}} if has(cad) else set()
    cad_ok = meshes and passed(FIT, "validate_freecad.FCMacro --final", cad, ee)
    coupon_ok = passed(FIT, "Coupon results reviewed") or passed(FIT, "Coupon explicitly waived", "project-architect")
    sliced = {p.parent.name for p in observed[slicing]}
    slice_ok = meshes and meshes <= sliced and passed(FIT, "slice_check.sh", cad, slicing)

    order = []
    if research not in skipped and not (has(research) and passed(SOURCES, "Order parts reviewed")):
        order.append((research, "verify exact variants and critical order items"))
    if ee not in skipped and not (has(ee) and passed(ELECTRONICS, "Power budget reviewed")):
        order.append((ee, "verify sourced power budget"))
    if has(pcb) and not pcb_ok:
        order.append((pcb, "run KiCad checks and review fabrication exports"))
    # A review line can't override facts still tagged UNKNOWN in the order handoffs.
    for stage, name in ((research, SOURCES), (ee, ELECTRONICS), ("docs-bom", "BOM.md")):
        if stage not in skipped and counts[name]["UNKNOWN"]:
            order.append((stage, f"resolve {counts[name]['UNKNOWN']} UNKNOWN item(s) in {name}"))

    printing = []
    if cad not in skipped and not (cad_ok and passed(FIT, "Critical mating dimensions reviewed", cad, ee)):
        printing.append((cad, "verify critical mating/mounting dimensions and run FreeCAD --final"))
    unsure = counts[DESIGN]["UNKNOWN"] + counts[DESIGN]["ESTIMATED"]
    if cad not in skipped and unsure:
        printing.append(("industrial-design", f"confirm {unsure} UNKNOWN/ESTIMATED dimension(s) in {DESIGN}"))
    if (fitting not in skipped or cad not in skipped or slicing not in skipped) and not coupon_ok:
        if fitting in skipped:
            printing.append((cad, "confirm and record the explicit tolerance coupon waiver"))
        else:
            printing.append((fitting, "print a tolerance coupon and record the measured fit, or confirm a waiver"))
    if slicing not in skipped and not slice_ok:
        printing.append((slicing, "run slice_check.sh on the final parts"))

    power = []
    if not pins_ok:
        power.append((ee, "run check_pins.py"))
    if fw not in skipped and not parity_ok:
        power.append((fw, "run check_firmware_pins.py"))
    if not passed(ELECTRONICS, "Bench wiring reviewed", ee, fw, pcb):
        power.append((ee, "check voltage, polarity and fusing with power disconnected; bench-test outside the enclosure"))

    gates = (
        ("Order gate", order, {research, ee, pcb} <= skipped),
        ("Print gate", printing, {cad, fitting, slicing} <= skipped),
        ("Power-up gate", power, ee in skipped),
    )
    verified = {ee: pins_ok, pcb: pcb_ok, cad: cad_ok, fitting: coupon_ok,
                slicing: slice_ok, fw: parity_ok}
    blockers = {}
    for _, items, na in gates:
        if not na:
            for skill, action in items:
                blockers.setdefault(skill, action)

    print("Project progress (DONE means handoff present; review it before acting)")
    pending = []
    for stage, _, optional in STAGES:
        paths = observed[stage]
        tags = sum((counts.get(p.relative_to(root).as_posix(), Counter()) for p in paths), Counter())
        if stage in skipped:
            status = "SKIPPED"
        elif not paths and not (stage == fitting and coupon_ok):
            status = "OPTIONAL" if optional and not (stage == fw and has(ee)) else "TODO"
        elif tags["UNKNOWN"] or tags["ESTIMATED"]:
            status = "BLOCKED" if stage in blockers else "IN_PROGRESS"
        elif (stage in verified and not verified[stage]) or (stage == "docs-bom" and len(paths) < 2):
            status = "IN_PROGRESS"
        else:
            status = "DONE"
        if status in {"TODO", "BLOCKED", "IN_PROGRESS"} or (status == "DONE" and stage in blockers):
            if stage == cad and fitting in blockers and any(p.suffix.lower() in {".stl", ".3mf"} for p in paths):
                pending.append((fitting, blockers[fitting]))
            else:
                pending.append((stage, blockers.get(stage, f"review or complete the {stage} handoff")))
        shown = ", ".join(p.relative_to(root).as_posix() for p in paths[:3]) or "no artifacts"
        if len(paths) > 3:
            shown += f" (+{len(paths) - 3} more)"
        print(f"{stage}: {status} - {shown}; UNKNOWN={tags['UNKNOWN']}, ESTIMATED={tags['ESTIMATED']}")

    for label, items, na in gates:
        status = "N/A" if na else f"BLOCKED ({'; '.join(action for _, action in items)})" if items else "READY"
        print(f"{label}: {status}")
    options = pending or list(blockers.items())
    skill, action = options[0] if options else ("build-guide", "confirm the user's next bench or assembly step")
    print(f"NEXT: {skill} - {action}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project_dir", nargs="?", default=".", type=Path)
    root = parser.parse_args().project_dir
    if not root.is_dir():
        print(f"FAIL project directory does not exist or is not a directory: {root}")
        return 1
    try:
        inspect(root)
    except (OSError, UnicodeError) as error:
        print(f"FAIL cannot inspect {root}: {error}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
