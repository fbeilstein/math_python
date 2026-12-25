import unittest
import torch
import sys
import os

# Add parent directory to path to import implementation_tasks
base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if base_dir not in sys.path:
    sys.path.insert(0, base_dir)
import implementation_tasks as tasks


class TestFNOImplementation(unittest.TestCase):
    def test_spectral_conv1d(self):
        batch = 4
        in_channels = 3
        out_channels = 5
        N_x = 256
        modes = 16

        conv = tasks.SpectralConv1d(in_channels, out_channels, modes)
        x = torch.randn(batch, in_channels, N_x, requires_grad=True)

        out = conv(x)
        self.assertEqual(out.shape, (batch, out_channels, N_x))

        # Test differentiability
        loss = out.sum()
        loss.backward()
        self.assertIsNotNone(x.grad, "Input gradient is None (not differentiable)")
        self.assertIsNotNone(conv.weights.grad, "Weights gradient is None (parameters not updating)")

    def test_generate_temporal_features(self):
        batch = 8
        N_x = 128
        t = torch.rand(batch, 1)

        out = tasks.generate_temporal_features(t, N_x)
        self.assertEqual(out.shape, (batch, N_x, 10))

    def test_fno1d(self):
        batch = 2
        N_x = 256

        model = tasks.FNO1d(modes=16, width=32)
        # The forward pass of FNO1d expects: V, x_coord, t, psi0_re, psi0_im
        V = torch.randn(batch, N_x, 1)
        x_coord = torch.randn(batch, N_x, 1)
        t = torch.rand(batch, 1)
        psi0_re = torch.randn(batch, N_x, 1)
        psi0_im = torch.randn(batch, N_x, 1)

        out = model(V, x_coord, t, psi0_re, psi0_im)
        self.assertEqual(out.shape, (batch, N_x, 3))


if __name__ == '__main__':
    unittest.main()
