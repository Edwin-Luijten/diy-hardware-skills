#!/usr/bin/env python3
"""Regression tests for check_status.py. Stdlib only.
Usage from the plugin root: python3 skills/build-guide/tests/test_check_status.py
"""
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib


SCRIPT = Path(__file__).resolve().parents[1] / "scripts/check_status.py"
BRIEF = "reference/project_brief.md"
SOURCES = "reference/sources.md"
ELECTRONICS = "reference/electronics_spec.md"
FIT = "reference/fit_log.md"
SPEC = ("MCU family: esp32\nWi-Fi used: yes\n\n## Pin Assignment\n"
        "| Signal | GPIO | Direction | Notes | Tag |\n|---|---|---|---|---|\n"
        "| I2C SDA | GPIO21 | io | BME280 | ASSUMED |\n\n"
        "## Power Budget\n| Load | Peak mA | Tag |\n|---|---|---|\n| MCU + Wi-Fi | 350 | VERIFIED |\n\n")
SVG = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10">'
       "<text>SCHEMATIC · NOT TO SCALE</text></svg>")


def png():
    raw = b"".join(b"\0" + bytes((x * 15 + y * 7) % 256 for x in range(16) for _ in range(3)) for y in range(16))
    chunk = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 16, 16, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


class CheckStatus(unittest.TestCase):
    def setUp(self):
        project = tempfile.TemporaryDirectory()
        self.addCleanup(project.cleanup)
        self.root = Path(project.name)

    def write(self, path, text="fixture"):
        file = self.root / path
        file.parent.mkdir(parents=True, exist_ok=True)
        (file.write_bytes if isinstance(text, bytes) else file.write_text)(text)

    def append(self, path, text):
        with open(self.root / path, "a", encoding="utf-8") as f:
            f.write(text)

    def status(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), *args], cwd=self.root,
                              capture_output=True, text=True)

    def report(self):
        run = self.status()
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertEqual(run.stdout.count("\nNEXT:"), 1, run.stdout)
        return run.stdout

    def verified_project(self):
        for path in (BRIEF, "reference/design_spec.md", "pcb/board.kicad_pcb", "pcb/board.kicad_sch",
                     "export/pcb/board-gerbers.zip", "cad/case_freecad.py", "export/case.stl",
                     "export/slice/case/plate_1.statistics.json", "README.md", "BOM.md"):
            self.write(path)
        self.write("reference/concept_sketch.svg", SVG)
        self.write("render/exploded_view.png", png())
        self.write("firmware/main.yaml", "i2c:\n  sda: GPIO21\n")
        self.write(SOURCES, "Exact part VERIFIED\n- Order parts reviewed: PASS - ordered the 4 MB variant\n")
        self.write(ELECTRONICS, SPEC + "Power budget reviewed: pass\n"
                   "kicad_checks.sh: PASS 2099-01-01 - rev A\n"
                   "* Bench wiring reviewed — PASS — 3.3V checked, no shorts\n")
        self.write(FIT, "Coupon MEASURED\nCritical mating dimensions reviewed: PASS\n"
                        "validate_freecad.FCMacro --final: PASS 2099-01-01T10:00\n"
                        "Coupon results reviewed: PASS - 4.2 mm hole fits\n"
                        "slice_check.sh: PASS 2099-01-01 - 42 g\n")

    def test_empty_project(self):
        report = self.report()
        self.assertIn("project-architect: TODO", report)
        self.assertIn("concept-sketcher: OPTIONAL", report)
        self.assertIn("NEXT: project-architect", report)
        self.assertNotIn("CHECK", report)
        self.assertEqual(list(self.root.iterdir()), [])

    def test_unresolved_facts_and_fenced_examples(self):
        self.write(BRIEF, "# Enclosure\n```md\nBuild type: quick-print\n```\n")
        self.write(SOURCES, "| Connector | UNKNOWN |\n| Hole | ESTIMATED |\n"
                            "````md\nUNKNOWN\n```\nESTIMATED\n````\n~~~\nUNKNOWN\n~~~\n")
        report = self.report()
        self.assertIn(f"research-refs: BLOCKED - {SOURCES}; UNKNOWN=1, ESTIMATED=1", report)
        self.assertIn("Order gate: BLOCKED", report)
        self.assertIn("NEXT: research-refs", report)

    def test_quick_print_preset(self):
        self.write(BRIEF, "Build type: quick-print\n")
        report = self.report()
        for skill in ("concept-sketcher", "research-refs", "ee-esp32", "pcb-kicad", "industrial-design",
                      "firmware", "render-blender"):
            self.assertIn(f"{skill}: SKIPPED", report)
        self.assertIn("cad-freecad: TODO", report)
        self.assertIn("Order gate: N/A", report)
        self.assertIn("Power-up gate: N/A", report)
        self.assertIn("NEXT: cad-freecad", report)
        self.assertIn("build type: quick-print", report)

    def test_mechanical_preset(self):
        self.write(BRIEF, "- Build type: `Mechanical`\n")
        self.write(ELECTRONICS, "UNKNOWN\n")
        report = self.report()
        for skill in ("ee-esp32", "pcb-kicad", "firmware"):
            self.assertIn(f"{skill}: SKIPPED", report)
        self.assertIn("render-blender: OPTIONAL", report)
        self.assertIn("industrial-design: TODO", report)
        self.assertIn("Power-up gate: N/A", report)
        self.assertNotIn("CHECK check_pins.py", report)
        self.assertIn("NEXT: research-refs", report)

    def test_unknown_build_type_warns(self):
        self.write(BRIEF, "Build type: robot\n")
        self.assertIn("WARN unknown Build type 'robot'", self.report())

    def test_verified_project_runs_live_checks(self):
        self.verified_project()
        report = self.report()
        for script in ("check_pins.py", "check_firmware_pins.py", "check_docs.py", "check_sketch.py", "check_images.py"):
            self.assertIn(f"CHECK {script}: PASS", report)
        for gate in ("Order", "Print", "Power-up"):
            self.assertIn(f"{gate} gate: READY", report)
        self.assertNotIn("WARN", report)
        self.assertIn("NEXT: build-guide", report)

    def test_live_check_failures_block(self):
        self.verified_project()
        self.write("firmware/main.yaml", "i2c:\n  sda: GPIO22\n")
        self.write("reference/concept_sketch.svg", "<svg><text>to scale</text></svg>")
        self.write("export/lid.stl")
        report = self.report()
        self.assertIn("CHECK check_firmware_pins.py: FAIL", report)
        self.assertRegex(report, r"Power-up gate: BLOCKED .*fix check_firmware_pins\.py failures")
        self.assertIn("concept-sketcher: BLOCKED", report)
        self.assertRegex(report, r"Print gate: BLOCKED .*slice_check\.sh")

    def test_artifacts_alone_do_not_clear_gates(self):
        self.verified_project()
        self.write(SOURCES, "Exact part VERIFIED\n")
        self.write(ELECTRONICS, SPEC)
        self.write(FIT, "# Fit log\n")
        report = self.report()
        for gate in ("Order", "Print", "Power-up"):
            self.assertIn(f"{gate} gate: BLOCKED", report)
        self.assertIn("CHECK check_pins.py: PASS", report)

    def test_latest_fail_overrides_pass(self):
        self.verified_project()
        self.append(ELECTRONICS, "Bench wiring reviewed: FAIL - 5 V on the 3V3 rail\n")
        self.assertRegex(self.report(), r"Power-up gate: BLOCKED \(check voltage")

    def test_check_only_slice_warns(self):
        self.verified_project()
        self.write("export/slice/case/profiles.txt", "CHECK-ONLY (bundled)\n")
        report = self.report()
        self.assertIn("Print gate: READY", report)
        self.assertIn("WARN export/slice/case used bundled check-only profiles", report)

    def test_power_budget_must_be_known_before_power_up(self):
        self.verified_project()
        text = (self.root / ELECTRONICS).read_text().replace("| 350 | VERIFIED |", "| | UNKNOWN |")
        self.write(ELECTRONICS, text)
        self.assertRegex(self.report(), r"Power-up gate: BLOCKED \(fill the Power Budget table")
        self.write(ELECTRONICS, text.replace("## Power Budget", "## Notes"))
        self.assertRegex(self.report(), r"Power-up gate: BLOCKED \(fill the Power Budget table")

    def test_old_date_warns_but_does_not_block(self):
        self.verified_project()
        self.append(ELECTRONICS, "Bench wiring reviewed: PASS 2000-01-01 - older check\n")
        report = self.report()
        self.assertIn("Power-up gate: READY", report)
        self.assertIn("WARN 'Bench wiring reviewed' is dated before", report)

    def test_unknown_tags_block_gates_despite_review_lines(self):
        self.verified_project()
        self.append(SOURCES, "| USB-C breakout | UNKNOWN |\n")
        self.write("reference/design_spec.md", "| Lid lip | ESTIMATED |\n")
        report = self.report()
        self.assertRegex(report, r"Order gate: BLOCKED \(.*resolve 1 UNKNOWN item\(s\) in reference/sources\.md")
        self.assertRegex(report, r"Print gate: BLOCKED \(.*UNKNOWN/ESTIMATED dimension")

    def test_draft_export_routes_to_coupon_before_final_validation(self):
        self.write(BRIEF, "Build type: quick-print\n")
        self.write("export/case.stl")
        self.assertIn("NEXT: fit-check - print a tolerance coupon", self.report())

    def test_missing_project_returns_one(self):
        run = self.status("missing")
        self.assertEqual(run.returncode, 1)
        self.assertIn("project directory does not exist", run.stdout)


if __name__ == "__main__":
    unittest.main()
