"""Synthetic interface and policy checks."""
import unittest

import numpy as np

from strategy import BP, daily, fixed_schedule, paired, predictions, sharpe, solve
from synthetic import evaluate, make_paths, market


class StrategyChecks(unittest.TestCase):
    def setUp(self):
        self.truth, self.H, self.obs, self.cov, self.real, self.risk = paired(42, 32)

    def test_separate_streams(self):
        _, _, obs, _ = make_paths(42, 32)
        np.testing.assert_array_equal(self.obs, obs)
        state, raw, _ = market(42, 32)
        self.assertFalse(np.allclose(self.real, raw))
        self.assertEqual(state.shape, (32, 2))
        np.testing.assert_array_equal(self.real, paired(42, 32)[4])

    def test_segment_clock(self):
        p = predictions(self.obs, self.cov)
        np.testing.assert_allclose(daily(p["diff"]) @ self.H.T, self.obs, atol=1e-13)
        for v in p.values():
            np.testing.assert_allclose(np.add.reduceat(daily(v), [0, 1, 5], axis=1),
                                       v, atol=1e-13)

    def test_fixed_matches_p5(self):
        for fee in (0, 5, 10, 20):
            w = fixed_schedule(self.obs[:, 2], 20, self.risk, fee)
            match = solve(daily(predictions(self.obs, self.cov)["diff"]),
                          self.risk, fee, fixed=True)
            np.testing.assert_allclose(w, match, atol=1e-13)

    def test_short_horizon_and_liquidation(self):
        w = fixed_schedule(np.array([19, 21, -21])*BP, 5, self.risk, 10)
        self.assertTrue((w[:, 5:] == 0).all())
        np.testing.assert_array_equal(np.sign(w[:, 0]), [0, 1, -1])
        t, _, x, _ = evaluate(w, np.zeros_like(w), self.risk, 10)
        z = evaluate(w, np.zeros_like(w), self.risk, 0)[2]
        np.testing.assert_allclose(t, 2 * np.abs(w[:, 0]))
        np.testing.assert_allclose(z - x, t * BP * 10)

    def test_sharpe(self):
        self.assertTrue(np.isnan(sharpe(np.zeros(4))[0]))
        self.assertAlmostEqual(sharpe(np.array([1., 2., 3.]))[0], 2.)


if __name__ == "__main__":
    unittest.main()
