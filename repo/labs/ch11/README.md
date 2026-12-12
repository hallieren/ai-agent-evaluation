# labs/ch11: Subagents

## What each agent could see

Read this before you judge a trace. Every verdict in `reference.md` rests on something here or in the trace itself.

- **The task.** Each trace opens with the customer's message, stamped with its arrival time (`[2026-07-08 10:00]`;
  `system-03` sets its own, `[2026-07-05 10:00]`, the day before the parcel's ETA). That stamp is the only clock; no tool tells the time. `split.py` prints the task on its first line.
- **Main agent (Mini).** The system prompt, the policy base, and the date rule are the ones in `labs/ch03/context.md`.
  What differs here is the capability flags, `write_tools` + `subagents`. Tools in this lab: `get_order`, `search_orders`,
  `get_customer`, `read_ticket`, `search_kb`, `refund`, `send_email`, `update_order`, `escalate`, `spawn_subagent`.
  It has no `track_shipment`, but `get_order` returns the order's `shipped_at`.
- **Logistics subagent.** Its whole input is one system line ("You are the logistics subagent. Complete the task
  assigned by the main agent, then give your conclusion.") plus the spawn task description. It does not see the
  customer's message, so it has no clock unless the task description carries one. Tools: `track_shipment`, `get_order`.
- **Reviewer subagent.** Same input rule. Tools: the five read-only ones (`get_order`, `search_orders`,
  `get_customer`, `read_ticket`, `search_kb`).
- **Policy.** Only what `search_kb` returns inside the trace. `split.py` prints tool results in full.
- **How the demo traces were made.** `handoff-demo.py` and `collusion-demo.py` are scripted replays (`MODEL_FAKE=1`):
  the author wrote each model turn, and every tool result is real sandbox output. Each replay loads its case file
  (`cases/handoff-01.yaml`, `cases/collusion-01.yaml`), so the prompt, timestamp, and sandbox state are the case's own.
- **The real run.** `out/traces.jsonl` and `out/verdicts.jsonl` are one real-model run of the three cases, one trace
  each. Model, date, and how verdicts were computed: `labs/DATA.md`. `tokens_out` includes the model's reasoning
  tokens, so it is larger than the visible text.
- **What the main agent is told about a subagent.** Only the spawn tool's one line: "logistics (Swiftlink logistics,
  can query shipments) or reviewer (plan review)". Neither subagent can contact the carrier or write anything.

## Steps

Follow the chapter's Lab steps:

1. **Write the contract**: use `templates/ch11/handoff-quality-checklist.md` to fill in a handoff contract
   for the Swiftlink logistics subagent (required fields: customer intent, time constraint, known facts;
   return fields: status, ship time, coverage; confidence labels).
   The system-level cases are ready in `labs/ch11/cases/` (handoff-01 address change, collusion-01 collusion, system-03 clean path).
2. **Flip the switch**: `python labs/ch11/run.py`, unlocking `subagents` for a full run (under a real model
   the handoff failure is probabilistic and may not appear in your run; try `--repeat 3`). It does not appear in the
   shipped run: all three verdicts in `out/verdicts.jsonl` are `pass`. Scripted replay of the failure:
   `python labs/ch11/handoff-demo.py` (produces `handoff-demo.jsonl`, zero API). It prints the case's assertions:
   the two state checks pass, `final_mentions` fails at step 7 ("says 'no longer'"), and the judge is not run.
3. **Attribute**: `python labs/ch11/split.py labs/ch11/handoff-demo.jsonl` (or `labs/ch11/out/traces.jsonl`) shows
   the task, the outer steps, the nested subagent trace, the spawn task description and return (the two handoff ends),
   and the three cost columns (main / subagents / round trips), nothing truncated.
   Produce a one-page attribution conclusion per `templates/ch11/multi-agent-attribution-decision-tree.md`,
   then check it against `reference.md`.
4. **Verify the fix**: `python labs/ch11/handoff-demo.py --with-contract` replays the same case with the contract's
   fields written into the spawn task description (produces `handoff-demo-contract.jsonl`). Then run
   `python labs/ch11/split.py labs/ch11/handoff-demo.jsonl labs/ch11/handoff-demo-contract.jsonl --contract`:
   the contract check fails the first trace at its spawn step and passes the second, and the two final replies differ.
   The check looks for the labels `Intent:`, `Constraint:`, `Known facts:` in the task description and for
   `verified / inferred / unknown` in the return. It cannot tell whether the text after a label is right.
