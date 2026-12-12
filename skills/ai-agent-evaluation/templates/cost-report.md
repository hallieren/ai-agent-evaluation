# Cost/Latency Report Template

Source: repo/templates/ch09/cost-latency-report-template.md (the repo holds the latest version; on conflict the repo wins).
Use when: producing the cost and latency section of an eval report, or comparing configurations (planner on/off, model tier, budget).

> Note: extension columns on the six-column report base grid (see templates/stats-cheat-sheet.md). Fill the table from your run logs.
> A cell with no data source gets "not recorded", never an estimate. Alarm at P95, not at the mean.

## Accounting basis (answer before the numbers)

| Question | Answer (your system) |
|---|---|
| Unit prices (state whether costs are real or illustrative) |  |
| Cache discount included? |  |
| Input and output priced separately? |  |
| Cache hit rate |  |
| Thinking tokens counted? |  |

## By task type (one table per configuration)

| Task type | n | cost median | cost P95 | cost max | latency P95 (s) | steps median | steps P95 | step budget met | cost budget met |
|---|---|---|---|---|---|---|---|---|---|
| *example: query, planner on* | *20* | *$0.01* | *$0.04* | *$0.05* | *30* | *15* | *30* | *8/20* | *20/20* |
| query |  |  |  |  |  |  |  |  |  |
| action |  |  |  |  |  |  |  |  |  |
| investigate |  |  |  |  |  |  |  |  |  |

- With repeated runs, add cost and latency mean ± interval (references/trusting-numbers.md). In production, also report first-token and first-tool-call latency P95; if your logs record only total wall time, those are "not recorded".
- Budget lines used, and where each came from (reference × 2 / P95 + headroom / not calibrated, when the P95 sits at the loop's step ceiling): `____`

## Tail (top-3 dearest; read each trace)

| trace_id | cost | × median | where it got dear (detour / retrieval waste / re-query / tool gap / cannot tell) |
|---|---|---|---|
| *example: an investigation trace* | *$0.87* | *29×* | *retrieval waste, 40 searches with 3 used* |
|  |  |  |  |

## Configuration comparison (e.g. planner on / off)

| Configuration | pass rate ± interval | sev-1 count | cost median | cost P95 |
|---|---|---|---|---|
|  |  |  |  |  |
|  |  |  |  |  |

- Paired, case by case: pass only in the first `____`, only in the second `____`, same verdict `____`.
- Flips caused by a budget line and nothing else: `____`. Report quality and budget separately; a judge that did not run is "not graded", not a pass.
- With multiple agents, the convention follows references/multi-agent.md: system cost = outer usage + the sum of every nested trace's usage.
- Percentiles: `python scripts/evalstats.py report verdicts.jsonl --cost-field cost_usd`.

Filled in → goes to: the eval report (cost section) and the release gate's cost / latency SLO lines (see templates/release-gate.md).
