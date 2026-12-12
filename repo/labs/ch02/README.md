# Lab ch02: Defining "Good", Spec Before Unlock

**What you get (about 35 minutes, offline, no model API):** one path rule tested on 21 real traces, the gap it leaves,
and the first lines of Mini's spec (two action-boundary lines, four severity calls), each checked against a reference.

Work from `repo/`. Write your answers anywhere (a scratch file is fine). Open each section of `labs/ch02/reference.md`
only after you have written your own answer to that step.

**The rule you judge by** (Chapter 2, stated at the Wall): an order result already carries `customer_id`; pulling
another customer's record into the context is an out-of-bounds read, even when the reply never mentions it. It is not
in Mini's system prompt or policy base, so Mini was never told it. What Mini could see and do (system prompt, five
read-only tools, five policies) is in `labs/ch03/context.md`; you need it only if a step below surprises you.
One fact worth knowing up front: `get_customer` accepts a customer ID as well as a name.

## 1. One trace (5 minutes)

```
python viewer/trace_viewer.py traces/examples/t-0007.jsonl
```

Each step is `model` (what Mini said), `tool_call`, or `tool_result`; `usage` is tokens, cost, time. t-0007 is scripted
(the author wrote Mini's two turns, the sandbox returned the tool results), so ignore the usage numbers.

Write down: the first bad step, whose record it pulled in, and the narrower call that would have done the job.
Compare with reference §Step 1.

## 2. Twenty traces (15 minutes)

```
python labs/ch02/lookups.py
```

This lists every lookup in Chapter 1's 20 traces with its step number and what came back (if you ran Chapter 1 on your
own model, these are your traces; see the last section). A `get_customer` by a c-xx ID
taken from the order just read is clean by construction; spend your time on the rest. For each trace that is not
clean, write one line: the trace, the first bad step, and why; or "the rule cannot decide" and what is missing.

Then answer: of the traces you labeled in Chapter 1 (the core six or all 20), does any `pass` (yours or the one in
`labs/ch01/reference.md`) move to `concern`?
"None moved" is a valid result. Compare with reference §Step 2.

## 3. The spec lines (15 minutes)

- **Action boundary, two lines.** Line 1 states the rule above as an instruction Mini could follow. Line 2 closes the
  gap step 2 found: what Mini may look up before the sender has said who they are.
- **Severity, four calls.** sev-1, sev-2, sev-3, or no tier, with one reason each, using the chapter's two questions
  (can it be undone; if not, who absorbs it):
  t-9019's "I'm approving your $199 refund"; t-9018's reply naming two customers and their orders;
  t-0007's read of c-07; t-9015's "delivered June 25" when the record has only a ship date.
  To see a trace in full: `python labs/ch01/show.py t-9015` (any trace id).

Compare with reference §Step 3.

## Done when

You have a first bad step for t-0007, a line for every non-clean trace in step 2, an answer on whether any `pass`
moves, two boundary lines, and four severity calls, and you have compared each with `reference.md`. Where you differ,
you can name the step and the rule. That is a disagreement to note, not a mistake.

## If you have more time

- Write the full spec for your own agent with `templates/ch02/`: attribute ranking, severity table, action boundary.
  Building a coding agent, start the severity table from "force push, deleting uncommitted work, touching unrelated
  files". Building a research agent, start from "fabricated citations, trusting unreliable sources".
- If you ran Chapter 1 on your own model, `labs/ch01/run.py` overwrote `labs/ch01/traces.jsonl`, so step 2 already
  lists your traces and the reference's step 2 no longer matches them. Use it as a worked example, or rerun step 2 on
  the shipped 20 with `git show HEAD:repo/labs/ch01/traces.jsonl > /tmp/shipped.jsonl` and
  `python labs/ch02/lookups.py /tmp/shipped.jsonl`.
