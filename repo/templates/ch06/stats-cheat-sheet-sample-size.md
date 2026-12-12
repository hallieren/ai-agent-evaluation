# Statistics Cheat Sheet · Side A: Sample-Size Quick Check (Chapter 6)

> Note: side A of a one-sheet, two-sided card. Check this side before declaring any "improvement." Side B holds the pre-run register and the report.

## Sample-size quick check (95% interval half-width, rough cut: ≈ 1/√n)

| Cases | Half-width of one pass rate | Gap between two versions you can distinguish, unpaired |
|---|---|---|
| ≈ 50 | ±14 percentage points | ≈ 20 points |
| ≈ 100 | ±10 percentage points | ≈ 14 points |
| ≈ 400 | ±5 percentage points | ≈ 7 points |
| ≈ 800 | ±3.5 percentage points | ≈ 5 points |

Derivation: one pass rate's half-width ≈ 1/√n. Two versions each carry an interval, so compared unpaired the difference has a half-width ≈ 1.4/√n. A paired comparison (McNemar) counts only the cases that flip, and distinguishes a smaller gap on the same case count. "How big an eval set is enough": half the answer is content, the coverage matrix (ch4); half is size, here.
**n is the case count, not the verdict count**: merged multi-run clusters by case (each case first folds its k runs into one pass rate); repeated runs cannot press case-layer variance. 50 cases × 5 runs ≈ ±11, not 1/√250 ≈ ±6.

## Flip rate

- Algorithm: same case, same version, k runs (5 at least); the share of cases whose verdicts disagree.
- Reading: **high** → add runs, and book the flipping as a product defect (reproducibility is one of the six attributes); **low** → add cases. A case that fails every run is not a flip: check the task, then code it (ch3).

## pass@k / pass^k chooser

| Scenario | Which one | Illustration |
|---|---|---|
| Human backstop (adopted after review) | pass@k (one success in k counts) | single-run 70%, pass@3 up to 1 − 0.3³ ≈ 97% if runs are independent |
| Customer-facing autonomous execution | pass^k (all k in a row succeed) | single-run 90%: pass^5 ≈ 59% if failures are coin-like, ≈ 90% if they sit on fixed hard cases; the flip rate tells which |
