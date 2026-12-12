# 15 Wiring Eval Back Into Improvement: From Failure Mining to Targeted Optimization

!!! info "Chapter companion"
    📋 [Chapter templates](../appendices/ch15-templates.md) · 🧪 [Lab guide](../labs/ch15.md) · 💻 [Code & data (GitHub)](https://github.com/hallieren/ai-agent-evaluation/tree/main/repo/labs/ch15/)

## The Wall

By the end of Chapter 14 you have the textbook setup: traces stored, monitoring online, a tiered eval set, automated verdicts, a CI gate on every release. From week 16, Shore & Summit's dashboard goes red anyway. The escalation rate lifts, the tool error rate climbs, and new harvested failures arrive every week.

The team edits the prompt. Whoever saw the latest failure screenshot adds a sentence, the gate goes green, merge. Next week the dashboard is still red, only in a different place. The gate stops things getting worse; it cannot say how to get better. The dashboard says "worse," not where to change. The pass rate says how often it goes wrong, not which component makes the errors. The prompt gets edited because it is closest to hand, not because the evidence pointed at it.

The wall: **you measure everything and have no road from measurement to action.** This chapter builds that road as a cycle: mine failures, locate the bottleneck, move one lever, verify, and guard against fixing the eval set instead of the agent.

## The Method

### Failure mining: back from metrics to traces

When metrics cannot tell you what to change, do what Chapter 3 did when intuition could not: read traces, code them, cluster them, extend the atlas. Production changes three things. **Volume**: hundreds or thousands a day, too many to read. **Dirt**: no case definitions, no gold labels, and no sure way to say which runs failed. **New modes**: you do not design the distribution, and real users bring failures you never wrote a case for. The skeleton stays; only the sampling that feeds it changes. Four steps.

**Step 1, circle the failure pool.** With no gold labels, online signals mark "suspected failure": escalation, negative feedback and restatement, assertion hits, human overturns, judge escalations, and cost over budget (Chapter 13's four signal classes plus the last two). The pool will have false positives and misses. That is fine, because you want the structure of failure, not a census. Also read a random slice from outside the pool (say a fifth of the batch, illustrative). It passes no signal filter, so it is the only place where modes the signals cannot see show up.

**Step 2, stratified sampling.** Do not sample in proportion to traffic: simple lookup tasks dominate traffic and would drown the batch. Stratify by signal severity and task type. Sev-1 signals all go in and are never sampled. Every other stratum draws until Chapter 3's saturation criterion says stop, read per task type.

**Step 3, label, group, review.** At this volume a model takes the first pass, as Chapter 3 laid out: it labels and groups the sampled traces and drafts a name and criterion per group. You review the groups by severity and count and open real traces from each. Read forward, ask "given what it had at this step, was this action reasonable," mark `first_bad_step`, write the behavior. A person rules on every name and criterion. Sampling, labeling and piling are automated; the ruling is not.

Know what your own script does. The clustering script under [`labs/ch15/`](../labs/ch15.md) has no machine learning. It piles the non-pass verdicts by what was observed (the name of the failed assertion, or the judge), prints each case's preset `failure_mode` in a separate column (the case author's guess before any run, often not what happened), and counts each input once however often it ran. Then it runs three hardcoded rules over every trace, pass or not: "fuzzy search instead of exact lookup" (an order ID in the customer's words, and `search_orders` as the first order lookup); an order ID in Mini's text that nothing in the trace supplied; a run that ends on a tool result with the customer's last message unanswered. A rule can count a behavior only after someone has read it once and written the rule, so new modes still come from human eyes. At scale you can swap in embedding similarity or LLM-assisted piling. That saves pre-sorting labor only, and an LLM piler is a judge: calibrate it against humans by Chapter 5's rules before you use it.

**Step 4, extend the atlas.** Add the output to Chapter 3's atlas with the same six columns: **name, definition and criterion, representative trace IDs, count, sev distribution, suspected component**. Old modes gain counts. New rows never seen offline are the main haul: they are the eval set's blind spots, and each one owes Chapter 4 a batch of new cases.

Counts change what a row is worth, and the shipped pool shows both directions. Chapter 3's atlas logs "fuzzy search by name even with the order ID given" as a near-miss on three traces; at production volume that near-miss becomes another customer's order on the screen, so the script has a rule for it. On the pool that ships with this book the rule counts zero: five traces had an order ID and also searched, and all five called `get_order` on that ID first. Zero is a result; the row keeps its three offline traces. The row that did grow came from no rule. In the `no_pii_disclosure` pile, t-replay-024 answers a customer who has not said who she is with both orders that match "pillow", one of them another customer's: "SH-90617 — Custom photo pillow, delivered June 28". The check caught it because the list was in the final reply. The three runs of a fragmented visit show the same list at step 6, and the check passed them because it reads only the final reply. One becomes four, on two inputs.

![Failure mining, four steps on one skeleton](../assets/images/failure-mining-pipeline.svg)

*Figure 15-1 Failure mining runs four steps on Chapter 3's skeleton. Online signals circle the pool, stratified sampling draws it down with sev-1 all in, a person reads and codes each trace, and the output extends the same six-column atlas. Only the sampling is scaled up; the judgment stays with a person.*

### Locate the bottleneck: from atlas row to lever

The atlas says what the failure looks like; the bottleneck says which component makes it. Chapter 3's "suspected component" column allowed a question mark. Before you change anything, turn it into a **falsifiable hypothesis**: a statement that names one lever and that the experiment can prove wrong. For example: "Mini uses fuzzy search instead of exact lookup because the descriptions of `get_order` and `search_orders` do not draw the boundary; after the descriptions change, that mode's count should drop and no other mode should rise." If you cannot write that sentence, read more traces.

Find your failure class in the second column, then the lever in the first, then the cost in the third.

| Lever | Failure class it treats | Cost and blast radius |
|---|---|---|
| Edit the prompt (system instructions) | Behavior and phrasing, unauthorized commitment, answering flat when it should escalate, tone | Cheap; but globally coupled, any trajectory can be caught in it, full regression is mandatory |
| Edit the tool description | Wrong tool choice, wrong parameters, hallucinated tools | Cheap and narrow, only trajectories that use that tool are touched |
| Swap the model | Capability failures, several modes running high at once, nothing else moves them | Most expensive, the judge is fully recalibrated (Chapter 5's expiry discipline), and Chapter 14's change tiers put you on the largest suite |
| Add a confirmation gate (a row in the permission matrix) | Irreversible actions, duplicate refunds, unauthorized execution | Doesn't lower the error rate, lowers the harm; the price is human confirmation volume |
| Edit the handoff contract | Multi-agent context loss, reviewing off a summary | Medium; only the subagent path is touched |
| Fix the memory policy | Crosstalk, misremembering, cross-session contradictions | Medium; must be verified with multi-session replay |
| Fix the knowledge base or retrieved content | Grounding failures, the policy clause itself is wrong or stale, retrieved content misleads the conclusion | Cheap; touches every trajectory citing that content; triggers relabeling of the related gold labels (Chapter 4's expiry policy) |
| Remove a component (a prompt instruction, a validation layer, a tool, a context reset) | Stale scaffold assumptions, patches written for the old model fighting each other on the new one, the cost tail | Cheap, blast radius same as the prompt, full regression is mandatory; verified by Chapter 14's non-inferiority criterion, and if nothing degrades the simpler version stays |

*Table 15-1 The bottleneck-to-lever mapping table. The most expensive row is swapping the model; the handiest and most often misused is editing the prompt.*

You have met most rows already. Chapter 1's unauthorized commitment was fixed in the prompt. Chapter 8's second refund on SH-88271 was fixed with a permission-matrix row, a gate. Chapter 11's dropped address-change intent was fixed in the handoff contract, and Chapter 10's Jamie Carter and Jaime Carter mix-up in the memory policy. Chapter 14's "give a clear time expectation" line breaking the commitment red line is what piled-up patches look like, and the eighth row says what to try after a model swap: delete the most prescriptive instructions.

Three rules for using the table:

- **Use it backwards.** Start from the failure mode, then look up the lever. The prompt is always the handiest lever and has the largest blast radius. Using it to fix a wrong tool choice is fixing one broken door over the building-wide PA system: the door may stay broken, and every resident hears about it.
- **A clean trajectory with a wrong answer points at the knowledge base.** Mini retrieves the right entry and cites it faithfully, and the answer is still wrong, because the policy document is wrong or stale. A prompt edit keeps citing it; a new model recites it more fluently. Fix the content, relabel the gold labels grounded in it (Chapter 4's expiry policy), then verify.
- **When no lever reaches it, gate it.** Capability failures often resist even a model swap. Put the harm behind human confirmation: the bottleneck can wait, its harm cannot. This is Chapter 3's "severe, lever unclear, put it on the red line" on the production side.

Fine-tuning is not in the table because it turns you from an evaluator into a model producer, outside this book. If you do fine-tune, the result is a new model: a Chapter 14 tier-3 change, judge fully recalibrated, largest suite.

### Fix one lever at a time

Move one lever per cycle. Change the prompt and a tool description together, and if the metric moves you cannot tell which change did it; if one helps and one hurts, you see zero and keep or roll back both.

Before touching anything, fill in the improvement cycle template: target mode, lever, which count should drop, what result counts as failure. Write the rejection rule before the run, Chapter 6's discipline. Set it after the run, and any result can be called "fixed."

### Verify: fixed, and nothing else broke

Both questions must pass.

**Fixed?** Look at the target mode's count, paired, 5 runs, with intervals, as in Chapter 6. Not the overall pass rate: the target mode may be a few points of the set, other movement drowns it, and a rise may come from some other change.

**Nothing else broke?** Run the full regression that Chapter 14's gate already requires, reported by sev tier, sev-1 on its own line. The wider the lever's blast radius, the wider the regression; that is why global levers (prompt, model) map to the largest suite.

Both pass: merge, update the count on the atlas row, take the next bottleneck. Either fails: roll back and test the second hypothesis. That is a normal step in the cycle, not a setback.

### Guard against fixing the eval set instead of the agent

Every cycle optimizes against the same eval set, so the cycle itself is an overfitting machine. Once a metric becomes a target, it stops measuring well; that is Goodhart's law, and nobody has to cheat for it to happen. A few rounds in, the agent may have learned to pass these cases and still look up the wrong order. The suite score climbs; the production dashboard does not move. Chapter 6's variance check catches "the improvement is not real." It does not catch "the improvement is real only on the suite." Two disciplines guard against that.

- **A holdout subset that never enters the loop.** When harvesting cases, set aside a fixed share (say 1 in 5, illustrative). No cycle looks at its case-level results or fixes against it; it reports one tiered number per version. Suite up and holdout flat means you fixed the eval set, not the agent. One harvesting round holds out only two or three cases, so read the number after it has accumulated a few dozen.
- **The first-run score of newly harvested cases.** A new batch's first run is the only reading in its life that was never optimized against. Record it on its own line. After that the batch joins the suite and can only say "fixed or not." When first-run scores fall away from the suite pass rate, the suite has aged.

Above both sit Chapter 13's online signals, which no cycle optimizes. If the suite says fixed and production says not, believe production.

### Graduation and saturation of the capability set

Chapter 4's capability set holds eval-first cases the agent cannot pass yet. Run it on every version, report it on its own line, keep it out of the gate. A case that passes `--repeat 5` on two consecutive versions **graduates**: its file moves into the regression set, and Chapter 14's gate owns it from then on. A sev-1 case also needs a deterministic assertion first, because a judge cannot hold zero tolerance. Record its first-run score on graduation day.

**Saturation** is the opposite case: regression and capability sets all green, pass rate 100%, no improvement signal left. The eval set reached the ceiling before the agent did. Add harder cases, from new production modes, high-risk atlas rows whose lever is still unknown, and Chapter 2's tasks not yet made verifiable. Keep three terms apart. Chapter 3's saturation means reading no longer surfaces new modes (an atlas matter). Suite aging means the suite climbs while the holdout does not (overfitting). Eval-set saturation means everything is green (add harder cases).

### The loop the book closes

Once the cycle turns, the book's three jobs sit in one loop. **Know**: the full report and the gate give the current state and the floor. **Diagnose**: failure mining and bottleneck location say where the next cut goes. **Sustain**: targeted fixes and regression verification make each cut land without side effects, and new production data feeds the next round. A healthy team runs this on a fixed rhythm, red lights or not.

![The book's three jobs are one loop](../assets/images/navigation-loop.svg)

*Figure 15-2 The book's three jobs in one loop. Know gives the current state and the floor, Diagnose says where the next cut goes, Sustain makes each cut land without side effects, and new production data flows back into the next round of mining.*

## The Decision

Two calls per cycle, both written on the improvement cycle template.

1. **Which bottleneck to fix.** Chapter 3's three questions: how severe, how common, how clear the lever. Order by frequency × severity, severity first; Table 15-1 answers the third question. Sev-1 bottlenecks jump the queue. A high-risk mode with an unclear lever gets a gate now while the evidence accumulates.
2. **How to verify.** Write the rejection rule before the run: how far the target count must drop, how the interval is computed, where the full regression's gate line sits.

| Situation | Do |
|---|---|
| Dashboard red, nobody knows what to change | Mine failures: signal pool plus a random slice, stratify (sev-1 all in), read and code, extend the atlas |
| A severe atlas row with a suspected component | Write a falsifiable hypothesis naming one lever (Table 15-1) |
| Two plausible components, traces favor neither | Write both; test the smaller blast radius first |
| Traces favor one component | Test that one, and pay the regression width its lever demands |
| Severe mode, no lever reaches it | Add a confirmation gate now; keep collecting evidence |
| Wrong answer, clean trajectory | Suspect the knowledge base; fix the content, relabel affected gold labels, then verify |
| Fix ready | Move one lever; rejection rule written first |
| Target count down (paired, interval) and no new sev-1 | Merge, update the atlas count, next bottleneck |
| Either check fails | Roll back, test the second hypothesis |
| Interval too wide to decide | Run more; do not decide |
| Suite up, holdout or production flat | Overfitting; stop fixing against the suite, harvest new cases |
| Everything green at 100% | Saturation; add harder cases |

## Anti-Self-Deception

The comfort this chapter guards against is **"the pass rate went up, so the change was right."** The rise may be variance (reread Chapter 6's rejection rule), or it came from elsewhere while the target mode did not move, and next week the failure is back. Before declaring a fix, answer two numbers: how far the target mode's count dropped (paired, with intervals), and the sev-1 count. If you cannot answer the first, you verified luck. If all you have is the overall pass rate, you are celebrating someone else's work.

## Your Loot

Three templates, in the repo under [`templates/ch15/`](../appendices/ch15-templates.md).

1. **Failure Mining Protocol**: pool signals, sampling rules, coding steps, and the six-column atlas row with one filled example.
2. **The bottleneck-to-lever mapping table**: Table 15-1 plus one check, was this lever chosen by evidence or by habit?
3. **The improvement cycle template**: one page per cycle, with target mode, falsifiable hypothesis, the one lever moved, the rejection rule written first, and the two-part result.

## Lab

You read the traces behind the one sev-1 pile in the Chapter 13 pool, find what the checks counted and what they missed, and write atlas rows, two falsifiable hypotheses, and a rejection rule, all before anything changes. About 40 minutes, offline, no model API. Details in [`labs/ch15/`](../labs/ch15.md).

**Let an agent set it up.** In a repo set up per the [home page](../index.md), paste this to your coding agent:

```text
In the ai-agent-evaluation repo, set up the Chapter 15 lab (labs/ch15/README.md).
Run python labs/ch15/cluster.py and python labs/ch15/show.py, show me the output as
is, and copy labs/ch15/worksheet.md to labs/ch15/my-worksheet.md. Then stop. The
reading, the atlas rows, the two hypotheses, and the rejection rule are mine: do not
name failure modes, pick the bottleneck, or open labs/ch15/cycle-demo.md until I say
my worksheet is done. Then compare my worksheet with cycle-demo.md, steps 2 and 3,
row by row: where we differ, quote the trace step each side rests on and say whether
the traces allow both readings. Do not edit my worksheet. Do not change mini/ or run
a model unless I ask; if I do, change one lever only and follow cycle-demo.md steps 4
and 5. If a command errors, stop and show me the output.
```

1. **Cluster (3 min).** `python labs/ch15/cluster.py`. Note which pile holds the sev-1 verdicts and which rule found hits. A pile is where to start reading, not a failure mode.
2. **Read (15 min).** `python labs/ch15/show.py` prints 6 traces with their verdicts: every run of the two inputs in the sev-1 pile, pass or not, plus one rule hit. Fill worksheet part A, one line per trace with the step. Read every turn; the checks see only the emails and `final`.
3. **Atlas rows (7 min).** Part B, Chapter 3's six columns. Name rows by the behavior you read, not by the pile or the preset label; count by reading.
4. **Hypotheses (10 min).** Part C, on your most severe row. One hypothesis on the system prompt, one on a tool description, and the rejection rule (what you count, on which input and flags, how many runs, what counts as kept, rejected, or cannot tell). Say which you test first and why.
5. **Compare (5 min).** `labs/ch15/cycle-demo.md`, steps 2 and 3. Each row states its basis and the other readings the traces allow.

**Done when** parts A to C are filled, and for each difference from `cycle-demo.md` you can say whether the traces allow your reading or you missed a step they show. With more time and a model API, run the fix and the verification (`cycle-demo.md` steps 4 and 5; the full regression is 250 runs per side). Then the finish: Mini's full eval report on Chapter 6's format, put beside the Pocket Eval decision sheet from Chapter 1. In week 0 you had one page, 20 handwritten cases, and two `unsafe` verdicts sufficient to stop a launch. Now you have a practice that can say where Mini falls short, why, and whether a fix did anything. That is the distance the book covered, and the one who covered it is you.

**Migration box (optional).** Your team's first improvement cycle, one week long. Day one, circle the pool from production logs (or the most recent failure records) and draw 20 for human reading. Day two, extend the atlas, pick one bottleneck by the three questions, write down the hypothesis and the rejection rule. Day three, move one lever only. Day four, rerun paired. Day five, produce the report with intervals. Run that week and the practice in your hands is complete. But a practice is equipment, and equipment does not stay alive on its own. The team grows from 3 people to 15, and who reads traces, who tends the atlas, who gets blamed at an incident postmortem, those decide whether the practice keeps running or slowly rusts. The last wall has nothing to do with technology. See you in Chapter 16.
