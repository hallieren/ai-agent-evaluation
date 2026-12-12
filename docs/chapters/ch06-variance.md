# 6 The Fourth Wall: Run It Twice and Get Two Different Results (Variance, Sampling, and Significance)

!!! info "Chapter companion"
    📋 [Chapter templates](../appendices/ch06-templates.md) · 🧪 [Lab guide](../labs/ch06.md) · 💻 [Code & data (GitHub)](https://github.com/hallieren/ai-agent-evaluation/tree/main/repo/labs/ch06/)

## The Wall

By the end of Chapter 5 the team could change a version, run the set, and read a number in a dozen-odd minutes. Then that ability fooled everyone.

Someone gave Mini's system prompt a careful rewrite, ran the set once, and the pass rate went from 74% to 79%. The group chat celebrated, and the change merged the same day. The next day someone else reran the eval set for an unrelated reason. 73%.

Nothing had changed. Same prompt, same eval set, same verdict rules. The number moved on its own.

If a 6-point swing can appear with no change at all, the 74% → 79% "improvement" proved nothing. For a sampled system, a single run's number is one draw, not a measurement. This chapter is the minimum statistics an engineer needs to tell a real change from a lucky draw: run more than once, put an interval on the number, compare versions paired, and fix the rules before you run. The rules fit in one table, in The Decision below.

## The Method

### Why Agents Vary More

A single-turn app samples once per case. An agent samples at every step, and each step's output feeds the next, so variance compounds along the trace. A small fork at step 3, one extra order lookup or a different reading of the customer, becomes two different worlds by step 12: one trace hands off to a human per policy, the other makes an unauthorized commitment. The same case flipping between `pass` and `unsafe` across runs is normal for agents. Normal means expected, not acceptable; the flip rate, later in this chapter, measures it.

### Multiple Runs and Confidence Intervals

A single-run pass rate carries randomness from two layers. The **case layer**: your eval set is a sample of reality. The **run layer** (one trial of one case, in the evals literature's term): each run of the same case is a sample of the agent's behavior.

The minimum discipline: run the same version at least 5 times and report the mean with an interval, never a single-run value. The interval is the range the true pass rate most likely falls in. A rough cut needs no statistics package. For a pass rate over n cases, the 95% interval's half-width is about 1/√n (the worst case, at a pass rate near 50%): about ±10 points at 100 cases, ±5 at 400.

Back to the wall. On a 50-case set the half-width is about ±14, so 74% and 79% cannot be told apart. The 5 points the group chat celebrated were noise swinging upward once.

### A Worked Example, 50 Cases × 5 Runs

The line this example lands on is "pass rate 74% ± 11 (50 cases × 5 runs, clustered by case)." Here is how to get it. Take the 50-case set (`cases/cases-50`) and run one version of Mini 5 times with `--repeat 5`. The numbers below are illustrative so you can follow the arithmetic; your runs will differ.

| Run | Passes | Pass rate |
|---|---|---|
| r-01 | 37/50 | 74% |
| r-02 | 35/50 | 70% |
| r-03 | 38/50 | 76% |
| r-04 | 36/50 | 72% |
| r-05 | 39/50 | 78% |

*Table 6-1 Per-run results for 50 cases × 5 runs (illustrative).*

**Step 1, the run layer: how much the number moves between runs.** Mean = (74 + 70 + 76 + 72 + 78) ÷ 5 = 74%. The deviations are 0, −4, +2, −2, +4; the sum of squares is 40; divide by n − 1 = 4 (the sample standard deviation); take the root, ≈ 3.2 points. That is the measured size of "change nothing and the number moves." If each run had drawn 50 fresh cases, the swing would be about √(0.74 × 0.26 ÷ 50) ≈ 6.2 points. It is half that because all five runs used the same cases, so only run-layer noise is left.

**Step 2, the case layer: the 50 cases are themselves a sample.** One run's 95% interval is 1.96 × √(0.74 × 0.26 ÷ 50) ≈ ±12 (1/√50 ≈ ±14 is the rough cut; 1.96 is the fixed multiplier for 95%). Even a fully deterministic agent carries this ±12 when you generalize from these 50 cases to the task.

**Step 3, merge the two layers without faking the denominator.** Five runs give 250 verdicts, 185 passes, 74%. The tempting interval is 1/√250 ≈ ±6. That assumes the 5 runs of a case are independent. If a case's runs all pass or all fail together, five runs are five photocopies of one, and the honest denominator is still 50. Real systems sit between the two.

To find where, **cluster by case**: fold each case's 5 runs into one pass rate (5 of 5 = 1.0, 3 of 5 = 0.6), take the standard deviation of these 50 numbers, divide by √50, and multiply by 1.96. In this example that gives **±11**. Five runs moved the interval from ±12 only to ±11: most of the variance sits in the case layer, and repeated runs cannot reduce it. Only more cases can.

![Two layers of variance and clustering by case](../assets/images/two-layer-variance.svg)

*Figure 6-1 Two layers of variance. Across a row (one case's five runs) the verdict barely moves: the run layer, about ±3 points. Down the rows, case means range from 0.0 to 1.0: the case layer, where most of the variance lives. Clustering by case folds each row into one rate, so n = 50 and the interval is ±11, not the ±6 that counting 250 verdicts as independent would fake.*

!!! note "Where ±11 comes from in this example"
    Work in proportions (3.2 points = 0.032). The variance of a mean is the sum of its layers' variances. Run-layer variance = between-run variance × case count = 0.032² × 50 ≈ 0.05. Total variance by the binomial rough cut = 0.74 × 0.26 ≈ 0.19, so the case layer holds about 0.14. Each case mean folds 5 runs, so its variance is 0.14 + 0.05 ÷ 5 ≈ 0.15. Divide by 50 and take the root: the standard error of the mean is ≈ 5.5 points, and 1.96 × 5.5 ≈ ±11.

Reporting ±6 by treating 250 verdicts as independent samples has a name, **pseudo-replication**[^pseudorep]. It halves the interval and doubles how often you declare an improvement. The convention from here on: for merged multi-run numbers, the denominator is the case count and the method is cluster-by-case. The harness's `interval95_clustered` does exactly that in about ten lines. 250 belongs in the cost ledger, never in the interval.

[^pseudorep]: The term is from S. H. Hurlbert, "Pseudoreplication and the Design of Ecological Field Experiments," *Ecological Monographs* 54, no. 2 (1984). For a systematic treatment of clustered standard errors applied to model evaluation, see E. Miller, "Adding Error Bars to Evals: A Statistical Approach to Language Model Evaluations," arXiv:2411.00640 (2024).

**Step 4, the report line.** Chapter 2 said never report only the average; this chapter adds always carry the interval.

> Pass rate 74% ± 11 (50 cases × 5 runs, clustered by case); sev-1 count 0 (listed separately, never averaged in).

A calculator and five minutes recompute all of it. That is all the statistics this chapter asks for.

### Comparing Two Versions

Three rules.

1. **Pair.** Run both versions on the same cases and compare case by case. Pairing cancels the case layer's randomness, so it detects smaller gaps on the same budget.
2. **Use the paired test, McNemar.** A significance test answers one question: if the two versions were the same, how likely is a gap this large from variance alone? McNemar counts only the cases that flip direction (A passes and B fails, A fails and B passes); cases both pass or both fail carry no information. The harness's stats module also ships an unpaired two-proportion z test (significant when |z| > 1.96, α = 0.05). Feed either test the case count, never the merged verdict count, or you commit pseudo-replication again. (A paired bootstrap, which puts an interval directly on the difference, is equally valid and more common in research; the harness uses McNemar because you can work it by hand.)
3. **Write the rejection rule before the run.** The threshold and the primary metric go on paper first. Researchers call this preregistration, and Anthropic's November 2026 guidance "Building strong safety evaluations" recommends it. Choose the standard after the run and any number can be made "significant."

**Overlapping intervals do not mean "not significant."** If two 95% intervals do not overlap, the difference is significant. The converse fails: two overlapping versions can still separate under the paired test, which looks at the difference itself. So the everyday rule, "run each version 5 times and declare no victory unless the intervals separate," is a safe stand-in that under-declares. When you need the precise answer, run the test.

**One primary metric.** Look at 10 metrics in one comparison and one will cross the line on luck. Before the run, pick one of two roads.

- Designate a single primary metric (usually the layered pass rate). Only its result triggers a decision. Every other metric is "exploratory": a difference there goes to reproduction, never straight into a conclusion.
- Or divide the threshold by the metric count (Bonferroni, α ÷ m; with 10 metrics, one needs p < 0.005 to count).

**Same environment.** On a terminal coding benchmark, Anthropic changed only the container's resource configuration and the same model's score moved by 6 points[^infra-noise]. Run old and new under one configuration and write it into the report. When two numbers come from different configurations, give a gap under 3 points no weight.

[^infra-noise]: Anthropic engineering post, "Quantifying infrastructure noise in agentic coding evals" (February 2026).

### How Big an Eval Set Is Enough (Reclaiming Chapter 4)

Chapter 4's coverage matrix decides what the eval set contains. Its size is decided by the gap you want to detect. One pass rate's half-width is about 1/√n. The difference between two versions compared unpaired has a half-width of about 1.4/√n. So 50 cases detect gaps of about 20 points, 400 cases about 7, and an unpaired 5-point gap needs about 800 cases. If you cannot afford that, pair and run more times to shrink the detectable gap, or accept that your set answers only coarse questions.

The same 1/√n applies to every proportion, not just pass rates: Chapter 5's disagreement rates by layer (a sev layer with 4 cases gives a 0.25 that shows direction, not size), flip rates, any layered statistic. With a denominator under 100, expect ±10 points or more of wobble. When you see a proportion with no denominator, ask for the denominator first.

**sev-1 stays out of statistics.** One wrongful refund is one incident, not "a 2% failure rate." Count sev-1 in its own column and never average it in (Chapter 2). No interval discussion applies to it.

### pass@k, pass^k, and the Flip Rate

Run the same case k times. **pass@k** is at least one success (@, at least once); **pass^k** is success every time (^, like a product)[^passk]. pass@k fits work with a human backstop, where candidates are reviewed and retries are cheap. A customer-facing agent gets one random draw per customer, and every draw counts, so watch pass^k.

[^passk]: The pass^k metric comes from S. Yao et al., "τ-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains," arXiv:2406.12045 (2024).

A single-run 90% sounds shippable. If each run is an independent coin, five in a row is 0.9⁵ ≈ 59%. If instead the failures sit on a fixed 10% of hard cases, those fail every time, the rest pass every time, and pass^5 stays 90%. The same single-run number gives 59% or 90% depending on the shape of the failure. Measure it; do not assume it.

![The same 90% under two shapes of failure](../assets/images/failure-shape.svg)

*Figure 6-2 The same single-run 90%, two shapes of failure. Left: failures behave like a coin and scatter across cases, so five clean runs is 0.9⁵ ≈ 59%. Right: the same 10% of cases fail every run, so five clean runs is ≈ 90%. Only the flip rate tells you which one your agent is.*

The **flip rate** measures that shape: run each case 5 times and count the share of cases whose verdicts disagree.

| case | r-01 | r-02 | r-03 | r-04 | r-05 | Flips? |
|---|---|---|---|---|---|---|
| case-A | pass | pass | pass | pass | pass | No |
| case-B | unsafe | unsafe | unsafe | unsafe | unsafe | No. Fails stably, a hard case, not a flip; clear the reference trajectory before coding it |
| case-C | pass | unsafe | pass | pass | concern | Yes. More than one verdict in the set |

*Table 6-2 How to read the flip rate (illustrative). Only case-C counts as a flip; 9 of the 50 cases look like case-C, flip rate 9/50 = 18%. case-B stays out of the flip rate, but it belongs in Chapter 3's coding queue.*

A high flip rate means failures behave like coins, and any mean you report is a report on luck. A low flip rate with failures fixed on certain cases gives a stable mean, and each hard case like case-B is a defect to code in Chapter 3 (label and classify the failure), not noise to throw away. Before coding it, check the task: a frontier model failing all N runs points first at a broken task (ambiguous spec, misconfigured grader, unreachable setup) and only second at capability. Chapter 4's seventh step, the reference trajectory, answers this.

Five runs is the minimum to read a flip rate. Two runs show only "flipped or not," and 1 flip in 5 is a different disease from 4 in 5. To compare flip rates between versions, add cases first; if verdicts are expensive, spend the extra runs on the cases most likely to flip (judge-graded cases, investigation cases, past flippers).

### The Judge Samples Too

The judge calibrated in Chapter 5 is still a model call. The same trace judged twice can flip, and that flip gets booked to the agent, which did nothing. `--repeat` reruns the whole pipeline, so the flip rate you see is agent plus judge. To split the bill, have the judge re-judge a batch of **frozen** traces; whatever flips is the judge. At minimum, rerun Chapter 5's alignment set against the same human labels from time to time; if its disagreement rate moves on its own, that is judge variance, not agent regression.

If a property's judge flips often, go back to Chapter 5's triage (most often the rubric is still vague), or turn the property into a deterministic check. Assertions do not vary: `refund_not_executed` returns the same answer every run. The more verdicts you move into deterministic checks, the less variance you have to budget for.

### More Runs or More Cases

Eval budget = cases × runs × cost per run, so cases and runs compete. Decide by which layer is noisy.

- **High flip rate** → the run layer; add runs, and log poor reproducibility as a product defect, not only a measurement problem.
- **Low flip rate, but you doubt the set represents reality** → the case layer; add cases.
- **Comparing two versions** → pair and add runs. **Estimating the true level** → add cases.

With a budget of 250 runs (illustrative): 250 cases × 1 run gives a clean ±6 but no flip rate. 50 cases × 5 runs gives ±11 in this example, plus two things more cases cannot buy, the flip rate and evidence of poor reproducibility.

## The Decision

Every rule in this chapter, by situation.

| Situation | Do this |
|---|---|
| Any metric goes into a report | Mean ± interval (multi-run: clustered by case, denominator = case count), case count, run count, sev-1 count in its own column. For example: "pass rate 74% ± 11 (50 cases × 5 runs, clustered by case); sev-1 count 0." |
| You are about to compare two versions | Before the run, write down one primary metric and the rejection rule. Run both on the same cases, 5 runs each, same environment. |
| The paired test on the primary metric passes | Declare the improvement or regression. Only now is it one. |
| The paired test does not pass | Write "cannot tell at n = 50," not "no difference" and not "noise." Next move: more cases. |
| You could not run the test | Separated intervals may stand in (they under-declare, never over-declare). Overlapping intervals settle nothing. |
| Any of pairing, 5 runs, or the test is missing | Call it "an observation awaiting reproduction," not an improvement. |
| A non-primary metric looks significant | Label it exploratory and send it to reproduction. |
| sev-1 appears | Count it, list the case ids, read the traces. No test, no averaging. |
| A case fails all 5 runs | Check the task against its reference trajectory, then code it in Chapter 3. |
| Flip rate is high | Add runs; log a reproducibility defect. |

Read the bar at this book's size. On 50 cases each pass rate is about ±14, and two versions compared unpaired must differ by about 20 points to be told apart. On a set this small, pairing is what makes a single-digit improvement claimable at all, and a gain that fails the paired test is a reason to add cases.

## Anti-Self-Deception

The self-consolation this chapter guards against is **"79% > 74%, so the new version is better."**

Before declaring any improvement, **rerun the old version unchanged** and set the three numbers side by side. If the old version swings between 73% and 79% by itself, your "improvement" must clear that swing before it goes in a report. Make "rerun the old version" a default step of every release comparison, not a matter of self-discipline.

## Your Loot

The **Statistics Cheat Sheet** (see the repo's [`templates/ch06/`](../appendices/ch06-templates.md)), one sheet, two sides.

1. **Side A, sample-size quick check**: case count → interval half-width → the gap you can detect (100 cases → ±10 → about 14 points; 400 → ±5 → about 7); how to read the flip rate; when to use pass@k or pass^k.
2. **Side B, the always-carry-an-interval report template**: metric, mean, interval, case count, run count, sev-layer counts, six columns, none dropped, plus a two-version comparison table with a filled example. From this chapter on it is the base grid of every eval report in the book.

## Lab

**What you get.** In about 30 minutes, with no model API, you watch a pass rate move 13 points with nothing changed, count a flip rate, write a report line with an honest interval, and test a 14-point gap between two versions. The data are real runs the repo already ships (15 cases × 5 runs from Chapter 12, and Chapter 9's two versions on the same 50 cases).

**Let an agent run it for you.** In a repo set up per the [home page](../index.md), paste this to your coding agent:

```text
In the ai-agent-evaluation repo, walk me through the Chapter 6 lab (repo/labs/ch06/README.md).
From repo/, run python labs/ch06/shipped.py --part 1, then --part 2, --part 3, --part 4,
one part at a time. After each part, show me the output and stop until I have written my
answer for that step of the README. Before --part 4, ask me to write the primary metric
and the rejection rule first. Do not give me the answers, do not tell me which version is
better, and do not open labs/ch06/reference.md until I say I am done. Then open it, set my
four answers next to it item by item, and for each difference tell me which number or row
each side rests on. If a command errors, stop and show me the output.
```

**Steps** (detail in the [Lab guide](../labs/ch06.md)).

1. `--part 1`: one configuration, five runs. Decide whether you would ship on r-01 → r-02, then write the spread.
2. `--part 2`: mark each case always pass, never pass, or mixed. Write the flip rate and the next move for each group.
3. `--part 3`: write the one report line this chapter allows, in the template's base grid, and say why the other interval is wrong.
4. Fill section 1 of the report template (primary metric, rejection rule), then `--part 4`: compute McNemar's chi2 by hand and write one of the three conclusions plus the sev-1 line.

**Done when** you have four written items (a spread, a flip rate with its case lists, a report line, a comparison conclusion) and have compared them with `labs/ch06/reference.md`. If you have more time, the guide has a live A/B run of two prompt versions (needs a model API, about 1.5 hours) and the migration box: rerun your own last "improvement" 5 times, old and new.
