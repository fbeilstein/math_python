import unittest
import torch
import sys
import os

base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if base_dir not in sys.path:
    sys.path.insert(0, base_dir)
import implementation_tasks as tasks


class TestTomographyImplementation(unittest.TestCase):
    def test_pt_split_operator_step(self):
        N = 256
        x = torch.linspace(-10, 10, N)
        psi = torch.exp(-(x**2) / 2) + 0j
        psi = psi / torch.sqrt(torch.sum(torch.abs(psi)**2))

        k_sq = torch.ones(N)
        V = torch.zeros(N)
        dt = 0.01

        psi.requires_grad = True

        psi_next = tasks.pt_split_operator_step(psi, k_sq, V, dt)
        self.assertEqual(psi_next.shape, (N,))

        norm_diff = torch.abs(torch.sum(torch.abs(psi_next)**2) - 1.0).item()
        self.assertLess(norm_diff, 1e-4, "Evolution is not unitary (norm not preserved)")

        loss = torch.sum(torch.abs(psi_next)**2)
        loss.backward()
        self.assertIsNotNone(psi.grad, "Gradients not flowing through pt_split_operator_step")

    def test_grid_potential(self):
        N = 512
        model = tasks.GridPotential(N)

        out = model()
        self.assertEqual(out.shape, (N,))

        loss = out.sum()
        loss.backward()
        self.assertIsNotNone(model.V_raw.grad, "Gradients not flowing through GridPotential")

    def test_run_teacher_forcing(self):
        N = 256
        V_pred = torch.zeros(N, requires_grad=True)

        # Mock some observations
        psi0 = torch.ones(N, dtype=torch.complex64)
        psi1 = torch.ones(N, dtype=torch.complex64) * 0.9

        observations = [(0, psi0), (10, psi1)]
        k_sq = torch.ones(N)
        dt = 0.01

        loss = tasks.run_teacher_forcing(V_pred, observations, psi0, k_sq, dt)
        self.assertGreaterEqual(loss.item(), 0.0, "Loss should be non-negative")

        loss.backward()
        self.assertIsNotNone(V_pred.grad, "Gradients not flowing through run_teacher_forcing")


if __name__ == '__main__':
    unittest.main()
