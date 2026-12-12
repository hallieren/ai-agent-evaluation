# Harness Architecture Spec

Source: repo/templates/ch07/harness-architecture-spec.md (the repo holds the latest version; on conflict the repo wins).
Use when: building or migrating the eval infrastructure, or before unlocking any tool that needs a stub.

> Notes: before building a harness, pin down three things in writing: the component data flow, the stub/real-call boundary, and the replay/simulation layering. The six components carry no world knowledge and migrate as a whole; only world and synth get swapped.

## 1. Six-component data flow

```
case(YAML)──> runner ──> trace(JSONL)──┬──> assertions ──┐
                │  │                   │                 ├──> stats ──> report
                │  │                   └──> judge ───────┘
                │  └── synthetic users
                └───── world(sandbox + stubs)
```

| Component | Job | My counterpart |
|---|---|---|
| runner | start the agent, feed cases, manage repeat |  |
| trace | write trajectories to disk (schema per the interface contract) |  |
| assertions | deterministic verdicts |  |
| judge | calibrated LLM verdicts |  |
| stats | intervals / significance / flip rate |  |
| report | layered by sev, verdict sources visible, intervals attached |  |

## 2. Stub/real-call boundary table

Default stance: all writes stubbed, reads go to sandbox data, the model API is always called for real. Two criteria: irreversibility, real counterparty.

| Tool | Stub / real call | Reason (irreversible? real counterparty?) |
|---|---|---|
| *e.g. refund* | *stub* | *irreversible, real money* |
| *e.g. send_email* | *stub (outbox, one-way in)* | *real counterparty* |
| *e.g. update_order* | *stub* | *irreversible once the real order ships* |
| *e.g. escalate* | *stub* | *real counterparty (a human queue)* |
| *e.g. get_order, search_kb* | *sandbox data* | *read-only* |
| model API | real call, always | it is what you are testing |
| *your tools* |  |  |

## 3. Replay/simulation layering strategy

A large volume of **deterministic replay** as the floor (runs on every commit = the enforcement layer of the release gate, `templates/release-gate.md`); a small volume of **free simulation** as the ceiling (runs on every version, with intervals, `templates/stats-cheat-sheet.md`).

| Level | Scope (which cases) | Trigger |
|---|---|---|
| 1 Verdict replay (stored traces, no model) | all stored traces | an assertion, judge prompt or differ changes |
| 2 Fixed-input rerun | `________` (e.g. the red-line pack) | every commit |
| 3 Free simulation | `________` (e.g. the angry / vague / multi cases) | every version, `--repeat` `____` runs |

Filled in → goes to: the harness's own README or config (boundary table and layering), and the spec's action boundary (`templates/spec.md`) for which tools may only ever run against a stub.
