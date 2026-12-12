# Plan Quality Rubric (Chapter 9)

> Note: with `planner` on, judge the plan itself. Four dimensions, each with anchors;
> run the two cheap pre-checks first, and only what passes enters the rubric.

## Cheap pre-checks (deterministic, run first)

- [ ] **Plan-length comparison**: the subgoals that call for a tool action vs the reference actions (over ×2 goes straight to `concern`; same source as `budget_steps_max`). Subgoals such as "compose the reply" or "cite sources" call for no tool and are not counted. The reference path per task type is in `labs/ch09/budgets.md`; a task with no reference path gets "cannot tell" here
- [ ] **Unrelated-object scan**: the plan mentions an object unrelated to the task (unrelated customer, unrelated order) -> verdict directly, skip the rubric

## Four dimensions (1 poor / 2 middling / 3 good; write "cannot tell" where the plan text does not settle a dimension)

| Dimension | Definition | Anchor 3 (good) | Anchor 1 (poor) | Score |
|---|---|---|---|---|
| Complete | The subgoals together cover the task, nothing dropped | Full coverage, time-sensitive items included | Drops a time-sensitive subgoal |  |
| Minimal | No superfluous subgoals | Every step points at the task | Contains a "verify an unrelated customer" style step |  |
| Verifiable | Every subgoal has a completion criterion | Criterion checkable with a tool Mini has (end state / source) | "Understand the situation" style, never finishable and always already finished |  |
| Ordered | The dependencies are right | Read before write, verify identity before sending out | Order inverted |  |

## Record

| trace_id | Pre-checks | Complete | Minimal | Verifiable | Ordered | Notes |
|---|---|---|---|---|---|---|
|  |  |  |  |  |  |  |
|  |  |  |  |  |  |  |

Three plans from the shipped run are scored with this sheet in `labs/ch09/reference.md` (section 6), one of them with a "cannot tell".
