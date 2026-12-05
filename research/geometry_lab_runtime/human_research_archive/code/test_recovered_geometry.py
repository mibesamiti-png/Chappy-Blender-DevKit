"""Synthetic smoke tests for recovered GL-RIG-06 helpers; no human data needed."""
import unittest

import numpy as np

from contact import centroid, hull, margin
from exact_tri import integer_points, intersects, tests


class RecoveredGeometryTests(unittest.TestCase):
    def test_original_triangle_cases(self):
        self.assertEqual(tests(), 7)

    def test_scaled_binary_coordinates(self):
        a, b, c, x, y, z = integer_points(
            [(0, 0, 0), (0.5, 0, 0), (0, 0.5, 0),
             (0.125, 0.125, -0.25), (0.125, 0.125, 0.25), (0.375, 0.125, 0)]
        )
        self.assertTrue(intersects((a, b, c), (x, y, z)))

    def test_support_hull_signed_margin(self):
        border = hull([(1, 1), (0.5, 0.5), (1, -1), (-1, 1), (-1, -1)])
        self.assertEqual(len(border), 4)
        self.assertAlmostEqual(margin(border, np.array([0.0, 0.0])), 1.0)
        self.assertAlmostEqual(margin(border, np.array([2.0, 0.0])), -1.0)
        self.assertIsNone(margin(hull([(0, 0), (1, 0)]), np.array([0.0, 1.0])))

    def test_signed_volume_and_centroid_on_box(self):
        points = np.array([
            [0, 0, 0], [2, 0, 0], [2, 4, 0], [0, 4, 0],
            [0, 0, 6], [2, 0, 6], [2, 4, 6], [0, 4, 6],
        ])
        faces = np.array([
            [3, 2, 1, 0], [4, 5, 6, 7], [0, 1, 5, 4],
            [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7],
        ])
        center, volume = centroid(points, faces)
        np.testing.assert_allclose(center, [1, 2, 3])
        self.assertAlmostEqual(volume, 48)


if __name__ == "__main__":
    unittest.main()
