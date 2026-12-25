import unittest
import numpy as np
from scipy.integrate import odeint
import sys, os

base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if base_dir not in sys.path:
    sys.path.insert(0, base_dir)

import implementation_tasks as tasks


class TestLevel5Bioswitch(unittest.TestCase):
    def test_bioswitch_rhs_values(self):
        kR0, kR1 = 0.22, 0.001
        kE0, kE1 = 0.8, 0.01
        K0, K1 = 0.01, 0.01
        E_tot = 0.5

        for R, E, V in [(50.0, 0.25, 0.0), (100.0, 0.05, 0.05)]:
            Ep = E_tot - E
            dR_exp = kR0 * Ep + V - kR1 * R
            dE_exp = kE0 * Ep / (Ep + K0) - kE1 * R * E / (E + K1)

            res = tasks.bioswitch_rhs(R, E, 0.0, V)
            self.assertEqual(len(res), 2)
            self.assertAlmostEqual(res[0], dR_exp, places=5)
            self.assertAlmostEqual(res[1], dE_exp, places=5)

    def test_bioswitch_bistable_memory(self):
        t_span = np.linspace(0, 60000, 600)

        def run_pulse(intensity):
            def rhs(state, t):
                S_t = intensity * np.exp(-((t - 30000.0) ** 2) / 2000000.0)
                return tasks.bioswitch_rhs(state[0], state[1], t, S_t)
            sol = odeint(rhs, [0.0, 0.5], t_span, rtol=1e-6, atol=1e-8)
            return float(sol[-1, 0])

        # Weak pulse falls back to OFF state (~0)
        final_low = run_pulse(0.02)
        self.assertLess(final_low, 5.0, f"Weak pulse should return to OFF state, got R={final_low:.2f}")

        # Strong pulse permanently latches into ON state (~103)
        final_high = run_pulse(0.15)
        self.assertGreater(final_high, 90.0, f"Strong pulse should latch into ON state, got R={final_high:.2f}")
        self.assertAlmostEqual(final_high, 103.02, delta=2.0)


if __name__ == '__main__':
    unittest.main()
