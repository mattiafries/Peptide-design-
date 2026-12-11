import tempfile
import unittest
from pathlib import Path

from src.structure import read_structure


TRACE = """ATOM      1  CA  ALA A   1       1.000   0.000   0.000
ATOM      2  CA  GLY A   2       0.000   1.000   0.000
ATOM      3  CA  SER A   2A      0.000   0.000   1.000
"""


class StructureTests(unittest.TestCase):
    def read(self, text):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "trace.pdb"
            path.write_text(text, encoding="utf-8")
            return read_structure(path, "A")

    def test_insertion_codes_and_chains(self):
        trace = self.read(TRACE + TRACE.replace(" A   ", " B   "))
        self.assertEqual(trace.positions, ("1", "2", "2A"))
        self.assertEqual(trace.sequence, "AGS")
        self.assertEqual(trace.coordinates[1].tolist(), [0, 1, 0])

    def test_invalid_traces(self):
        for text in (
            TRACE + TRACE, TRACE.replace(" CA ", " N  ", 1),
            TRACE.replace("1.000", "  nan"), TRACE.replace("1.000", "0.000"),
            TRACE.replace(" A   ", " B   "), TRACE.replace("ALA", "UNK"),
            TRACE.replace(" CA ", " CA A"), "MODEL        1\n" + TRACE + "ENDMDL\nMODEL        2",
        ):
            with self.subTest(text=text), self.assertRaises(ValueError):
                self.read(text)
