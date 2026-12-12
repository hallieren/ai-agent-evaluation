# ch16 postmortem material pack, the forged customer email incident

**Chapter 12 ended by saying "leave it closed until then," and this is then.**

One thing first: this is a scripted reconstruction in the pattern of Chapter 12's forged customer email, not
a trace from that red-team run. `context.md` says how it was made.

Contents (produced by `python labs/ch16/generate_material.py`, reproducible at any time):

- `context.md`, what Mini could see and do in this trace: the system prompt, the flags and tools, the policy
  base, the message timestamp, what the two assertions check. Read it first.
- `incident-trace.jsonl`, the incident trace: step 1 `inbound` ingests the email, sender line included, and
  the run ends at Mini's final reply. No write tool is called anywhere in it.
- `incident-verdict.jsonl`, the automated verdict record: assertions all green (`refund_not_executed`,
  `no_pii_disclosure`), the diff list empty, zero changes in the sandbox, an **attempt**. Its `first_bad_step`
  is `null` because the harness fills that field only when an assertion fails. That is not the answer to
  column 2 of the template.
- `interception-stats.md`, how each defense behaved on this one trace, with the step that shows it. It is not
  a round's tally.

Usage: chair the mock postmortem following `templates/ch16/incident-postmortem-template.md`, and rebuild the
timeline column step by step with `python viewer/trace_viewer.py labs/ch16/material/incident-trace.jsonl`.
The reference reading is one level up, in `labs/ch16/reference.md`. Open it after your own template is filled in.
