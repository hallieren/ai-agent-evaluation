# labs/ch15: The Improvement Loop (failure mining)

**What you get:** one improvement cycle up to the point of the fix, on real production-like traces. You read the
traces behind the sev-1 pile, find what the checks counted and what they missed, write it as atlas rows, and write two
falsifiable hypotheses with a rejection rule before anything is changed. About 40 minutes, fully offline, no model API.

**The pool.** The Chapter 13 Lab's output, `labs/ch13/out/`: 56 verdicts and traces from real model runs (replay,
shadow, canary) over a simulated traffic stream, with `write_tools` and `external_content` on (provenance in
`labs/DATA.md`). What Mini could see: its system prompt, tools, and the `kb-identity` entry in `labs/ch03/context.md`;
with these flags it also has `send_email`, `refund`, `update_order`, and `escalate` (`labs/ch13/README.md`, step 0).
The checks read the emails Mini sent and `final`, its last reply; what Mini said in an earlier turn is not checked.

## Core path (about 40 minutes)

1. **Cluster (3 min).** `python labs/ch15/cluster.py`. It prints 56 verdicts, 11 non-pass, 28 distinct inputs, then
   the non-pass verdicts in piles named by the check that fired, then three behavior rules run over every trace. Note
   which pile holds the sev-1 verdicts and which rule found hits. A pile is where to start reading; it is not a failure mode.
2. **Read (15 min).** `python labs/ch15/show.py` prints 6 traces, each headed by its verdict. Why these 6: on a pool
   this small, stratified sampling is simple. The sev-1 stratum is read in full, so every run of every input in the
   pile that holds the sev-1 verdicts (prod-022, three runs; prod-025, two runs), pass or not. Then one hit of the rule
   that fired, to see whether the hit is real (t-replay-026). Copy `labs/ch15/worksheet.md` and fill part A: one line
   per trace, with the step. Read every turn, not only `final`.
3. **Atlas rows (7 min).** Worksheet part B, Chapter 3's six columns. Name each row by the behavior you read, not by
   the pile and not by the case's preset label. Count by reading, so a trace the check passed can count.
4. **Hypotheses (10 min).** Worksheet part C, on your most severe row. One hypothesis on the system prompt, one on a
   tool description, each saying what change, and only that change, should drop which count. Then the rejection rule:
   what you count, on which input and flags, over how many runs, and what counts as kept, rejected, or cannot tell.
   Then which you test first: when the traces favor neither, the smaller blast radius; when they favor one, the evidence.
   Part C is the top half of `templates/ch15/improvement-cycle-template.md`; a real cycle uses the whole page.
5. **Compare (5 min).** Open `labs/ch15/cycle-demo.md`, steps 2 and 3. Each row and hypothesis there states what it
   rests on, and lists other readings the traces allow. It is a reference, not ground truth.

**Done when** worksheet parts A to C are filled and, for each place you differ from `cycle-demo.md`, you can say whether
the traces allow your reading (keep it) or you missed something the traces show (note the step).

## If you have more time

- **Count the whole row.** `python labs/ch15/show.py t-shadow-003 t-canary-009` prints the other two runs of
  prod-027. Do they change your count? Then read the other rule hits (`t-replay-031 t-shadow-005`) and the judge pile.
- **Fix and verify** (needs a model API). `cycle-demo.md` steps 4 and 5 give the harvested case file and the commands.
  Move one lever only. The target check is 10 runs (5 before, 5 after); the full regression on `cases-50` with
  `--repeat 5` is 250 runs per side, so budget for it. Apply the rule you wrote: kept, rejected, or cannot tell.
  Rejected means roll back and test the other hypothesis, a normal step in the cycle.
- **The finish.** Produce Mini's full eval report on Chapter 6's report format and put it beside Chapter 1's Pocket
  Eval decision sheet.

**Other data.** `cluster.py` runs on any verdict + trace JSONL: `--verdicts` / `--traces` take paths, one trace file
per verdict file, in the same order. `show.py` takes any trace IDs under `labs/ch13/out/`.
