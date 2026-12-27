#!/usr/bin/env python3
"""Run from the plugin root: python3 skills/build-guide/tests/test_check_status.py."""

from datetime import datetime, timedelta, timezone
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "scripts/check_status.py"
BRIEF = "reference/project_brief.md"
SOURCES = "reference/sources.md"
ELECTRONICS = "reference/electronics_spec.md"
FIT = "reference/fit_log.md"


class CheckStatus(unittest.TestCase):
    def setUp(self):
        project = tempfile.TemporaryDirectory()
        self.addCleanup(project.cleanup)
        self.root = Path(project.name)

    def write(self, path, text="fixture"):
        file = self.root / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text, encoding="utf-8")

    def status(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), *args], cwd=self.root,
                              capture_output=True, text=True)

    def report(self):
        run = self.status()
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertEqual(run.stdout.count("\nNEXT:"), 1)
        return run.stdout

    def test_empty_project(self):
        report = self.report()
        self.assertIn("project-architect: TODO", report)
        self.assertIn("concept-sketcher: OPTIONAL", report)
        self.assertIn("NEXT: project-architect", report)
        self.assertEqual(list(self.root.iterdir()), [])

    def test_unresolved_facts_and_fenced_examples(self):
        self.write(BRIEF, "# Enclosure\n```md\nSkipped stages: research-refs\n```\n")
        self.write(SOURCES, "| Connector | UNKNOWN |\n| Hole | ESTIMATED |\n"
                            "````md\nUNKNOWN\n```\nESTIMATED\n````\n~~~\nUNKNOWN\n~~~\n")
        report = self.report()
        self.assertIn(f"research-refs: BLOCKED - {SOURCES}; UNKNOWN=1, ESTIMATED=1", report)
        self.assertIn("Order gate: BLOCKED", report)
        self.assertIn("NEXT: research-refs", report)

    def test_mechanical_project_skips_electronics(self):
        self.write(BRIEF, "- sKiPpEd StAgEs: `ee-esp32`, PCB-KICAD, firmware, industrial-design\n")
        self.write(ELECTRONICS, "UNKNOWN\n")
        report = self.report()
        for skill in ("ee-esp32", "pcb-kicad", "firmware", "industrial-design"):
            self.assertIn(f"{skill}: SKIPPED", report)
        self.assertIn("Power-up gate: N/A", report)
        self.assertNotIn("sourced power budget", report)
        self.assertIn("NEXT: research-refs", report)

    def verified_project(self):
        for path in (BRIEF, "reference/concept_sketch.svg", "reference/design_spec.md",
                     "pcb/board.kicad_pcb", "pcb/board.kicad_sch", "export/pcb/board-gerbers.zip",
                     "cad/case_freecad.py", "export/case.stl", "export/slice/case/plate_1.statistics.json",
                     "firmware/main.yaml", "render/exploded_view.png", "README.md", "BOM.md"):
            self.write(path)
        timestamp = datetime.now(timezone.utc).isoformat()
        # File and wall clocks can differ slightly in precision on some filesystems.
        earlier = (datetime.now(timezone.utc) - timedelta(seconds=2)).timestamp()
        for path in self.root.rglob("*"):
            if path.is_file():
                os.utime(path, (earlier, earlier))
        self.write(SOURCES, "Exact part VERIFIED\n" + f"Order parts reviewed: PASS {timestamp} — ordered variant\n")
        self.write(ELECTRONICS, "Power budget VERIFIED\n" + "".join(
            f"{label}: PASS {timestamp} — board revision A\n" for label in
            ("Power budget reviewed", "kicad_checks.sh", "check_pins.py",
             "check_firmware_pins.py", "Bench wiring reviewed")))
        timestamp = datetime.now(timezone.utc).isoformat()
        self.write(FIT, "Coupon MEASURED\n" + "".join(
            f"{label}: PASS {timestamp} — case and PETG profile\n" for label in
            ("Critical mating dimensions reviewed", "validate_freecad.FCMacro --final",
             "Coupon results reviewed", "slice_check.sh")))

    def test_verified_project(self):
        self.verified_project()
        report = self.report()
        for gate in ("Order", "Print", "Power-up"):
            self.assertIn(f"{gate} gate: READY", report)
        self.assertIn("NEXT: build-guide", report)

    def test_stale_and_missing_outputs_block_gates(self):
        self.verified_project()
        self.write("firmware/main.yaml", "pin: GPIO22\n")
        self.write("export/lid.stl")
        report = self.report()
        self.assertRegex(report, r"Power-up gate: BLOCKED .*check_firmware_pins\.py")
        self.assertRegex(report, r"Print gate: BLOCKED .*slice_check\.sh")

    def test_artifacts_alone_do_not_clear_gates(self):
        self.verified_project()
        self.write(SOURCES, "Exact part VERIFIED\n")
        self.write(ELECTRONICS, "Power budget VERIFIED\n")
        self.write(FIT, "# Fit log\n")
        report = self.report()
        for gate in ("Order", "Print", "Power-up"):
            self.assertIn(f"{gate} gate: BLOCKED", report)

    def test_unknown_tags_block_gates_despite_review_lines(self):
        self.verified_project()
        with open(self.root / SOURCES, "a", encoding="utf-8") as f:
            f.write("| USB-C breakout | UNKNOWN |\n")
        self.write("reference/design_spec.md", "| Lid lip | ESTIMATED |\n")
        report = self.report()
        self.assertRegex(report, r"Order gate: BLOCKED \(.*resolve 1 UNKNOWN item\(s\) in reference/sources\.md")
        self.assertRegex(report, r"Print gate: BLOCKED \(.*UNKNOWN/ESTIMATED dimension")

    def test_draft_export_routes_to_coupon_before_final_validation(self):
        self.write(BRIEF, "Skipped stages: research-refs, ee-esp32, pcb-kicad, firmware, industrial-design\n")
        self.write("export/case.stl")
        self.assertIn("NEXT: fit-check - print a tolerance coupon", self.report())

    def test_missing_project_returns_one(self):
        run = self.status("missing")
        self.assertEqual(run.returncode, 1)
        self.assertIn("project directory does not exist", run.stdout)


if __name__ == "__main__":
    unittest.main()
