import unittest
import numpy as np
import sys, os

base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if base_dir not in sys.path:
    sys.path.insert(0, base_dir)

import implementation_tasks as tasks


class TestLevel5Absorber(unittest.TestCase):

    def setUp(self):
        self.N  = 512
        self.gf = 0.1
        self.ones = np.ones(self.N, dtype=complex)

    def test_returns_array(self):
        masked = tasks.apply_absorbing_mask(self.ones, self.gf)
        self.assertIsInstance(masked, np.ndarray)
        self.assertEqual(len(masked), self.N)

    def test_values_in_range(self):
        mask = np.abs(tasks.apply_absorbing_mask(self.ones, self.gf))
        self.assertTrue(np.all(mask >= 0) and np.all(mask <= 1.0 + 1e-12),
                        "All mask values must be in [0, 1].")

    def test_edges_near_zero(self):
        mask = np.abs(tasks.apply_absorbing_mask(self.ones, self.gf))
        self.assertAlmostEqual(float(mask[0]),  0.0, delta=0.01, msg="mask[0] must be ~ 0.")
        self.assertAlmostEqual(float(mask[-1]), 0.0, delta=0.01, msg="mask[-1] must be ~ 0.")

    def test_center_near_one(self):
        mask = np.abs(tasks.apply_absorbing_mask(self.ones, self.gf))
        center_val = float(mask[self.N // 2])
        self.assertAlmostEqual(center_val, 1.0, delta=1e-6, msg="Interior must be 1.")

    def test_norm_decreases_after_mask(self):
        """After evolving into the absorbing edge, norm should decrease."""
        L  = 40.0
        x  = np.linspace(-L/2, L/2, self.N, endpoint=False)
        dx = x[1] - x[0]
        V  = np.zeros(self.N)
        psi = tasks.gaussian_packet(self.N, dx, -L/2, 18.0, 1.0, 8.0)
        for _ in range(200):
            psi = tasks.split_operator_step(psi, V, dx, 0.002)
            psi = tasks.apply_absorbing_mask(psi, self.gf)
        norm = np.sum(np.abs(psi)**2) * dx
        self.assertLess(norm, 0.95, "Absorber should decrease the norm over time.")


if __name__ == '__main__':
    unittest.main()

