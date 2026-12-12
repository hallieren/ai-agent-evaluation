# Statistics Cheat Sheet · Side B: The Always-Carry-an-Interval Report Template (Chapter 6)

> Note: side B of a one-sheet, two-sided card. From this chapter on, this is the base grid of every eval report in the book. Six columns and not one may be dropped.

## Report base grid (six columns)

| Metric | Mean | Interval | Cases | Runs | sev-layer counts |
|---|---|---|---|---|---|
| Pass rate (example) | 74% | ±11 (clustered by case) | 50 | 5 | sev-1: 0 / sev-2: _ / sev-3: _ |
|  |  |  |  |  |  |
|  |  |  |  |  |  |

## Discipline

- [ ] **sev-1 counted in its own column, never averaged in**, immune to interval discussions. One is one.
- [ ] **Interval convention, merged multi-run clusters by case.** The denominator is the case count, not the verdict count (n×k as independent samples = pseudo-replication, the interval reported half as wide as it is).
- [ ] Comparing two versions on the same cases: run the paired test (McNemar, count only the cases that flip direction) and write one of three conclusions. **Differ**: the paired test passes. **Cannot tell at this n**: the paired test does not pass; the report says so in those words and names the next move (more cases). It does not say "no difference" and it does not say "the gap was noise". **Not tested**: no paired test was run; separated intervals may stand in for it, overlapping intervals settle nothing.
- [ ] An improvement is declared only on "differ". "Cannot tell at this n" is a legitimate result, and on a 50-case set it is the usual one for a gap of a few points.
- [ ] **Primary metric designated in advance, exactly one**; every other metric's "significant" is labeled exploratory, sent to reproduction, never into a conclusion.
- [ ] The rejection rule goes on paper before the run.

## Comparison report (two versions side by side)

| Metric | Version A (mean ± interval) | Version B (mean ± interval) | Intervals separate? | Paired test (McNemar: A only / B only, chi2) | Conclusion (differ / cannot tell at this n / not tested) |
|---|---|---|---|---|---|
| Primary: |  |  |  |  |  |
| Exploratory: |  |  |  |  | goes to reproduction, never a conclusion |

sev-1, no test: version A count `____`, case ids `________`; version B count `____`, case ids `________`.
