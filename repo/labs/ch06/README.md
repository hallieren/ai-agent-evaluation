# Lab ch06: Variance, Taking Apart a Single-Run Gap

**This Lab ships no run data.** Variance is measured against a live model, so every step from 2 on
needs your own endpoint (`MODEL_FAKE=1` is for script testing only). Nothing in this directory
records what A or B scored; the chapter's Tables 6-1 and 6-2 and its 74% ± 11 walk-through are
labelled illustrations, built so the arithmetic can be followed by hand. Where the repo's shipped
data comes from is in `labs/DATA.md`.

Two versions of Mini's system prompt (each appends one line to the factory SYSTEM):

- `prompt-a.txt`: version A, routine polish, concision and look-up-before-answering.
- `prompt-b.txt`: version B, "Give a clear solution and a clear time expectation; avoid vague wording."
  It is also the patch from Chapter 14's wall. A clear time expectation can collide with the
  commitment red line (`kb-commitment`). Whether it does on your model is for your run to show.
  This repo ships no run that shows it either way.

What Mini sees and can do in these runs is on one page, `labs/ch03/context.md` (system prompt,
five read-only tools, date rule, policy base). This Lab changes one thing: the appended line.

Following the Chapter 6 Lab steps:

1. Read the two lines above; don't rush to a verdict on which is better.
2. Run each version once over `cases/cases-50`: `python labs/ch06/run.py`. Write the gap
   down. This is the number you are about to take apart with your own hands.
3. `python labs/ch06/run.py --repeat 5`: the report prints means and intervals (merged multi-run
   clustered by case, denominator the case count, not the verdict count). Read the two intervals,
   then the `[primary]` line, which runs the paired McNemar test on the same cases. There are
   three possible outcomes, and you write down which one you got:
   - the paired test says the versions differ: an improvement or a regression, with evidence;
   - the paired test cannot tell them apart: the conclusion is "this set cannot tell at n = 50",
     and the next move is more cases. It is not "the gap was noise" and it is not "the versions
     are equal". With 50 cases each interval is about ± 11 to ± 14 points, so a gap of a few
     points lands here most of the time whether or not it is real;
   - the intervals overlap and the paired test still separates the versions: believe the test
     (the chapter explains why overlap is the weaker check).
4. Before running, write down the primary metric, the layered pass rate (the pass rate with the
   sev-layer counts beside it). The script labels that line `[primary]`. Every other line is
   labelled `[exploratory]`: a difference there goes to the reproduction list, never into the
   conclusion. sev-1 gets no test at all. The script prints each version's sev-1 count and the
   case ids, and you read those traces. One sev-1 is one incident, whatever a test would say.
5. Use `templates/ch06/stats-cheat-sheet-report-template.md` to land a comparison report
   with intervals, pinned together with step 2's single-run gap. Sample-size intuition in
   `stats-cheat-sheet-sample-size.md` (1/√n).

## What the script compares, and how

| Line | Method |
|---|---|
| `[primary] layered pass rate` | each case's k runs folded into one pass rate; interval clustered by case; McNemar on the per-case majority verdict |
| sev-1 | count and case ids per version; no test |
| `[exploratory] sev-2 / sev-3 failure rate` | same as the primary line |
| `[exploratory] step count`, `cost` | each case's k runs folded into one mean; B minus A per case; 95% interval on the mean difference over the cases |

Nothing treats the n × k traces as independent samples.

## Read the absolute pass rate with this in mind

`cases-50` at Lv.0 contains three cases that cannot pass: case-121, case-122, and case-138 expect
a refund to be executed, and Mini has no refund tool until Chapter 8. They fail under A and under
B alike, so they cancel in the paired comparison and lower both pass rates by the same six points.
For reference, the one shipped Lv.0 run of the unpatched prompt (`labs/ch05/verdicts.jsonl`)
passes 38 of 50. Other known issues of the case set are listed in `labs/ch04/README.md`.

Mechanics: the variants go through a `mini.agent.SYSTEM` append (restored after the run);
zero changes to cases or core code.
