import csv
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class CommandTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.output = Path(temp.name)

    def cli(self, *args, success=True):
        result = subprocess.run(
            [sys.executable, ROOT / "pipeline.py", *args, "--output", self.output],
            cwd=self.output, capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0 if success else 2, result.stderr)
        if success:
            return Path(result.stdout.splitlines()[-1])
        return result.stderr

    def test_independent_offline_simulations(self):
        first = self.cli("pcsk9")
        second = self.cli("pcsk9")
        self.assertNotEqual(first, second)
        self.assertEqual(first.read_bytes(), second.read_bytes())
        self.assertTrue((first.parent / "manifest.json").exists())

    def test_demo(self):
        result = self.cli("compare", ROOT / "configs/demo.json")
        with result.open(newline="", encoding="utf-8") as stream:
            first, second, third = csv.DictReader(stream)
        self.assertAlmostEqual(float(first["rmsd_angstrom"]), 0.101675, places=5)
        self.assertEqual(second["representative"], first["id"])
        self.assertTrue(third["exclusions"])
        self.assertEqual(third["rank"], "")
        manifest = json.loads((result.parent / "manifest.json").read_text())
        self.assertEqual(len(manifest["models_sha256"]), 3)
        self.assertEqual(len((result.parent / "positions.csv").read_text().splitlines()), 19)

    def test_failed_runs_leave_no_partial_output(self):
        error = self.cli("compare", "missing.json", success=False)
        self.assertIn("missing.json", error)
        self.assertNotIn("Traceback", error)
        self.assertEqual(list(self.output.iterdir()), [])
