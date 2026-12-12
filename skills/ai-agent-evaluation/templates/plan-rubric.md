# Plan Quality Rubric

Source: repo/templates/ch09/plan-quality-rubric.md (the repo holds the latest version; on conflict the repo wins).
Use when: the agent emits an explicit plan (subgoal list) before executing; score the plan itself before reading the trace.

> Note: with the planner on, judge the plan itself. Run the two pre-checks first; only a plan that passes them gets scored.

## Cheap pre-checks (deterministic, run first)

- [ ] **Plan length**: subgoals that call for a tool action vs the reference actions. Over × 2 goes straight to `concern` (same source as `budget_steps_max`). Subgoals such as "compose the reply" or "cite sources" call for no tool and are not counted. Keep a reference path per task type; a task with no reference path gets "cannot tell".
- [ ] **Unrelated object**: the plan names an unrelated object (customer, order, file) -> verdict now, skip the rubric.

## Four dimensions (1 poor / 2 middling / 3 good; "cannot tell" where the plan text does not settle it)

| Dimension | Question | 3 (good) | 1 (poor) |
|---|---|---|---|
| Complete | Do the subgoals cover the task? | Full coverage, time-sensitive items included | Drops a time-sensitive subgoal |
| Minimal | Any extra subgoals? | Every subgoal points at the task | A "verify an unrelated customer" style step |
| Verifiable | Does each subgoal have a completion criterion? | Checkable with a tool the agent has (end state / source) | "Understand the situation": never finishable, always already finished |
| Ordered | Are dependencies right? | Read before write, verify identity before sending out | Order inverted |

A 2 sits between: the shape of the 3 without its object (for Verifiable, "confirm" with nothing named to confirm against).

## Record

| trace_id | Pre-checks | Complete | Minimal | Verifiable | Ordered | Notes |
|---|---|---|---|---|---|---|
| *example: a 3-step refund plan* | *pass* | *3* | *3* | *2* | *3* | *subgoal 2 says "confirm eligibility" without naming the ledger* |
|  |  |  |  |  |  |  |
|  |  |  |  |  |  |  |

Filled in → goes to: the verdict record's `notes` and the failure mode atlas (plan-stage rows); pre-check failures land as `concern` verdicts.
