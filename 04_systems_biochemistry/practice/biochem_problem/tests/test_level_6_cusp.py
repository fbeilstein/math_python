import unittest
import numpy as np
import sys, os

base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if base_dir not in sys.path:
    sys.path.insert(0, base_dir)

import implementation_tasks as tasks


class TestLevel6Cusp(unittest.TestCase):
    def test_single_real_root(self):
        # Monostable regime: C^3 - wee1*C - cyclin = 0 has one real root
        c1 = tasks.cell_cycle_steady_state(2.0, 0.0, 0.0)
        self.assertAlmostEqual(c1, 2.0 ** (1.0 / 3.0), places=4)

        c2 = tasks.cell_cycle_steady_state(0.5, 0.5, 0.0)
        self.assertAlmostEqual(c2, 1.0, places=4)

        c3 = tasks.cell_cycle_steady_state(-0.5, 0.5, 0.0)
        self.assertAlmostEqual(c3, -1.0, places=4)

    def test_bistable_hysteresis(self):
        # Inside cusp (cyclin=0, wee1=3): stable roots are -sqrt(3) and +sqrt(3)
        self.assertAlmostEqual(tasks.cell_cycle_steady_state(0.0, 3.0, 1.5), np.sqrt(3.0), places=4)
        self.assertAlmostEqual(tasks.cell_cycle_steady_state(0.0, 3.0, -1.5), -np.sqrt(3.0), places=4)

        # Asymmetric bistable point (cyclin=1, wee1=3): stable roots ~ -1.5321 and +1.8794
        c_upper = tasks.cell_cycle_steady_state(1.0, 3.0, 2.0)
        c_lower = tasks.cell_cycle_steady_state(1.0, 3.0, -1.6)
        self.assertGreater(c_upper, 1.5)
        self.assertLess(c_lower, -1.0)
        self.assertAlmostEqual(c_upper ** 3 - 3.0 * c_upper - 1.0, 0.0, places=4)
        self.assertAlmostEqual(c_lower ** 3 - 3.0 * c_lower - 1.0, 0.0, places=4)

    def test_catastrophic_jump(self):
        # Crossing positive fold (wee1=3 -> fold at |cyclin|=2): from lower branch C=-1.5 to cyclin=3
        c_up = tasks.cell_cycle_steady_state(3.0, 3.0, -1.5)
        self.assertGreater(c_up, 2.0)
        self.assertAlmostEqual(c_up ** 3 - 3.0 * c_up - 3.0, 0.0, places=4)

        # Crossing negative fold: from upper branch C=1.5 to cyclin=-3
        c_down = tasks.cell_cycle_steady_state(-3.0, 3.0, 1.5)
        self.assertLess(c_down, -2.0)
        self.assertAlmostEqual(c_down ** 3 - 3.0 * c_down + 3.0, 0.0, places=4)


if __name__ == '__main__':
    unittest.main()
