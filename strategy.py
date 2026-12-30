"""P6 paired strategy diagnostics. No market data or fitting."""
import numpy as np

# recovery connects the sibling P5 directory.
from recovery import BP, DAYS, FEES, estimates, segments
from cost_policy import paired, quadratic, solve
from synthetic import evaluate

SEED = 42
N = 2048


def fixed_schedule(total, horizon, risk, fee):
    """Scalar constrained optimum including an opening and a closing trade."""
    mask = (np.arange(20) < horizon).astype(float)
    denom = mask @ quadratic(risk) @ mask
    size = np.sign(total) * np.maximum(np.abs(total) - 2 * fee * BP, 0) / denom
    return size[:, None] * mask


def predictions(observed, cov):
    base = estimates(observed, cov)
    out = {"diff": base["diff"], "ridge": base["ridge"]}
    for key, alt in (("halfSD", cov / 4), ("doubleSD", cov * 4),
                     ("diagonal", np.diag(np.diag(cov)))):
        out[key] = estimates(observed, alt)["ridge"]
    return out


def daily(pred):
    return np.repeat(pred / DAYS, DAYS, axis=1)


def policies(observed, pred, risk, fee):
    """All decisions depend only on initial forecasts and fixed parameters."""
    fixed = {f"hold{h}": fixed_schedule(observed[:, j], h, risk, fee)
             for j, h in enumerate((1, 5, 20))}
    yield "cash", np.zeros((len(observed), 20))
    yield from fixed.items()
    yield "blend", sum(fixed.values()) / 3
    for key in ("diff", "ridge"):
        yield key + "IgnoreFee", solve(daily(pred[key]), risk, 0)
    for key, p in pred.items():
        yield key, solve(daily(p), risk, fee)


def interval(value, influence):
    half = 1.96 * influence.std(ddof=1) / np.sqrt(len(influence))
    return f"{value:.5f} [{value-half:.5f}, {value+half:.5f}]"


def sharpe(x):
    """Per-episode sample Sharpe and first-order influence for paired inference."""
    sd = x.std(ddof=1)
    if sd == 0:
        return np.nan, None
    z = (x - x.mean()) / sd
    sr = x.mean() / sd
    return sr, z - 0.5 * sr * (z**2 - 1)


def main():
    truth, H, observed, cov, realized, risk = paired(SEED, N)
    np.testing.assert_array_equal(H, np.arange(20) < np.cumsum(DAYS)[:, None])
    pred = predictions(observed, cov)
    mse = {k: np.mean(((v - segments(truth)) / BP)**2, axis=1)
           for k, v in pred.items()}
    for k, loss in mse.items():
        delta = mse["diff"] - loss
        print(k, "MSE bp^2", round(loss.mean(), 3), "gain", interval(delta.mean(), delta))

    print("fee name mean_bp sd_bp sharpe turnover utility_bp mean_cost_bp peak_abs")
    for fee in FEES:
        scores = {}
        for k, w in policies(observed, pred, risk, fee):
            turn, cost, net, utility = evaluate(w, realized, risk, fee)
            x = net / BP
            sr, influence = sharpe(x)
            scores[k] = (x, sr, influence, utility / BP)
            print(f"{fee} {k} {x.mean():.3f} {x.std(ddof=1):.3f} {sr:.5f} "
                  f"{turn.mean():.4f} {utility.mean()/BP:.3f} {cost.mean()/BP:.3f} "
                  f"{np.max(np.abs(w)):.3f}")
        for k in ("diff", "cash", "hold20", "blend", "ridgeIgnoreFee",
                  "halfSD", "doubleSD", "diagonal"):
            x, s, inf, u = scores["ridge"]
            x0, s0, inf0, u0 = scores[k]
            print("ridge minus", k, "net", interval((x-x0).mean(), x-x0),
                  "SR", interval(s-s0, inf-inf0) if inf0 is not None else "n/a",
                  "utility", interval((u-u0).mean(), u-u0))


if __name__ == "__main__":
    main()
