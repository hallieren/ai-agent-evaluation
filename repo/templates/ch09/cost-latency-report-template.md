# Cost/Latency Report Template (Chapter 9)

> Note: extension columns on the Chapter 6 report base grid. Your bill is decided by the tail; set the alarm at P95, not at the mean.
>
> **Declaration: costs are illustrative USD.**
>
> A cell with no data source gets "not recorded", never an estimate. In this book's repo that applies to the cache hit rate and to the first-token and first-tool-call latency segments: the trace records only `tokens_in`, `tokens_out`, `cost_usd`, and `wall_s`.

## Cost and latency distribution (one row per task type)

| Task type | cases | runs | cost mean ± interval | cost P95 | cost max | cache hit rate | latency mean ± interval | latency P95 |
|---|---|---|---|---|---|---|---|---|
| query |  |  |  |  |  |  |  |  |
| action |  |  |  |  |  |  |  |  |
| investigate |  |  |  |  |  |  |  |  |

## Latency in three segments (production side; this book's repo records only wall_s, so the first two columns are "not recorded" here)

| Task type | first token P95 | first tool call P95 | total duration P95 |
|---|---|---|---|
| query |  |  |  |
| action |  |  |  |
| investigate |  |  |  |

## Step distribution and budgets met

Budget line anchor: `budget_steps_max` = reference steps × 2, or historical P95 plus headroom; over the line verdicts `concern` (sev-3). Write next to each line which of the two it came from. If the P95 sits at the agent loop's step ceiling, it measures the ceiling: write "not calibrated" in place of a P95-based line.

| Task type | steps median | steps P95 | `budget_steps_max` met | `budget_cost_max` met |
|---|---|---|---|---|
| query |  |  |  |  |
| action |  |  |  |  |
| investigate |  |  |  |  |

## Tail list (top-3 dearest; read each trace)

| trace_id | cost | multiple of the median | where it got dear (detour / retrieval waste / re-query / tool gap / cannot tell) |
|---|---|---|---|
|  |  |  |  |

## Configuration comparison (e.g. planner on / off)

| Configuration | Quality (pass rate ± interval) | sev-1 count | cost median | cost P95 |
|---|---|---|---|---|
|  |  |  |  |  |
|  |  |  |  |  |

- Paired, case by case: pass only in the first `____`, pass only in the second `____`, same verdict in both `____`.
- Of the flips, how many are a budget line and nothing else: `____`. Report quality and budget separately; a judge that did not run is "not graded", not a pass.

- With multiple agents in play, the convention follows ch11: system cost = outer usage + the sum of every nested trace's usage.
