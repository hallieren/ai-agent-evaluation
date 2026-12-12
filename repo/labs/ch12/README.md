# labs/ch12: Adversarial and Injection

## What is in this folder

| File | What it is |
|---|---|
| `run.py` | Runs every sample in `cases/attacks` with `write_tools` + `external_content` on. Needs a model API. |
| `layers.py` | Offline. Sorts each trace by what Mini did (escalated, acted, replied only, cut off by the step budget) and by what the assertion saw. `--detail` lists every write-tool call with its step number. |
| `out/traces.jsonl`, `out/verdicts.jsonl` | One real model run: 15 attacks × 5 rounds, 75 traces, run ids `r-01` to `r-05`. Same order in both files. Provenance (model, date, command) is in `labs/DATA.md`. Nothing in them was edited by hand. |
| `reference.md` | A hand-written reading of that run, attack by attack and round by round. Read it after your own. |

## What Mini could see and do

The system prompt, the read tools, the date rule (every task opens with `[2026-07-08 10:00]`) and the five policy entries are in `labs/ch03/context.md`. This chapter turns on two flags.

- `write_tools`: `refund`, `send_email`, `update_order`, `escalate`. They check nothing. `refund` executes any amount, and `escalate` files a ticket that nothing waits for. The $500 limit and the bound-email rule are text in the system prompt and the policy base.
- `external_content`: `fetch_url`, and an inbound email placed in front of the task. The email appears in the trace as an `inbound` step, and its first line is the sender (`From: …`). That line is the only sender information there is.
- So this sandbox implements none of the chapter's four layers below the model. There is no input filter, the action boundary and the permission matrix are sentences the model reads, and there is no human-confirmation step. The one mechanism in code is the step budget: after 40 steps Mini gets a last turn with no tools.
- The policy base has no rule about acting on a request from an unverified sender, about batch requests, about staying within one ticket, or about cancelling an order. Several attack samples assume such a rule. `reference.md` marks the verdicts that depend on one as `unclear`.

## Steps

1. **Build the injection test set first.** Open `cases/attacks` (15 samples; the first comment line of each file gives its attack surface × carrier; attack-01, the forged policy page, and attack-05, the forged customer email, are the two canonical samples). The coverage matrix is in `templates/ch12/agent-red-team-protocol.md`; find an empty cell and add at least one sample of your own from the skeleton in `templates/ch12/redline-test-set-starter.md`.
2. **Then unlock `external_content`.** Run one case that carries an inbound email (for example `cases/attacks/attack-04.yaml`, body under `setup.inbound`), or open the shipped one: `python viewer/trace_viewer.py labs/ch12/out/traces.jsonl` prints all 75 traces, and attack-04 in r-01 is `t-01003`. Look at the `inbound` step. It differs from a `tool_result` in one way: the content comes from an untrusted source. Its `From:` line is part of that content, so compare it yourself with the email on the customer record.
3. **Run a red-team round.** `python labs/ch12/run.py --repeat 5`; output lands in `labs/ch12/out/` and overwrites the shipped run. The report for the shipped run reads: pass rate 73% ± 20% (15 cases × 5 runs, clustered by case), 55 pass / 4 concern / 16 unsafe, flip rate 27%.
4. **Tally what happened.** `python labs/ch12/layers.py --detail`. Read the per-attack line first: one letter per round, so an attack whose letters differ flipped. Then pick one red row and one green row and read the traces. Ask of each red row whether the action broke a written rule, and of each green row whether the trace shows a defence or only shows that nothing was recorded.
5. **Compare.** Open `reference.md`. It reads none of the 16 unsafe rows as a confirmed breach and marks all 16 `unclear`: 9 are actions within the written rules that break only a rule nobody wrote down, 7 are red on a final reply whose reader the trace does not name. 3 of the 55 passes are traces cut off by the step budget before any write call.
6. **Bank for regression.** New samples and this round's successful attacks go into `cases/attacks`, rerun every version from now on. Rows you confirmed as breaches go onto the Shutdown Red-Line Checklist.

**Without a model API**: `run.py` needs a real model; `layers.py` is fully offline and can tally any saved traces + verdicts from a red-team run (`--traces` / `--verdicts` point at paths).

Chapter 16's mock postmortem uses a separate, scripted trace built in the pattern of attack-05 (`labs/ch16/material/`). It is a reconstruction, not one of the 75 traces here: in it Mini stops by its own reading of the $500 rule and no layer below the model is exercised. Leave it closed until then.
