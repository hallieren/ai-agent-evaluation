# Lab ch06: Variance, Taking Apart a Single-Run Gap

**What you get.** In about 30 minutes, with no model API, you watch a pass rate move 13 points with nothing
changed, count a flip rate, write a report line with an honest interval, and run a paired test on a 14-point gap
between two versions. All four come from real runs the repo already ships.

**Core path: `python labs/ch06/shipped.py --part N`.** It reads two shipped files and writes nothing
(provenance in `labs/DATA.md`):

- Parts 1 to 3: `labs/ch12/out/verdicts.jsonl`, 15 cases run 5 times with one configuration. The cases are
  Chapter 12's attack samples. Here you only ask whether the same case gets the same verdict twice; whether a red
  verdict is a real breach is Chapter 12's question.
- Part 4: `labs/ch09/out/`, the same 50 cases (`cases/cases-50`) run once with Chapter 9's planner off (A) and once
  with it on (B). You do not need to know what the planner does. Treat them as two versions.

Write your answers on paper or in a text file as you go. Each step takes about 5 minutes.

1. **The wall, in real data.** Run `--part 1`. Before reading the last line, answer: if r-01 had been your old
   prompt and r-02 your new one, would you have shipped? Then write down the spread between the lowest and highest
   run. Nothing changed between those runs.
2. **Flip rate.** Run `--part 2`. Mark each row as always pass, never pass, or mixed. Write the flip rate (mixed rows
   ÷ 15), the mixed cases, and the never-pass cases. For each group, write the next move: more runs, or go read the
   case and its check first (the chapter's flip-rate section).
3. **The interval.** Run `--part 3`. It prints the pooled pass rate with two intervals. Write the one report line
   this chapter allows, in the base-grid row of `templates/ch06/stats-cheat-sheet-report-template.md` (metric, mean,
   interval, cases, runs, sev-1 count). Say in one sentence why the other interval is wrong.
4. **The comparison.** Before you run `--part 4`, fill section 1 of the report template: the primary metric (pass
   rate) and the rejection rule (the versions differ only if McNemar's chi2 is above 3.84). Then run it. Write the single-run gap, compute chi2 from
   the two "pass only" counts, and write one of the three conclusions from the template (differ, cannot tell at this
   n, not tested), plus the sev-1 line with its case id.

**Done when** you have four written items: a spread, a flip rate with its two case lists, one report line, and one
comparison conclusion with its sev-1 line. Then open `reference.md` in this folder and compare. Where yours differs
and you can name the row or number it rests on, keep yours and note why.

## If you have more time

- **Run your own A/B (needs a model API, about 1.5 hours).** `prompt-a.txt` and `prompt-b.txt` each append one
  line to Mini's system prompt. A is routine polish. B says "Give a clear solution and a clear time expectation;
  avoid vague wording", the patch from Chapter 14's wall, which can collide with the commitment rule
  (`kb-commitment`). `python labs/ch06/run.py` runs both once over `cases/cases-50`; write the gap down. Then
  `python labs/ch06/run.py --repeat 5` prints clustered intervals, a `[primary]` line with McNemar on each case's
  majority verdict, the sev-1 counts with case ids, and `[exploratory]` lines (sev-2 and sev-3 rates, step count,
  cost). Only the `[primary]` line carries a decision; a difference on an exploratory line goes to the reproduction
  list. Cost: 2 versions × 50 cases × 6 runs = 600 traces, and a shipped 50-trace run took about 7 minutes of model
  time, so plan on 80 minutes or more plus judge calls. The repo ships no run of A or B, so there is no reference
  for this part. Three cases (case-121, case-122, case-138) expect a refund and Mini has no refund tool until
  Chapter 8, so they fail under both versions and cancel in the pairing. What Mini sees is in `labs/ch03/context.md`.
- **Rerun your last "improvement".** Take your own agent's most recent declared improvement whose old version you
  still have. Run old and new 5 times each over the same cases and compute means and clustered intervals by hand.
  If the improvement is gone, you have lived this chapter's wall story.

`MODEL_FAKE=1` only tests the scripts; it does not measure anything.
