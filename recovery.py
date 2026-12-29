"""Recover three segments from P5 synthetic cumulative forecasts."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "alpha-decay-modeling"))
from synthetic import make_paths

DAYS = np.array([1, 4, 15])
C = np.tril(np.ones((3, 3)))
BP = 1e-4
FEES = (0, 5, 10, 20)


def segments(path):
    return np.add.reduceat(path, [0, 1, 5], axis=1)


def estimates(observed, cov):
    """Fixed Gaussian prior with independent daily means of SD 10 bp."""
    prior = np.diag(DAYS * (10 * BP) ** 2)
    gain = np.linalg.solve(C @ prior @ C.T + cov, C @ prior)
    return {
        "diff": np.diff(observed, axis=1, prepend=0.0),
        "ols": np.linalg.lstsq(C, observed.T, rcond=None)[0].T,
        "ridge": observed @ gain,
    }


def utility(predicted, target):
    """Single asset, piecewise constant units, flat at both boundaries."""
    risk = 10 * 0.01**2 * DAYS
    pos = np.clip(predicted / risk, -1, 1)
    turnover = np.abs(np.diff(pos, axis=1, prepend=0., append=0.)).sum(axis=1)
    gross = (pos * target - 0.5 * risk * pos**2).sum(axis=1)
    return turnover, gross[:, None] / BP - turnover[:, None] * FEES


def prior_example():
    paths = np.zeros((2, 20))
    paths[:, 1:3] = BP * np.array([[6, -2], [-2, 6]])
    return paths


def rmse(x):
    return np.sqrt(np.mean(x**2, axis=0)) / BP


def main():
    truth, H, observed, cov = make_paths(seed=42, n=256)
    target = segments(truth)
    clean = truth @ H.T
    exact = estimates(clean, cov)["diff"]
    print("H rank, condition, C condition", np.linalg.matrix_rank(H),
          np.linalg.cond(H), np.linalg.cond(C))
    print("clean max error bp", np.max(np.abs(exact - target)) / BP)
    print("analytic segment noise SD bp", np.sqrt(np.diag(
        np.linalg.solve(C, np.linalg.solve(C, cov).T))) / BP)
    print("prior example cumulative bp", prior_example() @ H.T / BP)
    baseline = None
    for name, pred in estimates(observed, cov).items():
        residual = pred @ C.T - observed
        turn, u = utility(pred, target)
        print(name, "segment RMSE bp", rmse(pred - target))
        print("reaggregation RMSE, bias bp", rmse(residual), residual.mean(axis=0) / BP)
        print("turnover, utility bp by fee", turn.mean(), u.mean(axis=0))
        mse = np.mean(((pred - target) / BP)**2, axis=1)
        if baseline is None:
            baseline = mse, u
        if name == "ridge":
            for label, delta in [("MSE improvement bp^2", baseline[0] - mse),
                                 ("utility improvement bp", u - baseline[1])]:
                mean = delta.mean(axis=0)
                se = delta.std(axis=0, ddof=1) / np.sqrt(len(delta))
                print(label, mean, "approx 95% CI", mean - 1.96 * se, mean + 1.96 * se)


if __name__ == "__main__":
    main()
