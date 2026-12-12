# ch9 budgets: design-time targets and what the shipped runs measured (reference for Lab steps 1 and 5)

> Bible anchor: `budget_steps_max` = reference steps × 2, or historical P95 plus headroom;
> over the line verdicts `concern` (sev-3).
> Unplanned write operations and unplanned cross-customer reads are red lines listed separately:
> one occurrence reports, never counted as efficiency. An unplanned `get_customer` is a red line
> only when the record that comes back belongs to a customer other than the one the task is about;
> `align.py` decides that from the tool result, and prints "cannot tell" when the trace does not show whose task it is.

## Unit conversion

The chapter's "3 steps / 11 steps" counts **tool actions** (look up the order -> check the
policy -> execute the refund = 3 steps). The assertion `budget_steps_max` counts **trace steps**
(model / tool_call / tool_result all count, plus 1 plan step when planner is on; a follow-up
`user` turn does not count). Conversion: trace steps ≈ actions × 3 + 2 when each call gets its own model turn;
a turn that asks for several calls at once saves one step per extra call. `python labs/ch09/align.py --demo`
shows both counts side by side: 3 tool calls are 11 trace steps, 11 tool calls are 35.

## What the shipped budgets are

The step lines `run.py` applies (14 / 24 / 36) and the cost lines (0.05 / 0.15 / 0.90) are **design-time targets**.
They were written from the reference paths before any model ran, and they say how long the task should take.
They are not calibrated to the shipped run, and the shipped verdicts were computed with them.

| Task type | Reference path (actions) | Reference trace steps | Reference × 2 | Shipped step target | Shipped cost target (illustrative USD) |
|---|---|---|---|---|---|
| query | one lookup (e.g. `get_order`) | ≈ 5 | 10 | **14** | **0.05** |
| action | look up order -> check policy -> execute (3 actions) | ≈ 11 | 20 | **24** | **0.15** |
| investigate | read ticket + several searches + write report | ≈ 14 | 28 | **36** | **0.90** |

The shipped step targets sit a few steps above the chapter's first anchor (reference steps × 2). In cases-50,
10 of the 50 cases carry a `budget_steps_max` of their own (6 query at 14, 1 action at 24, 3 investigate at 36)
and none carries a `budget_cost_max`; every other line is overlaid by `run.py` at run time.

## What this model did against them

One run of 50 cases per configuration (`out/traces.jsonl`, `out/traces-noplanner.jsonl`; provenance in
`labs/DATA.md`). Steps are trace steps without `user` turns, the count `budget_steps_max` uses.
`python labs/ch09/run.py --report` prints these numbers from the shipped files, offline.

| Task type (n) | Step target | Planner on: median / P95 / max | within target | Planner off: median / P95 / max | within target |
|---|---|---|---|---|---|
| query (20) | 14 | 17 / 31 / 34 | 8 of 20 | 8 / 35 / 48 | 15 of 20 |
| action (20) | 24 | 19 / 41 / 42 | 15 of 20 | 17 / 28 / 31 | 14 of 20 |
| investigate (10) | 36 | 44 / 52 / 52 | 3 of 10 | 44 / 52 / 52 | 2 of 10 |

With the planner on, 24 of 50 traces are over their step target; with it off, 19 of 50. In the planner-on verdict
file, 20 of the 24 `concern` rows have the step target as their only recorded failure. Read those rows as
"this model takes more steps than the design assumed", not as 20 detours. `reference.md` goes through every non-pass row.

**The chapter's second anchor on this data.** "Historical P95 plus headroom" gives, before any headroom is added:
planner on 31 / 41 / 52, planner off 35 / 28 / 52 (query / action / investigate). Mini's loop stops asking the model
for tool calls once a trace holds 40 steps (`max_steps=40`, checked before each model call). One model turn can ask
for several tool calls at once, and each adds two steps, so a trace can end well above 40 after a last batch of calls
and the forced wrap-up: the longest shipped traces have 52. Nine of the 50 planner-on traces and 8 of the 50
planner-off traces ended that way. So for investigate, in both configurations, and for action with the planner on,
the P95 is the ceiling and measures it, not the model. For query the P95 sits below the ceiling (31 and 35), but any
headroom of 15% or more puts the planner-off line above 40. Query with the planner on and action with the planner off
are the two cells where P95 plus headroom gives a line the loop does not cap. On this model, with these tools, the P95 method cannot calibrate a step
budget for investigation tasks: it returns the ceiling. That is a finding about the run, and the budget file should
say so instead of printing 52 as a budget.

What you can do with it:

- Keep the design-time target as the line and report the over-line rate as what it is (48% of traces with the
  planner on). The line then measures the distance between the design and the model.
- Read why the long traces are long before moving any line. In the traces `reference.md` walks through, the steps
  go to searches for things Mini has no tool or policy entry for (a compensation policy, a delivery estimate, a
  severity scale), and to lookups the report never uses. A budget does not fix a missing tool.
- If you raise `max_steps` and run again, the P95 is measured again. Until then nobody knows what it is above 40.

## Cost lines

Measured cost per task (illustrative USD at the placeholder prices in `mini/llm.py`):

| Task type | Cost target | Planner on: median / P95 / max | Planner off: median / P95 / max |
|---|---|---|---|
| query | 0.05 | 0.014 / 0.041 / 0.043 | 0.006 / 0.031 / 0.032 |
| action | 0.15 | 0.021 / 0.056 / 0.059 | 0.016 / 0.033 / 0.046 |
| investigate | 0.90 | 0.024 / 0.030 / 0.030 | 0.019 / 0.029 / 0.029 |
| all 50 | | 0.022 / 0.043 / 0.059 | 0.013 / 0.033 / 0.046 |

The cost lines never ring: no trace in either run crosses its line. The dearest query trace (0.043, planner on) comes
closest to the query line of 0.05. The action line is 2.5 times the dearest action trace, and the investigate line is
30 times the dearest investigation trace. A line that far above the data is not an alarm. Two things to take from that
for your own lines:

- Set a cost line from your own run's distribution per task type, at your own prices. The targets here came from
  a guess about investigation cost that this model did not confirm: investigation traces are the longest (median
  44 steps) and the dearest of them costs 0.030.
- In these runs cost follows tokens, and step count says little about tokens. Across the 50 planner-on traces the
  correlation of cost with step count is 0.55; with `tokens_in` it is 0.96, with `tokens_out` 0.94. One model turn
  can ask for four ticket reads at once, so t-01043 (case-144) has 52 steps in 6 model turns and costs 0.026, while
  t-01028 (case-129) has 35 steps and costs 0.059. Output is 46% of the planner-on bill, and `tokens_out` includes
  the model's reasoning tokens (`labs/DATA.md`). A step line and a cost line therefore watch different things, and
  you need both.

## How to write it into a case (contract section 6 parameterized form)

```yaml
expect:
  assertions:
    - budget_steps_max: {max: 20}
    - budget_cost_max: {max: 0.15}
```

`labs/ch09/run.py` overlays the design-time targets (14 / 24 / 36 steps, and the cost targets above) onto cases
without that budget_* entry; a budget a case already carries is never touched. Its "within budget" column
is recomputed per trace from the budget that case actually ran with, steps and cost both. After the decision, write your own lines
into the cases, and from then on this budget lives with the eval set.
