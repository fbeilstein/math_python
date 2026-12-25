import unittest
import numpy as np
from scipy.integrate import odeint
import sys, os

base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if base_dir not in sys.path:
    sys.path.insert(0, base_dir)

import implementation_tasks as tasks

class TestLevel3Myxococcus(unittest.TestCase):
    def test_frz_pathway(self):
        # Check derivatives at midpoint (symmetric between modified/unmodified conventions for FrzCD & FrzE)
        state = [0.5, 0.5, 0.5]
        signal = 0.1
        
        k0 = 1.0; k1 = 4.0; k2 = 4.0
        kbar0 = 0.08 + signal # 0.18
        kbar1 = 2.0; kbar2 = 2.0
        K0=0.005; K1=0.005; K2=0.005
        Kbar0=0.01; Kbar1=0.005; Kbar2=0.005
        
        dFrzF = k0*(1-0.5)*(1-0.5)/(1-0.5+K0) - kbar0*0.5/(0.5+Kbar0)
        dFrzCD = kbar1*(1-0.5)/(1-0.5+Kbar1) - k1*(1-0.5)*0.5/(0.5+K1)
        dFrzE = kbar2*(1-0.5)/(1-0.5+Kbar2) - k2*(1-0.5)*0.5/(0.5+K2)
        
        res = tasks.frz_pathway_rhs(state[0], state[1], state[2], 0.0, signal)
        
        self.assertEqual(len(res), 3)
        self.assertAlmostEqual(res[0], dFrzF, places=4)
        self.assertAlmostEqual(res[1], dFrzCD, places=4)
        self.assertAlmostEqual(res[2], dFrzE, places=4)

    def test_frz_oscillations(self):
        # Verify the pathway produces sustained bounded oscillations under C-signal
        t = np.linspace(0, 100, 1000)
        sol = odeint(lambda y, ti: tasks.frz_pathway_rhs(y[0], y[1], y[2], ti, 0.1), [1.0, 1.0, 1.0], t)
        steady = sol[400:]
        self.assertTrue(np.all(np.isfinite(steady)), "ODE integration produced non-finite values")
        self.assertTrue(np.all(steady >= -0.05) and np.all(steady <= 1.05), "Concentrations left [0, 1]")
        for i, name in enumerate(["FrzF", "FrzCD", "FrzE"]):
            amp = float(np.max(steady[:, i]) - np.min(steady[:, i]))
            self.assertGreater(amp, 0.3, f"{name} did not oscillate (amplitude={amp:.3f})")

if __name__ == '__main__':
    unittest.main()
