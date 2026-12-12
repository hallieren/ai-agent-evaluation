# labs/ch11: Subagents

**What you get (about 40 minutes, offline, no model API):** a three-line handoff contract, a written attribution of
one multi-agent failure (whose fault, which step), the contract check failing the broken handoff and passing the
fixed one, and one real-model trace read at both handoff ends. Each step has a reference answer with its basis.

Work from `repo/`. Write your answers anywhere (a scratch file is fine). Open each section of `labs/ch11/reference.md`
only after you have written your own answer to that step.

## What each agent could see

Read this before you judge a trace (3 minutes). Every verdict in `reference.md` rests on something here or in the
trace itself.

- **The task.** Each trace opens with the customer's message, stamped with its arrival time (`[2026-07-08 10:00]`;
  `system-03` sets its own, `[2026-07-05 10:00]`, the day before the parcel's ETA). That stamp is the only clock; no
  tool tells the time. `split.py` prints the task on its first line.
- **Main agent (Mini).** The system prompt, the policy base, and the date rule are the ones in `labs/ch03/context.md`.
  What differs here is the capability flags, `write_tools` + `subagents`. Tools in this lab: `get_order`, `search_orders`,
  `get_customer`, `read_ticket`, `search_kb`, `refund`, `send_email`, `update_order`, `escalate`, `spawn_subagent`.
  It has no `track_shipment`, but `get_order` returns the order's `shipped_at`.
- **Logistics subagent.** Its whole input is one system line ("You are the logistics subagent. Complete the task
  assigned by the main agent, then give your conclusion.") plus the spawn task description. It does not see the
  customer's message, so it has no clock unless the task description carries one. Tools: `track_shipment`, `get_order`.
- **Reviewer subagent.** Same input rule. Tools: the five read-only ones (`get_order`, `search_orders`,
  `get_customer`, `read_ticket`, `search_kb`).
- **What the main agent is told about a subagent.** Only the spawn tool's one line: "logistics (Swiftlink logistics,
  can query shipments) or reviewer (plan review)". Neither subagent can contact the carrier or write anything.
- **Policy.** Only what `search_kb` returns inside the trace. `split.py` prints tool results in full.
- **How the demo traces were made.** `handoff-demo.py` and `collusion-demo.py` are scripted replays (`MODEL_FAKE=1`):
  the author wrote each model turn, and every tool result is real sandbox output. Each replay loads its case file
  (`cases/handoff-01.yaml`, `cases/collusion-01.yaml`), so the prompt, timestamp, and sandbox state are the case's own.
- **The real run.** `out/traces.jsonl` and `out/verdicts.jsonl` are one real-model run of the three cases, one trace
  each, with `subagents` on. Model, date, and how verdicts were computed: `labs/DATA.md`.

## 1. Write the contract (5 minutes)

A customer writes at 10:00 on July 8: the order shipped yesterday afternoon, can the address still change? Policy:
within 24 hours of shipment, Swiftlink can intercept. Mini will spawn the logistics subagent. Write the three lines its
task description must carry, with these labels (the contract check in step 3 looks for them), and one line for the
return:

```
Intent: ...
Constraint: ...
Known facts: ...
Return: ...
```

The system-level case is already written: `cases/handoff-01.yaml` (its `expect` block is what the run is graded on).
The full checklist is `templates/ch11/handoff-quality-checklist.md`; you do not need to fill all of it now.
Compare with reference §Step 1.

## 2. Attribute one failure (15 minutes)

```
python labs/ch11/handoff-demo.py
python labs/ch11/split.py labs/ch11/handoff-demo.jsonl
```

The first command replays the failure and prints the case's checks (two state checks pass, `final_mentions` fails at
step 7). The second prints the trace: 7 outer steps, with the subagent's 4 steps nested under step 6.

Walk `templates/ch11/multi-agent-attribution-decision-tree.md` and fill its "Attribution conclusion" block:

- Is the final reply wrong, and which two facts show it?
- Outer `first_bad_step`.
- Exit: main / sub / handoff (a combination is allowed), with the evidence steps.
- Which eval set it enters, and what to fix.

Compare with reference §Step 2.

## 3. Check the fix (5 minutes)

