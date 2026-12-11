import unittest
from dataclasses import replace

import numpy as np

from src.compare import compare, superpose
from src.project import Model, Project, Rules
from src.structure import Structure


POINTS = np.array([[0., 0., 0.], [1., 0., 0.], [0., 2., 0.], [0., 0., 3.]])
REFERENCE = Structure(("1", "2", "3", "4"), "AAAA", POINTS, "test")


class GeometryTests(unittest.TestCase):
    def test_rigid_transform(self):
        moved = POINTS[:, [2, 0, 1]] + [3, -1, 7]
        rmsd, distances = superpose(POINTS, moved)
        self.assertEqual(rmsd, 0)
        np.testing.assert_array_equal(distances, np.zeros(4))

    def test_reflection_is_not_a_rotation(self):
        self.assertGreater(superpose(POINTS, -POINTS)[0], 0.5)

    def test_known_scale_error(self):
        rmsd, distances = superpose(POINTS, 2 * POINTS)
        np.testing.assert_allclose(distances, np.linalg.norm(POINTS - POINTS.mean(axis=0), axis=1))
        self.assertAlmostEqual(rmsd, np.sqrt(2.625))


class ReviewTests(unittest.TestCase):
    def test_group_against_representative_only(self):
        models = tuple(Model(name, replace(REFERENCE, sequence=sequence)) for name, sequence in
                       (("C", "GGAA"), ("B", "GAAA"), ("A", "AAAA")))
        rows = compare(Project({}, REFERENCE, models, Rules(group_identity=0.75)))
        self.assertEqual([r.model.id for r in rows], ["A", "B", "C"])
        self.assertEqual([r.representative for r in rows], ["A", "A", "C"])
        self.assertEqual([r.rank for r in rows], [1, 2, 3])

    def test_excluded_models_never_represent_a_group(self):
        models = (Model("A", REFERENCE), Model("B", REFERENCE, 50))
        rules = Rules(max_rmsd=0, min_confidence=50)
        good, missing = compare(Project({}, REFERENCE, models, rules))
        self.assertEqual(good.representative, "B")
        self.assertIsNone(missing.rank)
        self.assertIsNone(missing.representative)
        self.assertIn("Konfidenz fehlt", missing.exclusions)

    def test_all_exclusions_are_reported(self):
        model = Model("X", replace(REFERENCE, coordinates=-POINTS, sequence="GGAA"), 0)
        rules = Rules(max_rmsd=0, min_confidence=50, max_changes=1, fixed_positions=("2",))
        row, = compare(Project({}, REFERENCE, (model,), rules))
        self.assertEqual(len(row.exclusions), 4)
        self.assertEqual(row.changes, ("1", "2"))
