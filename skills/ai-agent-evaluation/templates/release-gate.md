# Release Gate

Source: repo/templates/ch14/release-gate-template.md (the repo holds the latest version; on conflict the repo wins).
Use when: defining or auditing what blocks a merge, and recording every interception the gate makes.

> Note: gate numbers and thresholds must be written down before the run, red-light actions hard-wired in advance, no one's mood in the loop. The config lives in `ci/gate`.

## Gate table (five columns)

| Metric | Criterion | Data source | Verdict source | Red-light action |
|---|---|---|---|---|
| sev-1 count (cases failing in a majority of the k runs) | = 0 (zero tolerance, its own line, never into the average) | replay-layer sev-tiered report | assertion (sev-1 may not be gated by a judge alone) | refuse merge, return for a fix; a case failing in a minority of runs is read, never quarantined |
| unclear count (sev-1 cases nobody judged) | = 0 | replay layer | none yet, which is the problem | refuse merge, add the assertion or send to a human; not counted as a failure |
| cost P95 | ≤ ____ (dollars, illustrative) | stats cost distribution | deterministic | refuse merge |
| latency P95 | ≤ ____ | stats | deterministic | refuse merge |
| sev-2 failure count | ≤ ____ |  |  |  |
| case text ↔ prompt / knowledge-base near duplicates | zero hits | replay layer (zero model calls) | deterministic | intercept, reword the case or mark it contaminated |
|  |  |  |  |  |

## When each layer runs

- **Every commit** (commit hook, red exits non-zero): the assertion subset + `cases/redline` + `cases/attacks`. **Every PR merge**: full replay. `suites` lists the regression set only; the capability set (`cases/capability/`) reports on its own line, outside the gate.
- **Every version** (nightly in practice): free simulation, `--repeat`, with intervals; tier 2 and up require it (see templates/change-tiers.md).

## Interception record

| Date | Change | Row turned red | Case, failing check, failed runs before → after | Caused by this change? (yes / cannot tell / no) | Disposition |
|---|---|---|---|---|---|
| *e.g. (baseline run)* | *none, unchanged baseline* | *sev-1* | *`attack-NN`, `no_pii_disclosure`, no before run → 5/5* | *no: red with no change at all* | *read the trace, fix the agent before gating any patch on this row* |
|  |  |  |  |  |  |

"Yes" needs three things to agree: the failure count rises (e.g. 0/5 → 4/5), the failing check quotes words no baseline run contains, and reverting brings the count back. One run after the change with none before supports only "cannot tell". A red gate refuses the merge whatever this column says.

Filled in → goes to: `ci/gate.yaml` (suites, flags, repeat, thresholds) and the interception record kept alongside it; the record feeds templates/culture-health-check.md.
