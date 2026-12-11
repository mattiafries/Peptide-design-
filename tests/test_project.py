import json
import tempfile
import unittest
from pathlib import Path

from src.project import load_project


class ProjectTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.file = self.root / "project.json"
        self.trace = self.root / "example.pdb"
        self.trace.write_text(
            "ATOM      1  CA  ALA A   1       1.000   0.000   0.000\n"
            "ATOM      2  CA  GLY A   2       0.000   1.000   0.000\n"
            "ATOM      3  CA  SER A   3       0.000   0.000   1.000\n"
        )
        self.entry = {"file": "example.pdb", "chain": "A"}
        self.config = {"reference": self.entry, "models": [dict(self.entry, id="one")]}

    def load(self):
        self.file.write_text(json.dumps(self.config))
        return load_project(self.file)

    def test_paths_relative_to_project(self):
        project = self.load()
        self.assertEqual(project.models[0].structure.digest, project.reference.digest)

    def test_invalid_rules(self):
        for rules in ({"max_change": 0}, {"max_changes": True}, {"min_confidence": 101},
                      {"max_rmsd": float("nan")}, {"fixed_positions": ["4"]}, {"group_identity": -1}):
            self.config["rules"] = rules
            with self.subTest(rules=rules), self.assertRaises(ValueError):
                self.load()

    def test_duplicate_ids(self):
        self.config["models"] *= 2
        with self.assertRaisesRegex(ValueError, "Doppelte Modell-ID"):
            self.load()

    def test_mismatched_numbering(self):
        (self.root / "other.pdb").write_text(self.trace.read_text().replace("A   3", "A   5"))
        self.config["models"][0]["file"] = "other.pdb"
        with self.assertRaisesRegex(ValueError, "Positionen"):
            self.load()

    def test_duplicate_json_keys(self):
        self.file.write_text('{"models": [], "models": []}')
        with self.assertRaisesRegex(ValueError, "Doppeltes JSON-Feld"):
            load_project(self.file)
