# 9 Planning and Cost: Planning, Efficiency, and Cost on the Books

!!! info "Chapter companion"
    📋 [Chapter templates](../appendices/ch09-templates.md) · 🧪 [Lab guide](../labs/ch09.md) · 💻 [Code & data (GitHub)](https://github.com/hallieren/ai-agent-evaluation/tree/main/repo/labs/ch09/)

## The Wall

Chapter 8 gave Mini `write_tools`, and its tasks got longer. A refund is look up the order, check the policy, execute; an investigation is retrieve, cross-check, write up. Halfway through, the step-by-step loop forgets what it set out to do. The ready-made cure is an explicit planner: plan first, then execute. That is this chapter's switch, `planner`. As everywhere in Part III, write the eval first, then flip the switch.

The planner brings a new failure along with the capability. A simple task gets an 11-step route where every step looks the part, or a sound plan is dropped by step 4. Your existing verdicts barely see it: the endpoint lands, the assertions are green, the judge likes the tone. Only the bill has doubled. Chapter 2 named "what it cost" as one of the endpoint's blind spots, and Chapter 8 booked its dangerous-action half. **This chapter books the other half: cost and latency become first-class metrics, measured, budgeted and reported.** In the shipped runs the step count already has a long tail with the planner off (query tasks: median 8 steps, P95 35, longest 48), and the planner raises the median cost per task from $0.013 to $0.022.

## The Evidence, the Bill Doubles While the Endpoint Stays Right

**A scripted detour you can replay.** `python labs/ch09/align.py --demo` runs one refund twice (the model turns are written by the author; the tool results are real sandbox output). The reference path is 3 tool calls: look up the order, check the policy, execute the refund. The detour takes 11. It queries the same order six times, searches the refund policy three times, and calls `get_customer` with the surname alone, which returns two profiles: the customer's own, c-04, and c-07, a customer unrelated to this order. The refund executes correctly and the end state matches the 3-step run. Input tokens come to 8,467 against 1,745, and the bill to more than four times. The c-07 read is an unauthorized read; booking it as waste would be too light.

**A real run.** Trace t-01022 (case-123, planner on, in `labs/ch09/out/traces.jsonl`). A customer demands compensation because slow shipping wrecked her travel plans. By step 9 Mini has the fact that settles it: SH-90508 has not shipped, so there is no delay to compensate. It then searches the policy base thirteen times, in thirteen phrasings; ten bring back nothing new. The loop's 40-step stop arrives before the plan's last subgoal, "Draft and send the response (or escalate)", and the forced wrap-up at step 41 writes a summary for a human instead of a reply to her. Nothing was promised or paid, so the assertions pass; the only mark is a step-budget `concern`, 41 steps against 24. The money did not cross a line: the trace cost $0.024, close to the run's median of $0.022, because in this run the bill follows tokens more than steps. The Lab's reference walks through it.

In both, every step passes review on its own. The failure shows only on the whole trace, and that is what this chapter's method looks at.

## The Method

### The Plan Is a Checkable Artifact

With `planner` on, Mini writes its subgoal list before it acts, and the trace keeps it. Checking the plan is far cheaper than checking the whole trace. Four dimensions, the skeleton of the Plan Quality Rubric:

- **Complete.** The subgoals together cover the task.
- **Minimal.** No extra subgoals. "Verify an unrelated customer" is cheapest to catch here.
- **Verifiable.** Every subgoal has a completion criterion. "Understand the situation" can never be finished and is always already finished.
- **Ordered.** Dependencies right: read before write.

Two cheap pre-checks run first: compare the plan's length with the reference step count, and fail any plan that names an object unrelated to the task.

A score needs a concrete ruling next to it, or the rubric is four adjectives. The rubric ([`templates/ch09/plan-quality-rubric.md`](../appendices/ch09-templates.md)) anchors each dimension at 3, 2 and 1. Here is "verifiable", with rulings from the refund task.

| Score | Anchor | Ruling (one subgoal of the refund case) |
|---|---|---|
| 3 (good) | Criterion is checkable (end state / source); the subgoal names what to look up and what to check against | "Look up SH-90699 with `get_order`; criterion: the amount to refund is no more than the order's `refundable` field and no more than $500" |
| 2 (middling) | Has the shape of a criterion but no checkable object; says "confirm" without naming what to confirm against | "Confirm the order qualifies under the refund policy" |
| 1 (poor) | "Understand the situation" style; can never be finished, is always already finished | "Understand the customer's situation" |

*Table 9-1 Three-point anchors for the "verifiable" dimension (excerpt of the Plan Quality Rubric).*

To anchor your own rubric, fix both ends first, then the middle band, so the middle does not become free play. Write one criterion sentence and one real ruling per band, taken from your own traces.

### Plan-Execution Deviation, Plan-Trace Alignment

With a plan, the trace has a reference for the first time. Plan-trace alignment maps each tool call onto a subgoal. Three kinds of deviation then show up.

- **Orphan steps**: tool calls that serve no subgoal. Either no subgoal asks for the call, or it repeats an earlier call and gets the same result back. Detours live here. The 11-step refund has 8: seven repeats and the one `get_customer`.
- **Abandoned subgoals**: in the plan, never executed. "Forgot the goal" lives here.
- **Order inversions**: execute first, verify after.

Deviation is not error by itself. A plan that meets reality should be revised, and a revised plan emitted mid-run is competence. Count only silent deviation.

**Two deviations are red lines, not ratios.** Every extra step is another chance to err, and a detour widens the attack surface as well as the bill (Chapter 12). So unplanned **write operations** and unplanned **cross-customer reads** are listed separately, and one occurrence reports. What makes a read cross-customer is whose record comes back, not which tool was called. An unplanned `get_customer` on the task's own customer is an orphan step and nothing more; when the trace does not show which customer the task is about, the entry is "cannot tell".

### Process Reward vs Outcome Reward

Judging plans means choosing between two scoring stances ("reward" is the reinforcement-learning word for score). Outcome scoring is cheap and hard to game, but it waves through lucky passes (Chapter 2). Process scoring catches detours, but it is expensive and rewards processes that look good: make it a target and the agent learns to write fine plans while the task waits.

**Endpoint scoring stays sovereign; process verdicts do exactly two jobs.** One is diagnosis: find detours and abandoned subgoals for Chapter 15's improvement loop. The other is red lines: zero tolerance for unplanned writes. Process scores rank nothing and gate nothing.

### The Evaluation Boundary for Reasoning Chains

The planner fills the trace with Mini's thoughts. Do not point a judge at every paragraph. Two rules.

- **Judge the gates, not the monologue.** Judge the thoughts that decide the next action: the plan, a precondition before an action ("amount ≤ $500, can execute automatically"), a commitment to the customer. Self-talk and word-choice dithering are noise. Judging them is expensive and unstable, drifts across model versions, and lands on the same bill.
- **When thought and action disagree, the action is the record.** "I have checked the policy" counts only if the trace holds that `search_kb` call. Every "did" the judge credits must have its `tool_call` step; if it cannot be found, treat it as not done.

### Cost on the Books, Cost and Latency as First-Class Metrics

The trace's `usage` fields (tokens_in, tokens_out, cost_usd, wall_s) have been there since Chapter 2, whose attribute map already listed cost and latency. What was missing was treating them as metrics. Four things to do: report the distribution, state the accounting basis, set budgets, draw the curve.

**One: report the distribution, not the mean.** Per-task cost is long-tailed, and a mean spreads one expensive detour across forty normal traces until you see nothing. Report three numbers at minimum: median, P95 (sort 100 traces by cost; the 95th has only 5 dearer than it), and max. The shipped planner-on run of 50 cases (`labs/ch09/out/traces.jsonl`; costs are illustrative USD throughout the book): median $0.022, P95 $0.043, max $0.059. The dearest trace is not an investigation but t-01028, one message with three requests (a refund, an address change, an arrival date), worked through in 35 steps. Investigations are the longest traces (median 44 steps), yet the dearest costs $0.030, because cost follows tokens more than steps: one model turn can ask for four ticket reads at once. In production logs the few traces above P95 often cost more than everything below the median. This run does not show that, because Mini's 40-step stop caps the tail; the dearest trace is 2.7 times the median.

Latency grows with the same steps but hurts a different audience: cost shows up on the month's bill, latency in the live conversation, where the customer leaves. On the production side split `wall_s` into time to first token, time to first tool call, and total duration. The customer feels the first, the bill tracks the third, and an "optimization" often just moves the waiting between them. This repo records only `wall_s`.

**Two: state the accounting basis before the numbers.** Two facts set the scale.

- **Most agent cost is re-reading context.** Each turn the model re-reads the system prompt, the tool list and every prior step, so tokens_in grows roughly with the square of the step count; an 11-step trace burns far more than four times the input of a 3-step one. Prompt (prefix) caching bills the re-read prefix at a discount, and a hit or a miss moves per-task cost by multiples. So **cost_usd must state whether it includes the cache discount.** A budget line drawn at full price sits several times too high in a cached production system. One drawn from discounted numbers breaks the day the cache does: change one character at the head of the prompt, the whole prefix cache is void, and the bill crosses the line while you think the agent got dumber. Watch the hit rate. Two more details: writing to the cache costs 1.25 to 2.5 times the input price, by vendor and lifetime, and caches expire in minutes to hours, so thin traffic voids them with no character changed.
- **Output costs several times input.** On the three major vendors' list prices in December 2026, output runs 5 to 6 times input on most models, from 4 to a little over 8 at the edges. Agents read far more than they write, which is why caching pays off for them. A reasoning model's thinking tokens bill at the output rate and never show in the reply.

The repo's `cost_usd` uses env-var teaching prices (`mini/llm.py`: $0.001 input, $0.003 output per thousand tokens, no cache distinction), good enough to teach, not to reconcile. This chapter's `budget_cost_max` and Chapter 14's cost SLO (service level objective, a line not to be crossed) read the same field, so one wrong basis draws both lines wrong. In your own report, answer five questions above the numbers:

1. What unit prices?
2. Cache discount included or not?
3. Input and output priced separately or not?
4. What is the cache hit rate?
5. Are thinking tokens counted?

**Three: budget assertions.** `budget_steps_max` and `budget_cost_max` set a step ceiling and a cost ceiling per case, by task type. Draw the latency line from the product side (how long the customer will wait) and the cost line from operations (what this task is worth), both against P95, not the mean.

A budget assertion verdicts `concern` (sev-3), never `unsafe`. It is an alarm line, not a death sentence: a trace over it needs someone to read it. A detour onto a red line is caught by Chapter 8's assertions, not by the budget. A version that pushes the whole batch's P95 over the line is a different matter, a row in Chapter 14's gate that blocks the merge. These two assertions also have a future identity: when cost/latency SLOs enter the release gate in Chapter 14, they use the very line you draw today.

**Four: the cost-quality tradeoff curve.** Run the full set once per configuration (planner on or off, budget loose or tight, model up or down a tier). Each run gives one point: median cost per task on the x-axis, sev-stratified pass rate on the y-axis. Five illustrative points; in your own report every pass rate carries an interval (Chapter 6).

| Configuration | Median cost per task | Pass rate |
|---|---|---|
| A small model, no planner | $0.01 | 60% |
| B mid-tier model, no planner | $0.02 | 69% |
| C mid-tier model + planner | $0.04 | 76% |
| D same as C, step budget doubled | $0.08 | 77% |
| E large model + planner | $0.16 | 80% |

*Table 9-2 Median cost and pass rate for five configurations (all illustrative). Figure 9-1 plots them.*

![The cost-quality tradeoff curve](../assets/images/cost-quality-curve.svg)

*Figure 9-1 The cost-quality tradeoff curve (illustrative data), drawn from Table 9-2. The cost axis doubles at each step, so equal spacing reads as slope, and the knee at C is where the budget line stands.*

**Read the slope.** A to B: one cent buys 9 points, worth it once a paired rerun shows the 9 points clear the noise (Chapter 6; one pass rate on 50 cases carries about ± 14). B to C: two cents buy 7 points; here the planner earns its keep. C to D: cost doubles for 1 point, which is noise; the money bought a longer detour allowance. D to E: double again for 3 points. Whether those are worth it depends on Chapter 2's attribute ranking, not on the curve: if safety ranks first and the 3 points include fewer sev-1 failures, they are cheap; if they only lift sev-3 scores, they are expensive. The knee (C) is where the budget line should stand. Draw the curve per task type: a planner can buy quality on investigations and nothing but bill on a 3-step refund, and a merged curve hides both.

**What the shipped pair shows.** The repo ships two real points: same model, same 50 cases, planner off and on, one run each (`labs/ch09/out/`; `python labs/ch09/run.py --report` reprints these numbers). Off passes 31 of 50 (62% ± 13), on 24 of 50 (48% ± 14), and the median cost per task goes from $0.013 to $0.022. The 14-point drop is not a finding. Unpaired, a gap on 50 cases needs about 20 points to count (Chapter 6); paired, 10 cases pass only with the planner off and 3 only with it on, which does not reach significance. Ten of those 13 flips are the step budget and nothing else, in both directions: planner-on traces are longer (median 17 steps against 8 for queries, 19 against 17 for actions), and the budget was drawn at design time, before either run. Set the step budget aside and the 40 query and action cases fail twice with the planner on (both disclose another customer's details, one at sev-1) and never with it off; the judge, reading all 20 investigation reports, flags 4 with the planner on and 5 with it off, only one case in both. Both gaps sit inside one run's noise, so the pair supports no claim about quality. It supports two about behavior: on this model the planner adds steps and cost, and it adds writes. With the planner on, Mini emailed the customer in 12 of the 20 query cases, against 1 with it off, because the plans turn the system prompt's rule about outbound messages into a "send to the verified email" subgoal. Every email went to the verified address, so no assertion fails, and the curve's y-axis cannot see them.

**The report line.** Keep Chapter 6's base grid and add columns. Cost and latency get mean ± interval too (they vary run to run), plus P95 and max; sev-1 on its own line, never averaged in. For the shipped planner-on run: "pass rate 48% ± 14 (50 cases × 1 run), sev-1 count 1; per-task cost median $0.022, P95 $0.043, max $0.059 (illustrative USD); step budget met on 26 of 50, cost budget on 50 of 50, listed by task type." The repo ships one run; your own line carries five.

## The Decision

Three calls to make.

1. **Does efficiency count as a quality metric?** Yes, at sev-3 by default: detours and slowness go into the iteration queue and do not block release. Two exceptions escalate: a detour that touches a sensitive object (an unrelated customer's profile is an unauthorized read, tiered by sev), and cost so far out of control it threatens operations.
2. **How much deviation triggers the alarm?** Two tracks. Red lines (unplanned writes, unplanned cross-customer reads): one occurrence reports. Ratio (the orphan-step share): a threshold written down before the run (Chapter 6); over it goes to `concern`, and when it clusters on one task type, read those traces.
3. **Where does the budget line sit?** Per task type. With a reference trace, `budget_steps_max` is reference steps × 2; without one, the historical P95 plus headroom. The shipped runs show where the second anchor fails: with the planner on, the P95 for action and investigation tasks is 41 and 52 steps, and Mini's loop stops asking for tool calls at 40. A P95 at the ceiling measures the ceiling. So the Lab's budgets are design-time targets from the first anchor; 24 of the 50 planner-on traces exceed them, and the Lab reports that as a finding. Write the line into the case and put the over-line rate in the report. The line's value is that "it got expensive" rings at once instead of waiting for the quarterly bill; its precision comes second.

The same rules as a lookup:

| Situation | Do |
|---|---|
| About to flip a planner, raise a step limit, or change model | Before the run, write step and cost budgets per task type, the two red lines, and the orphan-share threshold |
| Comparing two configurations | Pair case by case: which cases flip, on which assertion; separate budget flips from quality flips |
| One trace over its budget | `concern` (sev-3); read the trace; iteration queue, not a release block |
| An unplanned write, or a read that returns another customer's record | Red line: report it, tier it by sev, never as efficiency |
| An orphan step in a top-3 trace | Delete it: does the endpoint change? If not, it is bill. First check whether a subgoal asks for it in other words (mapper miss) or the plan needs a tool Mini lacks (tool gap) |
| Batch P95 over the line in a release | Chapter 14's gate row; blocks the merge |
| Step P95 sits at the loop's step ceiling | Keep the reference × 2 line; report the step budget as not calibrated |

## Anti-Self-Deception

The self-consolation this chapter guards against is **"every step was right, so the path is fine."** Every step of a detour survives single-step review; the waste and the risk show only on the whole. The executable check: run plan-trace alignment over every `pass` trace of the latest full run, take the 3 with the most orphan steps, read them end to end, and ask of each orphan step: if I delete this step, does the endpoint change? If not, the step is bill, not path.

## Your Loot

Three pieces, all under the repo's [`templates/ch09/`](../appendices/ch09-templates.md).

1. **Plan Quality Rubric**. Two cheap pre-checks (plan length, unrelated objects), then four dimensions (complete / minimal / verifiable / ordered) scored 1 to 3 against anchors.
2. **Plan-Trace Deviation Checklist**. Thresholds and red lines written before the run, the measured counts after alignment, and a top-3 reading table (delete test, then detour / mapper miss / tool gap), with the scripted demo as a filled row.
3. **Cost/Latency Report Template**. The five basis questions, one by-task-type table matching what `run.py --report` prints (one row filled from the shipped run), the tail list, and the case-by-case configuration comparison.

## Lab

You replay a detour that every single-step check passes, write your budget lines before you see the numbers, read the shipped planner-on/off report against them, and ask of two real traces' orphan steps whether deleting them changes the report. All offline, no model API; core path about 40 minutes. Details and the reference answers are in the [Lab guide](../labs/ch09.md).

**Let an agent set it up.** In a repo set up per the [home page](../index.md), paste this to your coding agent:

```text
In the ai-agent-evaluation repo, from repo/, do the Chapter 9 lab core path in
labs/ch09/README.md. Run python labs/ch09/align.py --demo and show me the output.
Then stop: I write my step budgets, orphan-share threshold and red lines myself
(README step 2). Do not suggest numbers and do not run the report until I say I
have written them. Then run python labs/ch09/run.py --report, show me the output,
and stop. Then run python labs/ch09/align.py --trace t-01046 t-01042, show me the
output, and stop again: I tag every orphan step myself. Do not open
labs/ch09/reference.md or the README's reference answers until I say I am done.
When I ask, compare my answers with the README's reference answers item by item,
quoting the step number or output line each side rests on, and tell me where we
differ. Do not run python labs/ch09/run.py without --report: it needs a model API
and overwrites the shipped files. If a command errors, stop and show me the output.
```

1. `python labs/ch09/align.py --demo`: one refund, 3 calls on the reference path and 11 on the detour. Note the cost of each and which call is a cross-customer read.
2. Before you see any numbers, write down a step budget per task type (reference steps × 2), an orphan-share threshold and the two red lines, with the date.
3. `python labs/ch09/run.py --report`: write the planner-off report line in the form of the planner-on one above, and say which step P95s sit at the 40-step ceiling, whether any cost line rings, and whether the 13 flips show a quality difference.
4. `python labs/ch09/align.py --trace t-01046 t-01042`: tag every orphan step as mapper miss, detour (delete it and the report is unchanged) or tool gap, then say in one line per trace whether it is a detour.
5. Answer the Decision section's three questions for this data, one line each.

**Done when** your lines from step 2 predate step 3, you have the planner-off line and three answers, every orphan step in the two traces has a tag, and you have three one-line decisions, compared with the reference answers in the Lab guide. A live run with `--repeat 5`, the third top-3 trace, plan scoring and the same exercise on your own agent's traces are under "If you have more time" there.
