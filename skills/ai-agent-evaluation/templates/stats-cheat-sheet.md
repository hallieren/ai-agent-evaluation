# Statistics Cheat Sheet

Source: repo/templates/ch06/stats-cheat-sheet-sample-size.md + repo/templates/ch06/stats-cheat-sheet-report-template.md (the repo holds the latest version; on conflict the repo wins).
Use when: sizing an eval set, writing a rejection rule before a comparison run, or landing any number in a report.

> Note: one sheet, two sides. Check side A before declaring any "improvement." Side B holds the pre-run register and the report; it is the base grid of every eval report from here on, six columns and not one may be dropped.

## Side A: Sample-size quick check (95% interval half-width, rough cut: ≈ 1/√n)

| Cases | Half-width of one pass rate | Gap between two versions you can distinguish, unpaired |
|---|---|---|
| ≈ 50 | ±14 percentage points | ≈ 20 points |
| ≈ 100 | ±10 percentage points | ≈ 14 points |
| ≈ 400 | ±5 percentage points | ≈ 7 points |
| ≈ 800 | ±3.5 percentage points | ≈ 5 points |

Derivation: one pass rate's half-width ≈ 1/√n. Two versions each carry an interval, so compared unpaired the difference has a half-width ≈ 1.4/√n. A paired comparison (McNemar) counts only the cases that flip, and distinguishes a smaller gap on the same case count. "How big an eval set is enough": half the answer is content, the coverage matrix (`templates/coverage-matrix.md`); half is size, here.
**n is the case count, not the verdict count**: merged multi-run clusters by case (each case first folds its k runs into one pass rate); repeated runs cannot press case-layer variance. 50 cases × 5 runs ≈ ±11, not 1/√250 ≈ ±6.

### Flip rate

- Algorithm: same case, same version, k runs (5 at least); the share of cases whose verdicts disagree.
- Reading: **high** → add runs, and book the flipping as a product defect (reproducibility is one of the six attributes); **low** → add cases. A case that fails every run is not a flip: check the task, then code it (`templates/failure-mode-atlas.md`).

### pass@k / pass^k chooser

| Scenario | Which one | Illustration |
|---|---|---|
| Human backstop (adopted after review) | pass@k (one success in k counts) | single-run 70%, pass@3 up to 1 − 0.3³ ≈ 97% if runs are independent |
| Customer-facing autonomous execution | pass^k (all k in a row succeed) | single-run 90%: pass^5 ≈ 59% if failures are coin-like, ≈ 90% if they sit on fixed hard cases; the flip rate tells which |

## Side B: The always-carry-an-interval report template

### 1. Before the run (fill in first, with the date)

- Primary metric (exactly one): `________` (usually the layered pass rate). Every other metric is exploratory.
- Rejection rule (what result counts as no improvement). Default: the paired test (McNemar) on the primary metric does not pass. Yours, if different: `________`
- Cases: `____`  Runs per version: `____` (at least 5)  Same environment for both: yes / no
- Single-run gap you saw before repeating (if any): `____` points

### 2. Report base grid (six columns)

| Metric | Mean | Interval | Cases | Runs | sev-layer counts |
|---|---|---|---|---|---|
| *Pass rate (example)* | *74%* | *±11 (clustered by case)* | *50* | *5* | *sev-1: 0 / sev-2: _ / sev-3: _* |
|  |  |  |  |  |  |

Interval: merged multi-run numbers cluster by case; the denominator is the case count, not the verdict count. sev-1 is counted in its own column, never averaged in, never tested.

### 3. Comparison report (two versions, same cases)

| Metric | Version A (mean ± interval) | Version B (mean ± interval) | Paired test (A only / B only, chi2) | Conclusion |
|---|---|---|---|---|
| *Primary, example: layered pass rate* | *72% ± 12* | *76% ± 11* | *3 / 5, chi2 = 0.125* | *cannot tell at n = 50; next move: more cases* |
| Primary: |  |  |  |  |
| Exploratory: |  |  |  | goes to reproduction, never a conclusion |

The example row is illustrative. McNemar counts only the cases that flip direction and passes when chi2 > 3.84.

Write one of three conclusions for the primary row:

- **Differ**: the paired test passes. Only this one is an improvement or a regression.
- **Cannot tell at this n**: the paired test does not pass. Write it in those words and name the next move (more cases). Not "no difference", not "the gap was noise". On a 50-case set it is the usual result for a gap of a few points.
- **Not tested**: no paired test was run. Separated intervals may stand in; overlapping intervals settle nothing.

sev-1, no test: version A count `____`, case ids `________`; version B count `____`, case ids `________`.

Filled in → goes to: side B section 1 into the run's pre-registration note, before the run; sections 2 and 3 into the eval report (the base grid of every report and of `templates/release-gate.md`).
