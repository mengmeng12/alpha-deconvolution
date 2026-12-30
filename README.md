# P6 · Multi-Horizon Alpha Deconvolution

Which parts of a daily return forecast can three cumulative forecasts identify?

**Round two · 2026-12-30**

[Strategy protocol and simulated trading comparisons](ROUND2.md) · [Research review](https://github.com/mengmeng12/alpha-research-inputs/blob/main/ROUND2_REVIEW.md)

**Simulated paths · 2026-12-29**

Three cumulative forecasts constrain three segment totals. Generalized Ridge reduced the error in this simulation. At a 10 bp one-way fee, both Ridge and differencing produced negative net utility.

[Results and reproduction steps](RESULTS.md) · [Research plan](PLAN.md) · [Cross-project review](https://github.com/mengmeng12/alpha-research-inputs/blob/main/REVIEW.md)

[Data contract](https://github.com/mengmeng12/alpha-research-inputs/blob/main/CONTRACT.md) · [Study protocol](https://github.com/mengmeng12/alpha-research-inputs/blob/main/PROTOCOL.md) · [Research hub](https://github.com/mengmeng12/alpha-research-inputs)

## Run the tests

We used Python 3.13.5 with the versions in [requirements.txt](requirements.txt). Clone [P5](https://github.com/mengmeng12/alpha-decay-modeling) into a sibling directory named `alpha-decay-modeling` before running the tests or experiment.

```sh
python -B -m unittest discover -v
```
