# P6 · Alpha deconvolution

Which segment returns can we identify from forecasts at several horizons with a common origin? Can a different prior on competitors’ response speed reverse a trade?

## Model and inputs

Let y = Hα + ε, where α contains daily conditional expected log returns for the next 20 trading days in decimal units. The three rows of H sum the first 1, 5 and 20 days. H has rank 3. Without noise, these observations identify the totals for day 1, days 2–5 and days 6–20. Adding 1 bp to day 2 and subtracting 1 bp from day 3 leaves every cumulative forecast unchanged.

Start with P5’s `synthetic.make_paths(seed=42, n=256)`. It returns the true daily means, H, noisy observations and noise covariance, with shapes (n,20), (3,20), (n,3) and (3,3). Historical work will require multi-horizon forecasts from P4 with a common origin.

## Validation and stopping rules

1. Verify interval boundaries, rank and conditioning. Differencing must recover all three segment totals exactly in the noiseless case, up to numerical precision.
2. Add correlated noise and compare differencing, least squares and regularization using segment RMSE, reaggregation error and net utility after costs. Retain differencing as the baseline if either error or utility fails to improve.
3. Fix the cumulative forecasts, risk and costs while switching between fast and slow response priors. Suspend daily timing if equally good fits imply opposite trades. Test Wiener filtering separately under stationary sliding convolution. Estimate spectra and tune penalties on training data only.
