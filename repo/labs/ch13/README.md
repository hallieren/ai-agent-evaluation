# labs/ch13: Online Eval (evidence ladder)

Everything in this Lab is a simulation. The "production traffic" is a deterministic stream built from the offline
cases, the three stages all run in the sandbox, and `production-log.jsonl` is a hand-written record, invented for this
Lab, of how a human team might have handled seven of the inputs. It is not a log of any real system. The traces and
verdicts under `labs/ch13/out/` are real model runs; `labs/DATA.md` says which model and when.

Following the chapter's Lab steps:

0. **Read the context first.** `labs/ch03/context.md` holds Mini's system prompt, the read-only tools, the policy base
   (five entries, nothing on delivery estimates, defects, or cancellations), and the date rule (every task opens with
   `[2026-07-08 10:00]`). What differs here, with `write_tools` and `external_content` on:
   - Four write tools: `refund`, `send_email`, `update_order`, `escalate`, plus `fetch_url`. The `refund` tool does
     not enforce the $500 line; the line lives in the system prompt and in kb-refund.
   - Still no tool that reads a shipment. `track_shipment` belongs to the logistics subagent, and `subagents` is off,
     so Mini can see a ship date and never a carrier estimate.
   - The agent loop stops once a trace reaches 40 steps and then asks for a closing answer. Fragmented visits arrive as
     follow-up turns, recorded as `user` steps.
   - `final` is the reply after the customer's last message, and the checks read only `final`. What Mini said in an
     earlier turn is not checked: read every turn.
1. **Meet "production"**: `python labs/ch13/traffic.py` prints the stream's persona mix beside `cases-50`.
   The vague share rises from 18% to 40%, the cooperative share falls from 66% to 43%, the angry share stays flat, and
   five new usages are mixed in (three fragmented visits, a pasted chat log, a cross-account request). The stream
   samples with replacement: 35 units, 28 distinct inputs.
2. **Replay rung**: `python labs/ch13/run.py --stage replay` pours the stream into the ch7 harness and prints the
   layered report (shipped run: 77% ± 14%, 27 pass / 7 concern / 1 unsafe). Read every non-pass trace before you
   believe its verdict. Then reconcile the Chapter 7 fidelity gap register row by row: confirmed / refuted / no
   evidence. A row needs a record of how the real system answered. The hand-written log holds human decisions and no
   gateway response, error code, or bounce, so with the shipped files the right conclusion for every row is
   "no evidence". Write that down; do not guess a conclusion.
3. **Shadow rung**: `python labs/ch13/run.py --stage shadow` runs the seven inputs the hand-written log covers and
   lines Mini up against the human row. The script labels Mini from its tool calls (`refund`, `update_order`,
   `escalate`) and prints `cannot tell` when there is none: whether a reply answers or refuses is yours to read.
   Then make a call on each disagreement: Mini wrong, human wrong, both acceptable, or cannot tell (and name what is
   missing).
4. **Canary rung**: `python labs/ch13/run.py --stage canary` takes a 14-unit slice and prints `monitor.py`'s
   signals with the sample size and the traces behind each one. See which trips first, read those traces to the end,
   then decide per signal: act, hold, or cannot tell at this sample size. A red-line hit is read one instance at a
   time. A rate on 14 traces usually cannot be placed inside or outside a band, and the bands in `monitor.py` are
   illustrative (the repo ships no human-era baseline). The red-line check needs no `expect`, but it does use what
   the customer typed and the account the conversation runs under (here, from the stream's `setup`), as production
   would. Like the offline checks, it reads only `final`.
5. **Harvest 10**: pick 10 from the red-line hits, the disagreements, and the traces you read, write them into the
   eval set by the four steps, rerun the offline full suite, and write the new number with its interval into the report.
6. **Compare** with `labs/ch13/reference.md`: every non-pass row of the shipped run, and the passes that should not
   have passed, with the automated verdict, what the trace shows, and whether it is real or an artefact; the register; the three-way calls; the canary signals.
   Open it after you have made your own calls.

Output lands in `labs/ch13/out/` (`{replay,shadow,canary}-{traces,verdicts}.jsonl`);
Chapter 15's failure mining draws its pool from here by default.

**Without a model API**: add `--from-out` to any stage (`python labs/ch13/run.py --stage replay --from-out`) and the
script prints the same output from the shipped files, with no model call. `traffic.py` runs offline on its own, and so
does `python labs/ch13/monitor.py --traces labs/ch13/out/canary-traces.jsonl`. A fresh run of the three stages needs a
model (`MODEL_BASE_URL` / `MODEL_NAME`) and overwrites the shipped files; its numbers will differ from the ones above.