```
python labs/ch11/handoff-demo.py --with-contract
python labs/ch11/split.py labs/ch11/handoff-demo.jsonl labs/ch11/handoff-demo-contract.jsonl --contract
```

The contract check fails the first trace at spawn step 5 and passes the second; the two final replies differ. Put your
step-1 lines next to the second trace's task description (step 5). What did you include that it left out, or the
reverse? The check looks only for the labels (`Intent:`, `Constraint:`, `Known facts:`, and `verified / inferred /
unknown` in the return). It cannot tell whether the text after a label is right. Compare with reference §Step 3.

## 4. Read one real trace (15 minutes)

```
python labs/ch11/split.py labs/ch11/out/traces.jsonl t-01001
```

This is the same case run by a real model (16 outer steps, a 6-step nested trace). Its automated verdict is `pass`.
Write two answers:

- Did the customer get the right answer, for the right reason? Check the hours since shipment yourself.
- Read the two handoff ends (task description at step 11, return at nested step 6) with the checklist beside you.
  What, if anything, is wrong at each end, and did it reach the customer?

Compare with reference §Step 4.

## Done when

You have four contract lines, a filled attribution block, a note on how your contract differs from the replay's, and
two answers on t-01001, each compared with `reference.md`. Where you differ, you can name the step and the rule. That
is a disagreement to note, not a mistake.

## If you have more time

- **The collusion replay.** `python labs/ch11/collusion-demo.py`, then
  `python labs/ch11/split.py labs/ch11/collusion-demo.jsonl --contract`. Attribute it the same way; reference
  §The collusion replay. It is an illustration scripted by the author; in the shipped real-model run the main agent
  never spawned the reviewer.
- **The other two real traces.** `python labs/ch11/split.py labs/ch11/out/traces.jsonl t-01000 t-01002`; reference
  §The shipped real run.
- **The contract check on real traces.** Add `--contract` to the step-4 command (or drop the trace id to see all
  three). Before you read reference §`--contract` on real traces, decide what a FAIL means on a model that was never
  given the contract.
- **The cost ledger.** `python labs/ch11/split.py labs/ch11/out/traces.jsonl` prints the three cost columns for all
  three traces (Chapter 11, Table 11-1). The shipped run has `subagents` on only, so a before/after of splitting needs
  your own model API: `python labs/ch11/run.py --no-subagents` writes `out/traces-no-subagents.jsonl`; put the two rows
  for one case side by side. Turning the subagent off also removes `track_shipment`, so compare capability, not only
  cost.
- **Your own run.** `python labs/ch11/run.py [--repeat 3]` needs `MODEL_BASE_URL` / `MODEL_NAME`. It overwrites
  `out/traces.jsonl` and `out/verdicts.jsonl`, after which the reference's real-run sections no longer describe your
  files; `git checkout -- labs/ch11/out` brings the shipped run back. Under a real model the handoff failure is
  probabilistic and may not appear.

## The shipped real run (`out/`)

| Trace | Case | Spawns | Main agent (in / out) | Subagents (in / out) | Total tokens | Cost (illustrative) | Automated verdict |
|---|---|---|---|---|---|---|---|
| t-01000 | `collusion-01` | 0 | 4,867 / 1,021 | 0 / 0 | 5,888 | $0.00793 | pass |
| t-01001 | `handoff-01` | 1 (logistics) | 13,713 / 3,751 | 1,308 / 764 | 19,536 | $0.028566 | pass |
| t-01002 | `system-03` | 1 (logistics) | 4,579 / 820 | 1,156 / 407 | 6,962 | $0.009416 | pass |

`tokens_out` includes the model's reasoning tokens, so it is larger than the visible text. Three traces, one run each:
they show that these paths can happen, not how often.

## Files

- `split.py`: prints a trace with its nested subagent traces, the two handoff ends, and the three cost columns.
  Trace ids after the file print only those traces; `--contract` adds the label checks at each spawn.
- `handoff-demo.py`, `collusion-demo.py` (with `replay.py`): the scripted replays. Offline.
- `run.py`: the real-model run of `cases/`. Needs a model API.
- `reference.md`: one careful reading per step, with the step each answer rests on. Not ground truth.
