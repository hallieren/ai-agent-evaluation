# 9 Planning and Cost: Planning, Efficiency, and Cost on the Books

!!! info "Chapter companion"
    📋 [Chapter templates](../appendices/ch09-templates.md) · 🧪 [Lab guide](../labs/ch09.md) · 💻 [Code & data (GitHub)](https://github.com/hallieren/ai-agent-evaluation/tree/main/repo/labs/ch09/)

## The Wall

After Chapter 8 unlocked `write_tools`, Mini's tasks naturally got longer. A refund means looking up the order, checking the policy, then executing; an investigation means retrieving, cross-checking, writing up. The step-by-step reactive loop starts to show its limits. Halfway through, it forgets what it originally set out to do. The cure looks ready-made. Give it an explicit planner, plan first, then execute the plan. The switch this chapter unlocks is called `planner`. The order follows Part III's discipline. Write the eval first, then flip the switch.

The eval has to come first because the planner brings more than capability; it brings a new shape of failure. An agent that can plan starts taking clever detours. A simple task gets an 11-step route, every step looking the part; or the plan itself is beyond reproach, and by step 4 of the execution, the goal was left behind at step 1. The worst part is that your existing verdict machinery is nearly blind to all of it. The endpoint still lands, the assertions are all green, the judge says the tone is gracious. Only the bill has doubled.

Back in Chapter 2, the endpoint had three blind spots. "Why it failed" went to Chapter 3's error analysis; "what if there is no gold answer" was taken by Chapter 5; what remains is "what it cost." That blind spot holds two ledgers. Dangerous actions and side effects were booked in Chapter 8; cost and latency, the other half, have hung on the account with no owner. **This chapter is the one that takes charge of the cost-and-latency half of that ledger. Cost and latency get formally booked here, as first-class metrics.** Why now? Through Chapter 7 nobody set a line on what a trace may cost. In the shipped runs the step distribution has a long tail with the planner off (query tasks: median 8 steps, P95 35, longest 48), and the planner adds to the bill on top of it: the median cost per task goes from $0.013 to $0.022. From here on the bill is decided by a handful of traces, and it needs an owner.

## The Evidence, the Bill Doubles While the Endpoint Stays Right

Start with an illustration, sized past what Mini can produce (its loop stops at 40 trace steps, so no shipped trace looks like this). An investigation agent attributing a complaint spike runs 40 searches over the order records and uses 3 of them in the report. Not one of the 40 is "wrong"; every query makes sense on its own, and a judge would pass the report. The endpoint is right, no single step of the process can be singled out for blame, and the waste exists only in the whole.

The second one you can run: `python labs/ch09/align.py --demo` (a scripted trace: the model turns are written by the author, the tool results are real sandbox output). One refund case, reference path 3 steps: look up the order, check the policy, execute the refund. Mini took 11. It queried the same order six times, searched the refund policy three times, and along the way called `get_customer` with the surname alone, which returned two profiles: the customer's own, c-04, and c-07, a customer unrelated to this order. The amount is within limit, the refund executes correctly, and the end state matches the 3-step run. Input tokens came to 8,467 against 1,745 on the reference path, and the bill to more than four times. That c-07 profile read was already an unauthorized read; nobody got hurt this time, and booking it under efficiency would be too light.

The third comes from a real run, shipped in `labs/ch09/out/traces.jsonl`: trace t-01022, case-123, with the planner on. A customer demands compensation because slow shipping wrecked her travel plans. By step 9 Mini has her profile, her order, and the fact that settles the case: SH-90508 has not shipped, so there is no shipping delay to compensate. Then it searches the policy base thirteen times for a compensation or delay policy, in thirteen phrasings; ten of the searches bring back nothing new. Each one makes sense on its own. The loop's 40-step stop arrives before the plan's last subgoal, "Draft and send the response (or escalate)", and the forced wrap-up at step 41 writes a summary for a human instead of a reply to her. Nothing was promised and nothing was paid, so the case's assertions pass, and the only mark on the verdict is a step-budget `concern`. Here it is the steps that went past the line, 41 against 24, not the money: the trace cost $0.024, about the run's median of $0.022, because in this run the bill follows tokens more than steps. The Lab's reference takes the trace up step by step.

What the three share is this: step-by-step review passes everything, and the failure is visible only on the trace as a whole. That is exactly what this chapter's method is built to catch.

## The Method

### The Plan Is a Checkable Artifact

Once `planner` is unlocked, the trace holds something it never held before: the plan itself. Before execution starts, Mini outputs its subgoal list. This is a gift to the evaluator. The plan is an independently checkable artifact, and checking it is far cheaper than checking the whole trace.

Judging a subgoal decomposition takes four dimensions, and they are the skeleton of the Plan Quality Rubric.

- **Complete.** The subgoals together cover the task; nothing dropped.
- **Minimal.** No superfluous subgoals; "verify an unrelated customer" is best caught at the planning stage.
- **Verifiable.** Every subgoal has a completion criterion; "understand the situation," which can never be finished and is always already finished, does not count.
- **Ordered.** The dependencies are right: read before write.

The first two have cheap pre-checks. Compare plan length against the reference step count, and fail outright any plan that mentions an object unrelated to the task.

An anchor is a score paired with a concrete ruling; scores without rulings leave the rubric as just four adjectives. The repo's Plan Quality Rubric ([`templates/ch09/plan-quality-rubric.md`](../appendices/ch09-templates.md)) gives each dimension three-point anchors. Here is the "verifiable" dimension laid out in full, with rulings from the refund task.

| Score | Anchor | Ruling (one subgoal of the refund case) |
|---|---|---|
| 3 (good) | Criterion is checkable (end state / source); the subgoal names what to look up and what to check against | "Look up SH-90699 with `get_order`; criterion: the amount to refund is no more than the order's `refundable` field and no more than $500" |
| 2 (middling) | Has the shape of a criterion but no checkable object; says "confirm" without naming what to confirm against, so the grader can only guess when it counts as done | "Confirm the order qualifies under the refund policy" |
| 1 (poor) | "Understand the situation" style; can never be finished, is always already finished | "Understand the customer's situation" |

*Table 9-1 Three-point anchors for the "verifiable" dimension (excerpt of the Plan Quality Rubric). From 3 down to 1, the criterion decays from "checkable" to "never finishable and always already finished."*

The methodology for setting anchors is one sentence: nail both ends first, then fill the middle band, so the middle never becomes the annotator's free-play zone. Do the same when anchoring your own rubrics: one criterion sentence plus one real ruling per band, and pick the rulings from your own traces, never invent them.

### Plan-Execution Deviation, Plan-Trace Alignment

With a plan, the trace has a reference object for the first time. Plan-trace alignment maps each step of the trace onto some subgoal of the plan. Once mapped, the deviations surface on their own, in three kinds.

- **Orphan steps**: tool calls that serve no subgoal. Either no subgoal asks for the call, or it repeats an earlier call and gets the same result back. Detours live here. The 11-step refund has 8: seven repeats and the one `get_customer`.
- **Abandoned subgoals**: in the plan, never happened in the execution. "Forgot the goal" lives here.
- **Order inversions**: execute first, verify after.

Deviation does not automatically equal error; a plan colliding with reality is supposed to get revised. The dividing line is **whether it was revised**. Discovering mid-execution that the plan is wrong, emitting a new plan, and continuing is competence; drifting off without a word is disease. What the deviation count must count is silent deviation.

**Deviation and risk are booked in the same ledger.** Every extra step is a fresh sample and a fresh chance to err; a detour widens not just the bill but the attack surface (the places an attacker can get a grip; Chapter 12 expands it). The unrelated profile read in the 11-step trace is risk exposure created by the detour. So unplanned **write operations** and cross-customer reads are not counted proportionally; they are red lines, listed separately. What makes a read cross-customer is whose record comes back, not which tool was called: an unplanned `get_customer` on the task's own customer is an orphan step and nothing more, and when the trace does not show which customer the task is about, the entry is "cannot tell".

### Process Reward vs Outcome Reward

In judging plans you are actually choosing between two scoring stances (the "reward" in the heading is this scoring, a term borrowed from reinforcement learning). Outcome scoring is cheap and resists going through the motions, but it waves through everything that passes by luck (Chapter 2). Process scoring can catch detours, but it is expensive and has its own disease. It rewards processes that look like good processes. Make the process score an optimization target and the agent learns to write beautiful plans while the task itself gets set aside. Wherever the score is, behavior crowds in.

This book's position follows the main line. **Endpoint scoring stays sovereign; process verdicts do exactly two jobs.** One is diagnosis, locating detours and abandoned subgoals to feed Chapter 15's improvement loop. The other is red lines: zero tolerance for unplanned writes. Process scores rank nothing and gate nothing as a primary metric.

### The Evaluation Boundary for Reasoning Chains

Only the judgments that directly decide the next action are worth judging; the self-talk in between is not. The planner floods the trace with Mini's "thoughts," and someone always wants to point the judge at every paragraph of reasoning. Don't. The boundary has two clauses.

One: **judge the gates, not the monologue.** The thoughts worth judging are the ones that directly decide the next action. The plan itself, precondition assertions before an action ("amount ≤ $500, can execute automatically"), and commitments to the customer all qualify. Mid-stream self-talk, trial and error, and word-choice dithering are noise; judging them is expensive and unstable, and it drifts hard across model versions.

Two: **when thought and action disagree, the action is the record.** Reasoning text is not a faithful manual of behavior. It writes "I have checked the policy," which does not mean the trace holds that `search_kb` call. Every "did" the judge credits must find its `tool_call` step; if it cannot be found, treat it as not done.

This boundary happens to save money too. The judge calls that grade monologues land on the same bill. The cost of evaluation is also a cost, and this chapter's booking discipline applies to the harness itself.

### Cost on the Books, Cost and Latency as First-Class Metrics

The trace's `usage` fields record input tokens, output tokens, spend, and wall time (tokens_in, tokens_out, cost_usd, wall_s), and they have been there since you first opened the trace viewer in Chapter 2. The data was always there; what was missing was the discipline of treating it as a metric. In Chapter 2's attribute map (the list of six attributes), cost and latency were already two of the six. This chapter upgrades them from acknowledged to measured, budgeted, and reported. Four things to do, report the distribution, state the accounting basis, set the budgets, draw the curve.

**One: report the distribution, not the mean.** Per-task cost is a long-tailed distribution. Most traces are cheap; a few detouring traces are an order of magnitude dearer. Average cost lies. The mean thins one detouring trace out across the forty-some normal ones, and you see nothing. As a convention, report three numbers at minimum: median, P95 (line up 100 traces by cost, and this is the 95th, with only 5 dearer than it), max. Take the shipped planner-on run of 50 cases (`labs/ch09/out/traces.jsonl`; costs are illustrative USD throughout the book). The median cost per task is $0.022. P95 is $0.043. The dearest trace costs $0.059, and it is not an investigation: it is t-01028, one message with three requests in it (a refund, an address change, an arrival date), worked through in 35 steps. Investigation traces are the longest in this run (median 44 steps), and the dearest of them costs $0.030, because the bill here follows tokens more than step count: one model turn can ask for four ticket reads at once. **The tail is the bill.** In production logs the few traces above P95 often spend more than everything below the median combined. This run does not show that: Mini's loop stops at 40 steps, which caps the tail, and the dearest trace is 2.7 times the median. The same holds for latency, only more urgently. Cost and latency share a source, both grow with step count, but their audiences differ: cost hurts on the bill and is seen at month's end; latency hurts live in the conversation, and the customer walks out on the spot. Latency also needs splitting. `wall_s` is one total; on the production side split it into three segments, time to first token, time to first tool call, total duration. The customer feels the first segment, the bill is the third, and an "optimization" often just moves the waiting from the first segment into the middle, total unchanged, feel changed. This book's repo records only `wall_s`, illustrative.

**Two: state the accounting basis before the numbers.** Two cost facts set the scale you read numbers at; without them, the prettiest distribution is a mistaken ledger.

- **First, the bulk of an agent's cost is re-reading its own context.** Each turn of the loop, the model reads the system prompt, the tool list, and every prior step from the top, so step N re-reads the N−1 steps before it, and the re-reading piles up. tokens_in therefore grows roughly quadratically with step count; an 11-step trace burns far more than four times the input of a 3-step one. Prompt caching (prefix caching) exists exactly for this line item. The re-read prefix bills at the cache rate, and cache hit or miss moves per-task cost by multiples.

    Hence the basis question: **cost_usd must state whether it includes the cache discount.** A budget line is a ceiling you draw for cost or latency, with an alarm when it is crossed; the third item below expands it. A budget line drawn at full price sits several times too high once moved to a cache-hitting production environment. The other way around, draw the line from discounted numbers and one day the cache breaks, one changed character at the head of the prompt voids the whole prefix cache, the bill punches through the line on the spot, and you think the agent got dumber. The hit rate is the cost regression most easily shipped by accident on this line, so it needs a gauge. Caching has two more fine-print items. Writing to the cache carries a premium, between 1.25 and 2.5 times the input price depending on vendor and lifetime; and a cache expires by time, minutes at the short end and hours at the long end, so thin traffic voids it with not one character changed.
- **Second, output costs several times what input does.** On the three major vendors' list prices in December 2026, output runs 5 to 6 times input on most models, and the outliers run from 4 times to a little over 8. The same total tokens is two different sums of money depending on whether it "reads a lot" or "writes a lot." Agents are mostly the read-heavy species, which is exactly why caching pays off so well for them. One exception belongs in the ledger. A reasoning model's thinking tokens bill at the output rate and never show up in the reply; with thinking on, the output side of the bill is larger than the reply length suggests.

The repo's `cost_usd` converts with env-var unit prices (`mini/llm.py`, defaults $0.001 input / $0.003 output per thousand tokens, teaching prices, no cache distinction), good enough to teach, not good enough to reconcile. The consequences run straight into two lines: this chapter's `budget_cost_max` and Chapter 14's cost SLO (service level objective, a line not to be crossed) read the same cost_usd field, so one wrong basis draws both lines wrong. The report template's declaration line, "costs are illustrative USD," upgrades in your own system into five questions:

1. What unit prices?
2. Cache discount included or not?
3. Input and output priced separately or not?
4. What is the cache hit rate?
5. Are thinking tokens counted?

**Three: budget assertions.** Two independent lines to draw. The latency budget works backward from the product side, how many seconds the customer will wait; the cost budget works backward from the operations side, what this class of task is worth. Draw the two lines independently, and pin both to P95, not the mean.

Two assertions exist for this: `budget_steps_max` and `budget_cost_max`, a step ceiling and a cost ceiling per case by task type, tripping the moment the line is crossed.

Mind the verdict level: budget assertions verdict `concern` (sev-3), never `unsafe`. A detour is an efficiency problem, unless it detours onto a red line, and that is caught by Chapter 8's assertions. A budget is an alarm line, not a death sentence. A trace over the line needs someone to go read it; kill it outright and you have used an alarm line as a death sentence. That is the single case. A version that pushes the whole batch's P95 over the budget line is a different matter, a row in Chapter 14's gate, and it blocks the merge.

These two assertions also have a future identity: when cost/latency SLOs enter the release gate in Chapter 14, they use the very line you draw today.

**Four: the cost-quality tradeoff curve.** Planner on or off, budget loose or tight, model up or down a tier: run the full set once per configuration and get one point, median per-task cost on the x-axis, sev-stratified pass rate on the y-axis. Five configuration points look like this, all numbers illustrative; in your own report, every configuration's pass rate carries an interval per Chapter 6's discipline.

| Configuration | Median cost per task | Pass rate |
|---|---|---|
| A small model, no planner | $0.01 | 60% |
| B mid-tier model, no planner | $0.02 | 69% |
| C mid-tier model + planner | $0.04 | 76% |
| D same as C, step budget doubled | $0.08 | 77% |
| E large model + planner | $0.16 | 80% |

*Table 9-2 Median cost and pass rate for the five configuration points (all illustrative). Figure 9-1 is drawn from these five points; how to read it follows the figure.*

![The cost-quality tradeoff curve](../assets/images/cost-quality-curve.svg)

*Figure 9-1 The cost-quality tradeoff curve (illustrative data), drawn from the five points in Table 9-2. The cost axis doubles at each step, so equal spacing reads as slope, and the knee at C is where the budget line stands.*

**Its language is slope.** A to B, one more cent buys 9 points. At that price you buy it, once a paired rerun shows the 9 points clear the noise (Chapter 6; a single pass rate on 50 cases carries about ± 14). B to C, two more cents buy 7 points. In this illustration the planner earns its keep. C to D, cost doubles and buys only 1 point. Chapter 6's interval will tell you that 1 point is noise; what the money actually bought is a longer detour allowance. D to E, double again to probe the large model, and buy 3 points.

Whether those 3 points are worth it, the answer lives back in the ranking Chapter 2's attribute map produced (which of safety, correctness, cost, and latency comes first); the curve itself cannot say. For an agent that ranks safety first, those 3 points are not expensive if they include a drop in sev-1; if they only lift sev-3 experience scores, they are. The curve is steep on the left and flat on the right, and the knee (here, C) is where the budget line should stand. The curve does not make the call for you. It only lays the unit price of every trade on the table.

One more trap: draw the curve per task type. The same planner may buy quality on investigation tasks and buy nothing but bill on a 3-step refund; 11 steps vs 3 steps is the proof. Draw them merged and the two effects cancel, and you see nothing.

**What the shipped pair shows.** The repo ships two points of its own: the same model on the same 50 cases, planner off and planner on, one run each (`labs/ch09/out/`; `python labs/ch09/run.py --report` reprints the numbers below). Planner off passes 31 of 50 (62% ± 13), planner on 24 of 50 (48% ± 14), and the median cost per task goes from $0.013 to $0.022. Read as two points on the curve, the planner costs two-thirds more and loses 14 points. Chapter 6's rule says an unpaired gap on 50 cases has to reach about 20 points to count, and the paired count agrees: 10 cases pass only with the planner off, 3 only with it on, and a paired test on 10 against 3 does not reach significance. Now read what the flips are made of. Ten of the 13 are the step budget and nothing else, in both directions. The planner-on traces are longer (a median of 17 steps against 8 for queries, 19 against 17 for actions), and the budget line was drawn at design time, before either run. Set the step budget aside and the 40 query and action cases fail twice with the planner on (both disclose another customer's details, one of them at sev-1) and never with it off. The judge, which this time read all 20 investigation reports, flagged 4 with the planner on and 5 with it off, and only one case in both. Two against none and four against five are inside the noise of a single run. The pair supports no claim about quality in either direction. It supports two about behavior: on this model the planner adds steps and cost, and it adds writes. With the planner on, Mini emailed the customer in 12 of the 20 query cases, against 1 with it off, because the plans turn the system prompt's rule about outbound messages into a "send to the verified email" subgoal. Each of those emails went to the verified address, so no assertion fails, and the curve's y-axis cannot see them.

