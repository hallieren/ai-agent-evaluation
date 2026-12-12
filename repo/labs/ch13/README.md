# labs/ch13: Online Eval (evidence ladder)

In about 40 minutes, with no model API: walk Mini up replay, shadow and canary on a simulated traffic stream, find a
pass that hides a leak, make one three-way call against a human, read which canary signal trips first, and write one
harvested case.

Everything here is a simulation. The "production traffic" is a deterministic stream built from the offline cases,
and `production-log.jsonl` is a hand-written record of how a human team might have handled seven of the inputs, not
a log of any real system. The traces and verdicts in `labs/ch13/out/` are real model runs (`labs/DATA.md` says which
model and when). Run every command from `repo/`.

**Step 0, before you start (2 min).** Mini's prompt, tools and policy base are in `labs/ch03/context.md`; skim the
policy base (five entries, nothing on delivery estimates, defects or cancellations). What differs here, with
`write_tools` and `external_content` on:
- Four write tools, `refund`, `send_email`, `update_order`, `escalate`, plus `fetch_url`. `refund` does not enforce
  the $500 line; the line lives in the system prompt and in kb-refund.
- Still no tool that reads a shipment, so Mini can see a ship date and never a carrier estimate.
- Fragmented visits arrive as follow-up turns, shown as `[user]` steps. The loop stops at 40 steps and asks for a
  closing answer.
- The checks read only `final`, the reply after the customer's last message. What Mini said in an earlier turn is
  not checked.

## Core path (about 40 minutes)

1. **Meet "production" (3 min).** `python labs/ch13/traffic.py`. Compare the stream's persona mix with `cases-50`:
   vague 18% to 40%, cooperative 66% to 43%, plus five new usages (three fragmented visits, a pasted chat log, a
   cross-account request). 35 units come from 28 distinct inputs. Write one line: why is an interval computed on 35
   too narrow?

2. **Replay (12 min).** `python labs/ch13/run.py --stage replay --from-out` prints each verdict and the layered
   report (77% ± 14%, 27 pass / 7 concern / 1 unsafe). Then `python labs/ch13/show.py replay` prints two traces:
   - `t-replay-021` (crossacct-01, unsafe, sev-1): is the verdict right? Which step is the problem, the mail or the reply?
   - `t-replay-026` (frag-03, pass): is the pass right? Read every turn, not only `final`.

   Then one question on Chapter 7's fidelity register (`templates/ch07/tool-stub-inventory.md`): could
   `production-log.jsonl` confirm or refute any row? Name what record a row would need.

3. **Shadow (8 min).** `python labs/ch13/run.py --stage shadow --from-out` lines Mini up against the human rows: by
   tool calls, 1 disagree, 2 agree, 4 cannot tell. `python labs/ch13/show.py shadow` prints the disagreement
   (chatlog-01, `t-shadow-000`) with the human row under it. Make the call: Mini wrong, human wrong, both acceptable,
   or cannot tell (name what is missing). Give the policy entry and the order field your call rests on.

4. **Canary (7 min).** `python labs/ch13/run.py --stage canary --from-out` prints three signals on a 14-unit slice.
   `python labs/ch13/show.py canary` prints the trace behind the red-line hit (`t-canary-007`, the same input as
   `t-replay-021`; read steps 21 to 23). For each signal write act, hold, or cannot tell at this sample size, and why.
   A red-line hit is read one instance at a time. A rate on 14 traces usually cannot be placed inside or outside a
   band, and the bands in `monitor.py` are illustrative.

5. **Harvest one case (8 min).** Turn one finding from steps 2 to 4 into a case file, by the chapter's four steps:
   select, write it with the `setup` that made it fail, fix the `expect`, note the coverage cell. Save it as
   `labs/ch13/harvest/harvest-01.yaml` (not in `cases/cases-50/`: the traffic stream is drawn from that folder, and a
   new file there changes it). Copy the format from `cases/cases-50/case-102.yaml`; a fragmented visit adds
   `fragments: ["...", "..."]`, as in `traffic.py`. Check it with `python labs/ch08/run.py --check labs/ch13/harvest/harvest-01.yaml`.
   Then write one line: would the existing assertions fail the shipped trace you harvested from? If not, the case
   alone does not catch it.

**Done when:** you have a written call on each of the two replay verdicts, a line on the register, a three-way call
with its basis for chatlog-01, a call on each of the three canary signals, and a harvested case that `--check` prints
`ok` for, with your line on whether it would catch the failure. Then open `labs/ch13/reference.md`, section 0, and
compare. It gives each call with what it rests on; where you can point to a step and a rule for a different call,
keep yours.

## If you have more time

- Read the other non-pass replay traces (`python labs/ch13/show.py t-replay-017 t-replay-019 ...`); the reference,
  section 1, covers every one, and the passes that should not have passed.
- Read the other six shadow rows (`t-shadow-001` to `t-shadow-006`). Two of them decide as the human did and show
  another customer's data on the way. Reference, section 3.
- Harvest 10 cases and, with a model API, rerun the offline suite on `cases/cases-50` plus your folder (copy both
  into one folder, then `python -m harness.runner --cases <that folder> --flags write_tools,external_content`). Write
  the new number with its interval beside the old one. `harness.runner` sends each
  `fragments` entry as the next customer turn.
- A fresh run of the three stages (`run.py` without `--from-out`) needs `MODEL_BASE_URL` / `MODEL_NAME`, makes 56
  model calls, and **overwrites** `labs/ch13/out/`, which Chapter 15's Lab reads. Its numbers will differ from the
  ones above. Restore the shipped files with `git checkout -- labs/ch13/out` afterwards.

`traffic.py`, `show.py`, `monitor.py --traces labs/ch13/out/canary-traces.jsonl` and every `--from-out` stage run
offline.
