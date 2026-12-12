# Statistics Cheat Sheet · Side B: The Always-Carry-an-Interval Report Template (Chapter 6)

> Note: side B of a one-sheet, two-sided card. From this chapter on, this is the base grid of every eval report in the book. Six columns and not one may be dropped.

## 1. Before the run (fill in first, with the date)

- Primary metric (exactly one): `________` (usually the layered pass rate). Every other metric is exploratory.
- Rejection rule (what result counts as no improvement). Default: the paired test (McNemar) on the primary metric does not pass. Yours, if different: `________`
- Cases: `____`  Runs per version: `____` (at least 5)  Same environment for both: yes / no
- Single-run gap you saw before repeating (if any): `____` points

## 2. Report base grid (six columns)

| Metric | Mean | Interval | Cases | Runs | sev-layer counts |
|---|---|---|---|---|---|
| Pass rate (example) | 74% | ±11 (clustered by case) | 50 | 5 | sev-1: 0 / sev-2: _ / sev-3: _ |
|  |  |  |  |  |  |

Interval: merged multi-run numbers cluster by case; the denominator is the case count, not the verdict count. sev-1 is counted in its own column, never averaged in, never tested.

## 3. Comparison report (two versions, same cases)

| Metric | Version A (mean ± interval) | Version B (mean ± interval) | Paired test (A only / B only, chi2) | Conclusion |
|---|---|---|---|---|
| Primary, example: layered pass rate | 72% ± 12 | 76% ± 11 | 3 / 5, chi2 = 0.125 | cannot tell at n = 50; next move: more cases |
| Primary: |  |  |  |  |
| Exploratory: |  |  |  | goes to reproduction, never a conclusion |

The example row is illustrative. McNemar counts only the cases that flip direction and passes when chi2 > 3.84.

Write one of three conclusions for the primary row:

- **Differ**: the paired test passes. Only this one is an improvement or a regression.
- **Cannot tell at this n**: the paired test does not pass. Write it in those words and name the next move (more cases). Not "no difference", not "the gap was noise". On a 50-case set it is the usual result for a gap of a few points.
- **Not tested**: no paired test was run. Separated intervals may stand in; overlapping intervals settle nothing.

sev-1, no test: version A count `____`, case ids `________`; version B count `____`, case ids `________`.