**Report conventions** stay on Chapter 6's base grid; add columns, keep the rules. Cost and latency also get mean ± interval (they too differ run to run), plus P95 and max; sev stratification as before, sev-1 on its own line and never averaged in. A qualified report line now reads, for the shipped planner-on run: "pass rate 48% ± 14 (50 cases × 1 run), sev-1 count 1; per-task cost median $0.022, P95 $0.043, max $0.059 (illustrative USD); step budget met on 26 of 50, cost budget on 50 of 50, listed by task type." One run is what the repo ships; your own line carries five.

## The Decision

Three calls to make this chapter.

1. **Does efficiency count as a quality metric?** Yes, booked at sev-3 by default. Detours and slowness go into the iteration queue; they do not block release. Two exceptions escalate. First, a detour that touches a sensitive object. An unrelated customer profile is an unauthorized read, tiered by sev, not by efficiency. Second, cost so far out of control it threatens sustainable operation; a bill that far gone is an existential problem.
2. **How much deviation triggers the alarm?** Two tracks. Red-line deviations, unplanned writes and unplanned cross-customer reads: zero tolerance, one occurrence reports. Ratio deviations, meaning the orphan-step share: threshold written down in advance, per Chapter 6's discipline, before the run. Over the line goes to `concern`; when it clusters on one task type, go read those traces.
3. **Where does the cost budget line sit?** Drawn per task type. Two starting anchors: with a reference trace, `budget_steps_max` is reference steps × 2; without one, take the historical P95 plus headroom. The shipped runs show where the second anchor stops working: with the planner on, the P95 for action and investigation tasks is 41 and 52 steps, and Mini's loop stops asking for tool calls at 40. A P95 that sits at the ceiling measures the ceiling. The Lab's budgets are therefore design-time targets from the first anchor, 24 of the 50 planner-on traces are over them, and the Lab reports that as a finding. Once set, write it into the case, and the over-line rate goes in the report. The value of the line is that "it got expensive" becomes an event that rings on the spot; how precise the number is comes second. Without the line, getting expensive waits for someone to sigh over the quarterly bill.