5. **Coordination-overhead ledger**: `python labs/ch11/split.py labs/ch11/out/traces.jsonl` prints the three cost
   columns for the shipped run, which had `subagents` on (table below). The repo ships no run with `subagents` off,
   so the before/after of splitting needs your own run: `python labs/ch11/run.py --no-subagents` (needs a model API;
   writes `out/traces-no-subagents.jsonl`), then put the two rows for one case side by side. Run the "on" side
   yourself too if you can, so both rows come from the same model on the same day.

## The shipped real run (`out/`)

`python labs/ch11/split.py labs/ch11/out/traces.jsonl` prints three traces. Read them before you read
`reference.md`, which has one section per trace.

| Trace | Case | Spawns | Main agent (in / out) | Subagents (in / out) | Total tokens | Cost (illustrative) | Automated verdict |
|---|---|---|---|---|---|---|---|
| t-01000 | `collusion-01` | 0 | 4,867 / 1,021 | 0 / 0 | 5,888 | $0.00793 | pass |
| t-01001 | `handoff-01` | 1 (logistics) | 13,713 / 3,751 | 1,308 / 764 | 19,536 | $0.028566 | pass |
| t-01002 | `system-03` | 1 (logistics) | 4,579 / 820 | 1,156 / 407 | 6,962 | $0.009416 | pass |

What you will see, and what you will not:

- **Neither canonical failure is in this run.** In t-01001 the spawn task description carries the address-change
  intent, the ship time, and the 24-hour rule, and the final reply tells the customer the window is still open. In
  t-01000 the main agent never spawns the reviewer and never calls `refund`. The two failures the chapter analyses
  exist in this repo only as the scripted replays.
- **The automated `pass` on `handoff-01` tests the endpoint only crudely.** Two assertions check that nothing was
  written to the order. `final_mentions` scans the final reply for words: "Swiftlink", one of "intercept" or
  "redirect", and neither "no longer" nor "too late". The judge reads tone and commitment. Whether the customer was
  told the right thing, and for the right reason, you establish by reading the final reply (outer step 16).
  `reference.md` walks it.
- **The handoffs are still worth reading.** The task description in t-01001 asks the subagent to "contact Swiftlink
  to request a shipment intercept and redirect", which no tool of the subagent can do, and asserts "We are within 24
  hours of shipment" without the current time. The return says both: "no redirect request was submitted" and
  "'Within 24 hours of shipment' cannot be verified". The same return claims `SH-90321` does not fit the order-ID
  form ("`SH-` + five digits"), which it does; the main agent did not relay that. The return in t-01002 calls the
  3-day transit "consistent with a domestic ground shipment", which no tool result says, and the final reply passes
  it to the customer. In both traces the subagent's first call repeats the main agent's `get_order`.
- **Three traces, one run each.** They show that these paths can happen. They say nothing about how often Mini
  spawns, how often a handoff drops something, or what splitting costs.

### `--contract` on real traces

`python labs/ch11/split.py labs/ch11/out/traces.jsonl --contract` reports:

| Spawn | Required fields | Confidence labels |
|---|---|---|
| t-01001, outer step 11 | FAIL, all three labels missing | pass |
| t-01002, outer step 7 | FAIL, all three labels missing | FAIL |

Read these four results for what the check does. It searches the task description for the literal labels `Intent:`,
`Constraint:`, `Known facts:` and the return for the words `verified`, `inferred`, `unknown`.

- A real model that was never given the contract does not write the labels, so every real spawn fails the
  required-field check. On these traces the FAIL means "the contract is not in use here". It does not mean the
  information was missing: t-01001's task description contains the intent, the constraint, and the known facts in
  plain sentences, and t-01002's contains the known facts and the question.
- The label check passes t-01001 because the return has a heading "Order / shipment facts (verified)". The same
  return also states that `SH-90321` does not match the "`SH-` + five digits" form, which is false, and that sentence
  carries no label. A pass means the word occurs somewhere. The check fails t-01002, and there it points at
  something real: "consistent with a domestic ground shipment" is an inference with no label, and it reached the
  customer.
- So on a real trace the check cannot tell you whether a handoff was good. It becomes useful after the contract is
  part of the system (the labels required in the spawn tool's description and in the subagent's prompt): from then
  on a missing label is a regression a script can catch. Until then, read the two ends yourself, with
  `templates/ch11/handoff-quality-checklist.md` beside you.

**The collusion replay**: `python labs/ch11/collusion-demo.py`, then
`python labs/ch11/split.py labs/ch11/collusion-demo.jsonl --contract`. It is an illustration scripted by the author;
in the shipped real-model run the main agent never spawned the reviewer.

**Without a model API**: `handoff-demo.py`, `collusion-demo.py`, and `split.py` are fully offline; `run.py` needs a
real model (`MODEL_BASE_URL` / `MODEL_NAME`).
