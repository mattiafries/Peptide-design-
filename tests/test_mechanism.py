import csv
import json
import tempfile
import unittest
from pathlib import Path

from src.mechanism import scenario, write_simulation


class SimulationTests(unittest.TestCase):
    def test_controls(self):
        self.assertEqual(scenario(0, 100).available_pct, 100)
        self.assertEqual(scenario(100, 0).available_pct, 100)
        self.assertEqual(scenario(100, 100).available_pct, 0)
        self.assertEqual(scenario(60, 50).available_pct, 70)

    def test_invalid_percentages(self):
        for x in (True, -1, 101, 2.5, None):
            with self.assertRaises(ValueError):
                scenario(x, 50)

    def test_report_and_csv_match_across_grid(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            write_simulation(folder)
            html = (folder / "report.html").read_text(encoding="utf-8")
            rows = json.loads(html.split("const rows = ")[1].split(";")[0])
            with (folder / "scenarios.csv").open(newline="") as stream:
                reader = csv.reader(stream)
                next(reader)
                self.assertEqual(rows, [list(map(float, row)) for row in reader])
        self.assertEqual(len(rows), 21 * 101)
        for i, (bound, blocking, free, available_bound, blocked, available) in enumerate(rows):
            self.assertEqual((bound, blocking), (i % 101, 5 * (i // 101)))
            self.assertAlmostEqual(free + available_bound, available)
            self.assertAlmostEqual(available + blocked, 100)
