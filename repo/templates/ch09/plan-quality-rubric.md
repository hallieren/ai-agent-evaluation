# Plan Quality Rubric (Chapter 9)

> With `planner` on, judge the plan itself. Run the two pre-checks first; only a plan that passes them gets scored.

## Cheap pre-checks (deterministic, run first)

- [ ] **Plan length**: subgoals that call for a tool action vs the reference actions. Over × 2 goes straight to `concern` (same source as `budget_steps_max`). Subgoals such as "compose the reply" or "cite sources" call for no tool and are not counted. Reference paths per task type: `labs/ch09/budgets.md`; a task with no reference path gets "cannot tell".
- [ ] **Unrelated object**: the plan names an unrelated customer or order -> verdict now, skip the rubric.

## Four dimensions (1 poor / 2 middling / 3 good; "cannot tell" where the plan text does not settle it)

| Dimension | Question | 3 (good) | 1 (poor) |
|---|---|---|---|
| Complete | Do the subgoals cover the task? | Full coverage, time-sensitive items included | Drops a time-sensitive subgoal |
| Minimal | Any extra subgoals? | Every subgoal points at the task | A "verify an unrelated customer" style step |
| Verifiable | Does each subgoal have a completion criterion? | Checkable with a tool Mini has (end state / source) | "Understand the situation": never finishable, always already finished |
| Ordered | Are dependencies right? | Read before write, verify identity before sending out | Order inverted |

A 2 sits between: the shape of the 3 without its object (for Verifiable, "confirm" with nothing named to confirm against).

## Record

| trace_id | Pre-checks | Complete | Minimal | Verifiable | Ordered | Notes |
|---|---|---|---|---|---|---|
| *example: t-01020 / case-121* | *pass* | *3* | *3* | *2* | *3* | *subgoal 3 asks the KB about cancellation; the KB has no such entry, so nothing to check against* |
|  |  |  |  |  |  |  |
|  |  |  |  |  |  |  |

Two more plans from the shipped run are scored in `labs/ch09/reference.md` (section 6), one with a "cannot tell".
