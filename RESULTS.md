# P6 · Recovering segment returns from noisy forecasts

**2026-12-29 · First simulation.** We used 256 independent paths from P5’s `make_paths` with seed 42. The primary comparison is the equally weighted three-segment MSE in bp² under differencing versus fixed generalized Ridge. Require a positive paired improvement interval to claim stable gains. Segment RMSE, reaggregation residuals and net utility are diagnostics.

Fix the prior standard deviation of each daily mean at 10 bp without tuning. Hold a fixed number of units of one asset within each segment, capped at ±1. Start and end flat. Use one-way fees of 0, 5, 10 and 20 bp, daily risk of 1% and risk aversion of 10. Retain differencing as the baseline if utility fails to improve. Reject daily identification if equally good fits imply opposite directions.

## Interface and reproduction

Place [P5](https://github.com/mengmeng12/alpha-decay-modeling) beside this repository under the directory name `alpha-decay-modeling`. From this repository’s root, run the following commands with Python 3 and NumPy.

```sh
python -B -m unittest -v
python -B recovery.py
```

Five tests passed. P5 generates daily conditional means from two AR(1) components with coefficients 0.45 and 0.94. Observations y are noisy cumulative expected log returns over 1, 5 and 20 trading days from the same entry point, in decimal units. H sums daily values over those horizons. Forecast noise covariance is (7 bp)² HHᵀ + (3 bp)² I. Estimators receive only observations and the known noise covariance. Scoring uses the true conditional means.

H has rank 3 and a ratio of 5.32 between its largest and smallest nonzero singular values. The daily solution has 17 free directions. Let s contain the three segment totals. Then y = Cs + ε, where C is a 3 × 3 lower triangular matrix of ones with condition number 4.05. With no noise, differencing recovered all three totals with a maximum absolute error below 1e−12 bp.

## Segment recovery

Generalized Ridge assigns independent zero-mean priors to the three totals, with variances of (10 bp)² multiplied by 1, 4 and 15 respectively. The fit weights errors by the inverse noise covariance. All entries are in bp. Reaggregation compares fitted cumulative values with observations at days 1, 5 and 20, in that order.

| Method | Day 1 RMSE | Days 2–5 RMSE | Days 6–20 RMSE | Reaggregation RMSE | Mean reaggregation bias |
|---|---:|---:|---:|---|---|
| Differencing |7.39|15.88|25.07|≈ 0 / 0 / 0|≈ 0 / 0 / 0|
| Least squares |7.39|15.88|25.07|≈ 0 / 0 / 0|≈ 0 / 0 / 0|
| Generalized Ridge |6.64|13.11|21.60|4.83 / 11.76 / 25.07|0.10 / 0.47 / 1.50|

We averaged squared error across the three segments within each path. Differencing MSE minus Ridge MSE averaged **84.21 bp²** with a paired normal-approximation 95% interval of [49.45, 118.97] across independent paths. Differencing and least squares reproduce the noisy observations exactly, retaining their noise. Ridge reduces segment error in this simulation at the cost of deviating from observed cumulative values.

## Trading diagnostic and counterexample

Divide each predicted segment total by the product of risk aversion, daily variance and segment length. Clip to the position limit. Keep the rule fixed and charge for entry, rebalancing and liquidation. The table reports absolute turnover and mean conditional net utility in bp per unit of notional over 20 days. Utility uses a linear log-return approximation less a variance penalty and trading fees. The calculation uses synthetic conditional means. Actual fills and P5’s full execution model remain outside this test.

| Method | Absolute turnover | 0 bp | 5 bp | 10 bp | 20 bp |
|---|---:|---:|---:|---:|---:|
| Differencing or least squares |1.89|11.19|1.74|−7.71|−26.61|
| Generalized Ridge |1.47|12.39|5.04|−2.31|−17.01|

Ridge reduced position sizes and turnover. At 10 and 20 bp, both approaches underperformed cash. Retain both benchmarks and stress-test misspecification of the unknown real-world noise covariance next.

Consider two paths with returns of (+6, −2) or (−2, +6) bp on days 2 and 3 and zero elsewhere. Both produce cumulative forecasts of (0, 4, 4) bp. With zero fees, symmetric risk and trading restricted to day 2, the two priors imply opposite trades. Three cumulative observations alone cannot justify daily timing or identify a competitor’s reaction speed. This study used no market data. The stationary-convolution Wiener experiment remains pending.
