# P6 · Does denoising improve net performance?

## Protocol recorded before simulation

Use P5's paired generator with seed 42 and 2,048 independent 20-session single-asset episodes. Conditional means generate both the forecasts and the return process. Forecast errors and realized innovations use separate streams. Observe all three cumulative expected log returns once before entry. Commit to the entire daily schedule at entry. Start and end flat. Never observe another signal within an episode. No historical data or annualization.

**Primary test.** At 10 bp one way, compare generalized Ridge with differencing under the same P5 fee-aware optimizer. Measure the paired change in mean realized net payoff in bp per episode. Require its 95% lower bound above zero, improved nonannualized Sharpe, and a positive lower bound against cash to advance. Keep differencing if the segmentation MSE or utility comparison fails. Stress fees at 0, 5 and 20 bp. Report paired normal intervals over independent episodes and delta-method intervals for Sharpe differences. Treat secondary comparisons as descriptive. Cash Sharpe is undefined.

**Policies.** Use cash, fixed positions through day 1, 5 or 20 then cash, and an equal blend of those three schedules. Fixed positions optimize the same objective subject to their holding rule. Compare differencing and the original generalized Ridge (10 bp daily prior SD) with and without accounting for proportional fees in optimization. Apply actual fees in every score. Divide segment forecasts uniformly across days 1, 2–5 and 6–20. Uniform allocation is an assumption. Daily trades can smooth transitions but introduce no new forecast. Stress Ridge by halving or doubling assumed forecast noise SD and by dropping correlations. Keep the generated data and return risk fixed.

**Shared scoring.** Use P5's unconstrained quadratic program, conditional return covariance, risk aversion 10, quadratic impact 0.0002 and holding coefficient 0.00005. No leverage cap. Charge absolute changes including entry and liquidation. Report mean realized linearized payoff net of fees, impact and carry, sample SD, mean divided by sample SD at zero cash rate, turnover and risk-penalized utility. Compare segment MSE against conditional truth only for diagnostics. Identical constraints do not imply equal realized risk. Independent episodes have no historical drawdown.

## Decision and observed results

**Do not promote Ridge as a superior strategy.** Its segment estimates improved but its positions were smaller. At 10 bp the paired net difference against differencing was **−4.67 bp** (95% interval −7.50 to −1.85). The Sharpe difference was +0.00684 (−0.00021 to +0.01389). Utility rose by 2.47 bp (−0.35 to +5.29). Neither ratio improvement nor utility improvement is conclusive. Ridge beat cash by 7.88 bp (4.13 to 11.63), yet a simple 20-day position delivered a higher mean and similar Sharpe. Keep the fixed and differencing baselines.

### One-way fee of 10 bp

All payoffs, SDs, costs and utilities below are in bp per 20-session episode per unit of base notional. Turnover is total absolute traded units. Peak is the maximum absolute position across all paths and days. The blend averages positions before charging costs. Ignore-fee variants pay actual fees but plan at zero proportional fees.

| Schedule | Net | SD | Sharpe | Turnover | Cost | Utility | Peak |
|---|---:|---:|---:|---:|---:|---:|---:|
| Cash | 0 | 0 | undefined | 0 | 0 | 0 | 0 |
| Hold 1 | 0.060 | 23.276 | 0.00256 | 0.1346 | 1.455 | −0.183 | 1.945 |
| Hold 5 | 5.652 | 95.282 | 0.05932 | 0.4710 | 5.222 | 1.647 | 1.914 |
| Hold 20 | 12.349 | 134.680 | 0.09169 | 0.4133 | 4.739 | 3.275 | 1.147 |
| Equal blend | 6.228 | 67.279 | 0.09257 | 0.3390 | 3.598 | 4.107 | 1.325 |
| Difference, ignore fee | 7.618 | 208.538 | 0.03653 | 2.1131 | 23.934 | −13.235 | 3.527 |
| Ridge, ignore fee | 6.128 | 138.159 | 0.04435 | 1.3618 | 14.800 | −3.030 | 2.274 |
| Difference | 12.553 | 149.202 | 0.08413 | 0.6815 | 7.666 | 1.733 | 2.120 |
| Ridge | 7.878 | 86.600 | 0.09097 | 0.3173 | 3.441 | 4.204 | 1.177 |
| Ridge, half SD | 11.024 | 127.946 | 0.08616 | 0.5460 | 6.070 | 3.047 | 1.693 |
| Ridge, double SD | 2.524 | 29.807 | 0.08467 | 0.0709 | 0.737 | 2.097 | 0.413 |
| Ridge, diagonal | 9.539 | 97.841 | 0.09749 | 0.3716 | 4.064 | 4.915 | 1.424 |

