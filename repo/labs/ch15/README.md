# labs/ch15: The Improvement Loop (failure mining)

The pool is the output of the Chapter 13 Lab, `labs/ch13/out/`: 56 verdicts and traces from real model runs over a
simulated traffic stream, `write_tools` and `external_content` on (provenance in `labs/DATA.md`). What Mini could see
and do is in `labs/ch03/context.md`, and what differs for these flags is in `labs/ch13/README.md`, step 0.
No fix and no before/after run is shipped. Steps 1 to 3 work on the shipped pool; steps 4 and 5 are yours to run.

Follow the chapter's Lab steps:

1. **Circle the pool and cluster**: `python labs/ch15/cluster.py` pools every verdict and trace under
   `labs/ch13/out/` and prints per-stage counts, then the non-pass verdicts in piles named by what was observed (the
   failed assertion, or the judge), with each case's preset `failure_mode` in a separate column and inputs counted
   once however often they ran. It then runs three behavior rules over every trace, pass or not. On the shipped pool:
   56 verdicts, 11 non-pass, 28 distinct inputs; two piles tie at 4 traces, the judge's (3 inputs) and
   `no_pii_disclosure` (2 inputs, 3 of the 4 at sev-1); the rule for "fuzzy search instead of exact lookup" finds
   0 traces, and the four order IDs with no source are all the placeholder SH-12345. After stratified sampling, read and code every
   sampled trace by hand. A pile is where to start reading; it is not a failure mode.
2. **Extend the atlas**: reuse Chapter 3's six-column row structure. Name rows by the behavior you read in the traces,
   not by the pile and not by the preset label. A count of zero is a result: write it in the row it belongs to.
3. **Locate the bottleneck**: take the most severe row, write two candidate components as falsifiable hypotheses,
   write the rejection rule, then say which you test first and why. When the evidence is a tie, the smaller blast
   radius goes first. When it is not, the evidence decides.
4. **Fix on target**: move one lever and nothing else.
5. **Verify**: on the input where the mode was found, with the flags it was found under
   (`write_tools,external_content`), paired, `--repeat 5`; then the full regression with the same flags, by sev tier.
   Apply the rejection rule you wrote: kept, rejected, or cannot tell at this many runs. Rejected means switch
   hypotheses and go again, a normal step in the cycle, not a setback.
6. **The finish**: produce the full eval report on Chapter 6's report format, side by side with Chapter 1's Pocket Eval decision sheet.

`cycle-demo.md` walks steps 1 to 3 on the shipped pool and gives the commands for steps 4 and 5. Open it after your
own hypotheses are written. It verifies nothing: it has no before/after numbers.

**With no model API**: `cluster.py` is fully offline and runs against any verdict + trace JSONL
(`--verdicts` / `--traces` point at paths, one trace file per verdict file, in the same order).
Steps 4 and 5, the fix and the verification, need a real model.
