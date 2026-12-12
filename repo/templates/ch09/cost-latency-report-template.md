# Cost/Latency Report Template (Chapter 9)

> Extension columns on the Chapter 6 report grid. Fill the table from `python labs/ch09/run.py --report` or your own logs.
> A cell with no data source gets "not recorded", never an estimate. Alarm at P95, not at the mean.

## Accounting basis (answer before the numbers)

| Question | Answer (this book's repo) | Answer (your system) |
|---|---|---|
| Unit prices | $0.001 input / $0.003 output per 1K tokens; **costs are illustrative USD** |  |
| Cache discount included? | no cache distinction |  |
| Input and output priced separately? | yes |  |
| Cache hit rate | not recorded |  |
| Thinking tokens counted? | yes, inside `tokens_out` |  |

## By task type (one table per configuration)

| Task type | n | cost median | cost P95 | cost max | latency P95 (s) | steps median | steps P95 | step budget met | cost budget met |
|---|---|---|---|---|---|---|---|---|---|
| *example: query, shipped planner-on run* | *20* | *0.014* | *0.041* | *0.043* | *28.6* | *17* | *31* | *8/20* | *20/20* |
| query |  |  |  |  |  |  |  |  |  |
| action |  |  |  |  |  |  |  |  |  |
| investigate |  |  |  |  |  |  |  |  |  |

- With repeated runs, add cost and latency mean ± interval (Chapter 6). In production, also report first-token and first-tool-call latency P95; this repo records only `wall_s`, so those are "not recorded".
- Budget lines used, and where each came from (reference × 2 / P95 + headroom / not calibrated, when the P95 sits at the loop's step ceiling): `____`

## Tail (top-3 dearest; read each trace)

| trace_id | cost | × median | where it got dear (detour / retrieval waste / re-query / tool gap / cannot tell) |
|---|---|---|---|
|  |  |  |  |

## Configuration comparison (e.g. planner on / off)

| Configuration | pass rate ± interval | sev-1 count | cost median | cost P95 |
|---|---|---|---|---|
|  |  |  |  |  |
|  |  |  |  |  |

- Paired, case by case: pass only in the first `____`, only in the second `____`, same verdict `____`.
- Flips caused by a budget line and nothing else: `____`. Report quality and budget separately; a judge that did not run is "not graded", not a pass.
- With multiple agents, follow ch11: system cost = outer usage + the sum of every nested trace's usage.