Accounting for fees during Ridge optimization raised Sharpe by 0.04662 (0.02503 to 0.06822) relative to ignoring them, while the net difference of +1.75 bp (−1.48 to +4.98) remained uncertain. The objective prices risk and costs. Realized returns measure the outcome. Sharpe measures return per unit of dispersion but cannot assign a unique optimal position size.

### Stress checks

| Fee (bp) | Difference net | Ridge net | Ridge minus difference, paired 95% interval (bp) | Difference Sharpe | Ridge Sharpe |
|---|---:|---:|---:|---:|---:|
| 0 | 28.749 | 19.745 | −9.00 [−12.07, −5.94] | 0.13734 | 0.14233 |
| 5 | 18.313 | 11.795 | −6.52 [−9.51, −3.53] | 0.10505 | 0.10989 |
| 10 | 12.553 | 7.878 | −4.67 [−7.50, −1.85] | 0.08413 | 0.09097 |
| 20 | 6.550 | 3.529 | −3.02 [−5.51, −0.53] | 0.05786 | 0.05976 |

Three-segment MSE in bp² was 357.52 for differencing and 255.01 for Ridge. The paired reduction was 102.51 [88.82, 116.19]. Halving noise SD yielded 292.80, doubling yielded **427.35**, and dropping correlations yielded 208.22. Overstating noise can reverse the MSE advantage. The assumed independent daily prior does not match P5's correlated signal process. A diagonal noise model winning here does not establish that real errors are independent. We did not reselect the estimator from the stress results.

Round one used a position cap, simplified risk, conditional means and a different sample size. Its utility numbers cannot be compared directly. In this round common risk aversion still allows unequal leverage. A future comparison should calibrate a common ex ante risk target on separate training episodes. The current optimizer uses process risk without extra forecast uncertainty. Segment totals alone cannot identify within-segment timing or opponent reaction speed. No Wiener or historical test was run.

## Historical handoff proposed for P4 and P5

P4 should supply one row per security, decision and horizon, including a stable security key, model and data versions, training cutoff, forecast availability, decision close, entry close, exit close, label availability and out-of-sample expected cumulative **log return in decimal units**. Include aligned forecast errors from prior matured labels for estimating noise covariance and a separate estimate of tradable return risk. A rank, class probability or expected simple return cannot be substituted directly. All three forecasts must use the same decision and entry.

For a first pilot, form at month-end close, enter next session close and exit at entry plus 1, 5 or 20 sessions. Skip overlapping cohorts by a common calendar rule fixed before scoring. Use a shared eligible universe selected at decision time. Freeze all schedules before entry and handle missing marks explicitly. Fit risk, covariance and any scaling only on earlier matured labels. Purge split-crossing labels. Agree with P5 on common gross, risk, trading and position limits and charge actual drift-adjusted absolute changes, opening, liquidation, borrow and impact. Use chronological paired block intervals, report cash, turnover, realized net Sharpe and drawdown. Keep this pilot pending until timestamps, signal units and costs are audited.

## Reproduction

Use Python 3 and NumPy. Place P5's `alpha-decay-modeling` as a sibling with `cost_policy.py` and `synthetic.py`. The run uses `paired` to avoid coupling forecast noise to realized shocks, `solve` for the fee-aware schedule, and `evaluate` for every payoff. Ten tests passed including the five from round one.

```sh
python -B -m unittest -v
python -B strategy.py
```