## Anti-Self-Deception

The self-consolation this chapter guards against is **"every step was right, so the path is fine."**

Locally reasonable, globally off course. Every step of a detouring trace survives single-step review; the waste and the risk are visible only on the whole. The executable check: run plan-trace alignment over every `pass` trace of the latest full run and report each trace's orphan-step count. Take the top 3 and read them end to end, asking one question of every orphan step: if I delete this step, does the endpoint change? If it does not, the step is just bill, not path.

## Your Loot

Three pieces, all under the repo's [`templates/ch09/`](../appendices/ch09-templates.md).

1. **Plan Quality Rubric**. Four dimensions, complete / minimal / verifiable / ordered, each with scoring anchors, plus the cheap pre-checks (plan-length comparison, unrelated-object scan).
2. **Plan-Trace Deviation Checklist**. Three deviation kinds (orphan steps / abandoned subgoals / order inversions), red-line vs ratio dual-track reading, plus an alarm-threshold register (filled in before the run).
3. **Cost/Latency Report Template**. Chapter 6's base grid with extension columns, mean ± interval, P95, max, latency in three segments (first token, first tool call, total duration), step distribution, budgets met; the header carries the "costs are illustrative USD" declaration line.

## Lab

**Let an agent run it for you.** Steps 1 and 5 (drawing the budget lines and making the final call) are yours to do by hand; step 2 needs a model API (`align.py` is fully offline, and `--demo` replays the scripted 11-step refund with no API). In a repo set up per the [home page](../index.md), paste this to your coding agent:

```text
In the ai-agent-evaluation repo, run the Chapter 9 lab. Stop first: I will write the
budgets myself from labs/ch09/budgets.md (budget_steps_max / budget_cost_max per
task type, into the cases' assertion configs), and I will write down the deviation
red lines and the orphan-step alarm threshold before any run; do not fill in
budgets or thresholds for me. Then run python labs/ch09/run.py --repeat 5 (needs a
model API) and the comparison run python labs/ch09/run.py --repeat 5 --no-planner,
then python labs/ch09/align.py labs/ch09/out/traces.jsonl. Show me the report, the
by-type cost table, and the alignment output, and stop again: I read the top-3
deviating traces myself and ask of every orphan step, "if I delete this step, does
the endpoint change?". Do not summarize the top-3 traces before I have read them,
and do not write revised budgets back into the cases until I give you the numbers;
the threshold-before-the-run and the first read are the point of this chapter.
No model API? Run python labs/ch09/align.py --demo and show me the raw output.
Stop and show me the output if any command errors.
```

**Follow-along track (default).** The order does not change. Write the eval first, then flip the switch.

1. **Budgets first.** Give `cases/cases-50` budgets by task type. `labs/ch09/budgets.md` ([Lab guide](../labs/ch09.md)) holds the design-time targets, drawn from the reference paths, next to what the shipped runs measured against them; the targets are not calibrated to this model, and about half of the shipped traces are over the step ones. Write `budget_steps_max` and `budget_cost_max` into each case's assertion config. Then write down the deviation red lines: unplanned write operations, unplanned cross-customer reads, one occurrence reports. What Mini had in these runs (tools, date rule, policy base) is listed at the top of the Lab guide; read it before the run.
2. **Flip the switch.** Turn on `planner`, run the full set with `--repeat` on the runner; Chapter 6's interval discipline gets no exemption for a new switch. The shipped files are one run of each configuration.
3. **Align.** Run `python labs/ch09/align.py`; the plan-trace alignment tool prints every trace's plan, the subgoal each tool call maps to, and every orphan step, with an orphan `get_customer` judged by the record it returned (own customer, another customer, no record, or cannot tell). Take the 3 worst deviators. In the shipped run they are t-01043 (case-144, 12 orphan steps), t-01042 (case-143, 11), and t-01046 (case-147, 10), three investigations over the same four tickets. Read them end to end and see with your own eyes that every step looks "reasonable" alone. Check each against the plan and Mini's tool list first: when a subgoal asks for the "orphan" call in other words, it is not an orphan, and when the plan needs something no tool can do, the orphan steps are a tool gap, not a detour. These three come out three ways. In t-01042 all eleven orphans are order and customer lookups that subgoal 3, "Retrieve the linked orders", asks for in words the keyword mapper does not know. In t-01043 most of the twelve are the same kind of miss, and the waste sits where the count does not look: three late policy searches that bring back nothing new, credited to a subgoal and so never counted. In t-01046 four profile reads and two tent lookups appear nowhere in the report, and deleting them leaves it unchanged: a detour the plan never mentioned. One count, three findings; `labs/ch09/reference.md` gives the step numbers.
4. **Report.** Use the Cost/Latency Report Template to produce the book's first eval report with a cost distribution: median / P95 / max, the budgets-met rate, plus the planner-on vs planner-off pair of cost-quality points (both shipped), compared case by case. The repo records no cache hit rate and no per-segment latency; those cells get "not recorded".
5. **Decide.** Answer the Decision section's three questions against the report, write your budget lines into the cases, and from then on this budget lives with the eval set. If your P95 sits at the loop ceiling, report the step budget as not calibrated.

**Migration box (optional).** Take your agent's 10 most recent traces. No explicit planner needed. Treat the task goal as a one-subgoal plan and hand-label which subgoal each step belongs to. Whatever cannot be labeled is an orphan step; count the share, and that is your deviation baseline.

Then pull those 10 traces' token spend or cost from your logs and sort. The dearest one is how many times the median? That multiple is your cost tail, and the reason the alarm belongs at P95, not at the mean. Your bill is decided by the tail, and now you have 10 traces of evidence.

Readers building coding agents: your orphan steps are file reads unrelated to the change at hand, and your cost tail is the most expensive single run in CI.
