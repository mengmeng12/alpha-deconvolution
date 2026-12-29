import unittest
import numpy as np
from recovery import BP, C, estimates, make_paths, prior_example, segments, utility


class RecoveryTests(unittest.TestCase):
    def setUp(self):
        self.truth, self.H, self.y, self.cov = make_paths(seed=42, n=256)

    def test_contract(self):
        self.assertEqual(self.truth.shape, (256, 20))
        self.assertEqual(self.y.shape, (256, 3))
        np.testing.assert_array_equal(self.H, np.arange(20) < np.array([1, 5, 20])[:, None])
        self.assertEqual(np.linalg.matrix_rank(self.H), 3)
        np.testing.assert_allclose(self.cov, (7*BP)**2 * self.H @ self.H.T + (3*BP)**2 * np.eye(3))
        np.linalg.cholesky(self.cov)
        np.testing.assert_array_equal(self.y, make_paths()[2])

    def test_clean(self):
        clean = self.truth @ self.H.T
        np.testing.assert_allclose(segments(self.truth) @ C.T, clean, atol=1e-14)
        for p in estimates(clean, np.zeros_like(self.cov)).values():
            np.testing.assert_allclose(p, segments(self.truth), atol=1e-14)

    def test_noisy(self):
        out = estimates(self.y, self.cov)
        for name in ["diff", "ols"]:
            np.testing.assert_allclose(out[name] @ C.T, self.y, atol=1e-14)
        prior_precision = np.diag(1 / (np.array([1, 4, 15]) * 1e-6))
        grad = C.T @ np.linalg.solve(self.cov, (out["ridge"] @ C.T - self.y).T)
        np.testing.assert_allclose(grad + prior_precision @ out["ridge"].T, 0, atol=1e-9)

    def test_prior_reversal(self):
        paths = prior_example()
        np.testing.assert_allclose(paths @ self.H.T / BP, [[0, 4, 4]] * 2)
        np.testing.assert_array_equal(np.sign(paths[:, 1]), [1, -1])

    def test_boundary_cost(self):
        turn, u = utility(np.full((1, 3), 0.1), np.zeros((1, 3)))
        self.assertEqual(turn[0], 2)
        np.testing.assert_allclose(u[0] - u[0, 0], [0, -10, -20, -40])


if __name__ == "__main__":
    unittest.main()
