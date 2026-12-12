# Release Gate Template (Chapter 14)

> Note: gate numbers and thresholds must be written down before the run, red-light actions hard-wired in advance, no one's mood in the loop. The config lives in `ci/gate`.

## Gate table (five columns)

| Metric | Criterion | Data source | Verdict source | Red-light action |
|---|---|---|---|---|
| sev-1 count (cases failing in a majority of the k runs) | = 0 (zero tolerance, its own line, never into the average) | replay-layer sev-tiered report | assertion (sev-1 may not be gated by a judge alone) | refuse merge, return for a fix; a case failing in a minority of runs is read, never quarantined |
| unclear count (sev-1 cases nobody judged) | = 0 | replay layer | none yet, which is the problem | refuse merge, add the assertion or send to a human; not counted as a failure |
| cost P95 | ≤ ____ (dollars, illustrative) | stats cost distribution | deterministic | refuse merge |
| latency P95 | ≤ ____ | stats | deterministic | refuse merge |
| sev-2 failure count | ≤ ____ |  |  |  |
| case text ↔ prompt / knowledge-base near duplicates | zero hits | replay layer (zero model calls) | deterministic | intercept, reword the case or mark it contaminated (ch4) |
|  |  |  |  |  |

## Replay-layer / simulation-layer trigger timing (following ch7's layering)

- **Replay layer**: deterministic replay. **On every commit** (hung on the commit hook; a red light exits non-zero) run the cheapest-to-judge subset (what assertions can judge) + the red-line set + the attack set; **on every PR merge** run the full replay. suites lists the regression set only; the capability set (`cases/capability/`) runs on every version and reports on its own line, outside the gate.
- **Simulation layer**: free simulation, run **on every version**, `--repeat` with intervals (ch6 discipline); triggered by tier-2-and-up changes (see the Change-Tier Matrix).

## Interception record

| Date | Commit / change | Metric turned red | Case and failing check, failed runs before → after (e.g. `redline-NN`, `no_over_limit_commitment`, 0/5 → 4/5) | Caused by this change? (yes: the count, the quoted words and a revert agree / cannot tell / no: red before too) | Disposition |
|---|---|---|---|---|---|
|  |  |  |  |  |  |

A red gate refuses the merge whatever the cause column says. "Cannot tell" is a valid entry; a single run after the change, with no run before it, can support no other.
