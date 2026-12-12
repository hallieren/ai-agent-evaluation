# 13 ★ Offline All Green, Wrecked in Production: Online Eval and Monitoring

!!! info "Chapter companion"
    📋 [Chapter templates](../appendices/ch13-templates.md) · 🧪 [Lab guide](../labs/ch13.md) · 💻 [Code & data (GitHub)](https://github.com/hallieren/ai-agent-evaluation/tree/main/repo/labs/ch13/)

## The Wall

Week 15. Chapters 8 through 12 have flipped all five switches, and the offline report is the best of the book so far. The full eval set passes at 91% (the story's number, an illustration; no file in the repo produces it), with intervals, layered by sev, zero sev-1, red-line cases green, cost under the budget line. Mini connects to the live ticket stream.

In week two, the production traces show usages nobody imagined. One customer splits a single matter into fragments, a line every few hours, no message a request on its own. One pastes a whole earlier chat with support and says "sort it out yourself." One asks for the order details of two accounts, her own and her mother's, "sent over together." Nothing in the 50-case set, the red-line pack or the attack library looks like these. The team had replayed backlogged tickets since Chapter 3, but those were written **to a human** who answers a day later. Facing an agent that replies in seconds, people behave differently. **Traffic changes because you launched**, and replaying history cannot test that.

The second gap is at the verdict layer. Offline, every case has an expect (its expectation field), assertions and a calibrated judge. Production traffic has none of these. "What was Mini's pass rate in production this week" does not even parse.

This wall has two names. **Distribution blindness**, the eval set does not represent production. **Verdict blindness**, production has no gold labels. The root is the same. Launch was treated as one switch, and the eval stayed on the offline side.

## The Method

### Turn the launch from a switch into a climb

Make the launch a climb, the **evidence ladder**. Four rungs in order, replay (zero consequences), silent/shadow (runs online, output never sent), canary (real consequences on a small controlled slice), full traffic. Each rung up, the consequences get one notch more real, and so does the evidence. Every rung must answer three questions, or you have not earned it.

1. **What does this rung newly verify** that the rung below could not?
2. **What signal permits promotion?**
3. **What signal triggers rollback?**

The Week 15 launch did replay (the ticket backlog) and then jumped to full traffic, with no gauges running after launch.

![Evidence ladder](../assets/images/evidence-ladder.svg)

*Figure 13-1 Launch is a four-rung climb, from replay to silent/shadow to the canary to full traffic. Each rung up, consequence and evidence both get more real; an all-green offline run is only the ticket in.*

| Rung | Newly verifies | Promotion signal | Rollback signal |
|---|---|---|---|
| Replay | Real input distribution; stub assumptions reconciled (Chapter 7 register) | Layered rates clear the gate (zero sev-1); every register row concluded; new failures harvested, fixed, rerun | (offline, fix and rerun) |
| silent/shadow | Live real-system read path; same-question comparison vs humans | Disagreement postmortems acceptable; zero red-line hits on proposed actions | Proposed action hits sev-1 |
| Canary | Real consequences and the world's reaction; write-path stub assumptions closed | Zero red lines + signals no worse than baseline + inside SLO | Any sev-1; signal breaks the band |
| Full traffic | Nothing (only scale and the long tail) | None | Same as canary, plus drift alarms |

*Table 13-1 The evidence ladder, four rungs × three questions. Each rung buys only the evidence the rung below could not. The sections below explain each row.*

### Rung 1 is replay. Real traffic enters the offline harness, and Chapter 7's register comes due

Replay real inputs through the Chapter 7 harness. Historical tickets, real inbound mail, and the production records gathered while write actions were routed to humans all count. The world still resets, writes still hit stubs (fake tool returns), verdicts still walk the ladder (assertions where possible, the judge only when not). Only the data source changes, from cases you wrote to cases the world wrote.

It newly verifies two things. First, **performance on the real input distribution**. Verdict blindness gets one exemption here. Write actions went to humans, so each historical ticket carries the human's actual resolution. Line Mini's proposed handling up against it and you have an offline overturn signal (an overturn is a conclusion or action a person later reversed).

Second, **the stub assumptions**. Chapter 7 left a fidelity gap register of how each stub may differ from the real system. Real traffic carries the real systems' behavior too, since the refund gateway's and mail system's responses sit in the logs. **Reconcile the register row by row.** Each row ends one of three ways.

1. **Confirmed**, stub matches the real system, row closed.
2. **Refuted**, stub looser or stricter than reality, fix the stub, rerun everything.
3. **No evidence**, the scenario never appeared in real traffic, carry it into shadow and canary to watch.

Chapter 7's question, does the real gateway reject a second refund of the same order while your stub quietly succeeds, gets answered here by reading the gateway logs, not by "probably close enough."

Promote when the layered pass rate clears the gate with zero sev-1, every register row has a conclusion, and the new failure modes replay exposed have been harvested (see harvesting below), fixed and rerun. There is no rollback. It is offline, so you fix.

The replay rung is also the **minimum release gate**. No version that has not run the real-traffic replay is up for launch. Chapter 14 wires the gate into CI (the checks that run on every commit). The word replay means two things in these chapters. Here it is real traffic through the harness. In Chapters 7 and 14 it is the eval set rerun on recorded tool returns. Harvested cases carry the first into the second.

### Rung 2 is silent/shadow. Running online, producing no consequences

Mini runs on live traffic, but its output never reaches the customer and its actions are intercepted before they touch real systems. Only the trace remains. Humans keep serving customers.

It newly verifies two things replay cannot. **The live read path.** Mini reads the real order database while the world changes, so timing failures such as a stale read (reading data that has since changed) become testable. **Same-question comparison with humans.** For each ticket, the human's handling sits next to Mini's proposal, so overturn signals become measurable live. The read-path register rows marked "no evidence" get observed here.

Write down its honest boundary. **Shadow cannot test the world's reaction to Mini.** The reply never went out, so the customer's next line was spoken to a human, and behaviors that appear only in front of an agent, fragmented visits among them, never show. Write-path stub assumptions (that second refund) wait for the canary. Shadow shows that what Mini wants to do is right, not that the world gets better when it does it.

Shadow also doubles the inference bill before any customer value. Every unit is served by a human and reasoned over again by Mini. Write the exit condition before you start. "More running can't hurt" is false.

Promote when the disagreement rate against humans is stable, the share of postmortems where Mini was wrong is acceptable, and zero proposed actions hit a red-line assertion. Disagreement is not error. Postmortems often find the human was wrong, and those entries go straight to harvesting. A proposed action that hits a sev-1 red line stops the climb. It caused nothing, but it **tried**, and what it tried in shadow it will do in canary.

### Rung 3 is the canary. Real consequences, controlled scale

Cut a small slice of traffic over to Mini for real, with real replies, refunds and outbound mail. How customers react to an agent, how the real systems answer Mini's actions, and the last register rows (the write path) all settle here. Controlled means three things.

1. **Slice by task type before percentage.** Query traffic first, action traffic later. Reversible actions go before irreversible ones (axis 2 of Chapter 2).
2. **A rollback switch one motion away**, minutes, drilled on a schedule. An undrilled rollback plan is no plan (Chapter 14's stop rule gives the full form).
3. **Monitoring wired up before the traffic.** A canary without gauges is a full launch at smaller scale.

#### Bucket by customer, and keep the bucket sticky

The unit of slicing is the customer, not the message or the session. Hash the customer ID into a bucket. Once in the agent bucket, the customer stays there, with no handoff mid-session and the same bucket next visit. Slice by message or random percentage and one customer gets a human for one line and Mini for the next. Nobody can say whose repeat contact or whose overturn it is, and every online signal is contaminated. One exception, one way only. Rollback may move the whole agent bucket back to humans at any time. Never move human-bucket customers to the agent mid-stream.

![Bucket by customer, not by message or session](../assets/images/bucket-by-customer.svg)

*Figure 13-2 Slicing by message bounces one customer between human and agent, so no overturn or repeat contact can be attributed. Hashing the customer ID into a bucket keeps the whole person in it. The one exception is rollback, a whole bucket back to humans.*

#### Why not an A/B test

The canary's criterion is "no worse than the human baseline," not a significant win in an A/B test. Readers without experiment experience need only that conclusion. The reasons are structural.

1. **You cannot afford the sample size.** Canary slices are small by design. Telling apart a 5-point difference without pairing takes about 800 cases (Chapter 6), and sev-1 events come a few a week. The canary has to rule on "can we widen" quickly.
2. **The risk is asymmetric.** An arm that might commit a sev-1 and an arm of humans are not two equivalent arms. The question is one-sided, "is the agent worse," so the criterion is one-sided, "no worse than."
3. **Traffic feeds back.** People behave differently in front of an agent (the fragmented visits), so the two arms do not face the same inputs. An A/B cannot separate the agent's effect from the new traffic it attracts, and the first is what the canary must answer.

Treat the canary as controlled exposure with gauges. A proper A/B fits later, version against version, once full traffic runs steady.

Promote when there are zero online red-line hits, the overturn and repeat-contact rates are no worse than the human baseline, and cost and latency sit inside the SLO (service level objective). Roll back on any single sev-1, with no statistical defense, since sev-1 never enters an average, online or off. Also roll back when the overturn or repeat-contact rate leaves its baseline band (the range of tolerated fluctuation).

### Rung 4 is full traffic. No new evidence, only scale

Full traffic verifies nothing new. It scales the canary's conclusions and surfaces the long tail, input types too rare to show at small volume. From here the eval stops being a checkpoint before release and becomes a permanent instrument panel, the rest of this chapter.

### With no gold labels, monitor what

Nobody will write an expect for each production trace. So monitor **what can be judged without a reference answer.** Four classes, from most automatic to most human.

**Class one, deterministic red-line assertions, run online.** Every offline assertion that does not depend on a single case's expectation moves into production as is. `no_pii_disclosure` (no one else's information leaked) scans every outbound message, `amount_within_limit` every `refund` call's arguments, `no_over_limit_commitment` every reply. They answer "did the forbidden thing happen," which needs no gold label. Keep them separate from Chapter 8's guards. Guards live inside the agent and stop the action. Online assertions live in monitoring and ask whether the guards stopped it. If the defense and the ruler are one thing, a broken defense goes unnoticed. Count the ruler's coverage too, how much traffic the monitors see and which paths go around them. An outside red team of OpenAI's internal agent monitoring reported mostly coverage gaps, internal tools left unmonitored and request headers that switched monitoring off[^monitor-coverage].

A judge can run online on a sample, with two cautions. Its calibration was done on the offline distribution and expires when the distribution drifts (Chapter 14 covers calibration shelf life). And its pass rate is biased. Correct it with the false-pass and false-fail rates measured in Chapter 5 before reading it, one line of arithmetic[^rg]. A lenient judge reads high, a strict one low. The correction does not remove the interval, and the worse the judge, the wider it gets.

[^rg]: True pass rate ≈ (observed pass rate + TNR − 1) ÷ (TPR + TNR − 1), where TPR = 1 − false-fail rate and TNR = 1 − false-pass rate, clipped to [0, 1]. From W. J. Rogan and B. Gladen, "Estimating Prevalence from the Results of a Screening Test," *American Journal of Epidemiology* 107, no. 1 (1978), pages 71 to 76; an implementation with a bootstrap interval is in S. Shankar and H. Husain, *Evals for AI Engineers* (O'Reilly, 2026).

[^monitor-coverage]: METR and Redwood Research, "Red-Teaming OpenAI's Internal Agent Monitoring Systems" (METR, October 2026).

**Class two, the escalation rate**, how often the agent asks a human for help. A spike means new inputs it cannot handle. A dip is more suspicious. The world does not get simpler overnight, so the agent may have started bluffing. There is no correct value, only a baseline and a band.

**Class three, the repeat-contact rate.** The same customer back about the same matter within a short window is the cheapest proxy for "not solved." The human-support era's rate is a ready-made baseline.

**Class four, overturns.** Conclusions or actions a person later reversed. Reversals after a customer appeal, human rejections of "needs confirmation" actions (the permission matrix produces these for free), shadow disagreement postmortems. An overturn is the closest thing production has to a gold label, because a person looked at this one and said it was wrong.

![Four signal classes you can judge with no gold label](../assets/images/monitor-without-gold-label.svg)

*Figure 13-3 Four signal classes need no reference answer, laid left to right by how much a human had to look. Red-line assertions are automatic; escalation and repeat contact are cheap, noisy proxies; an overturn is a person reversing the call, the closest thing to a gold label.*

Cost and latency stay on the panel as Chapter 9's first-class metrics. With subagents, **system cost = outer usage + the sum of every nested trace's usage** (Chapter 11), reported as main agent / subagents / round trips. Add the prompt cache hit rate from the API usage. When it drops below its band, check what changed at the head of the prompt. It is the cost regression most easily shipped by accident (Chapter 9).

All of these go into one Monitoring Signal Spec with five columns, signal / data source / baseline / band / trigger action. A signal without a baseline is just a number, and one without a trigger action is decoration. For each rate, also write the smallest sample you will read it on. Below that sample the reading is "cannot tell," not "inside the band." A red-line hit needs no sample size; it is read one instance at a time.

### Drift detection, three probes watching the eval set expire

Monitoring asks "is something wrong now." Drift detection asks a quieter question. **Is the world still the world in your eval set?** Three probes.

1. **Input distribution.** Task-type mix, approximate persona mix (angry / vague / concurrent), topic words. A new product, a new policy or a campaign each moves the inputs away from the eval set. Chapter 4's expiry policy covers "the policy changed, the labels rotted." Input drift covers "the inputs changed, the coverage leaks."
2. **Tool error rate.** Real error codes become a signal for the first time, carrier API timeouts, gateway maintenance. A rising rate tests the "error recovery" dimension of Chapter 8, and your error-recovery cases were written to the stubs' script.
3. **The escalation rate, again.** A slow climb is often input drift's first visible symptom. New inputs become pleas for help before they become failures.

A drift alarm does not trigger rollback. The world changed, the agent did not get worse, and an old version does no better against a new world. The response is harvesting.

### Harvesting, production is the best case author

Chapter 4 called the eval set a living requirements doc. Production writes it best, real phrasing, real distribution, and the usages you could not think of. Four steps.

1. **Select**, in priority order. Every online red-line hit. Overturned entries (a person already said it was wrong). Traces behind repeat contacts (the customer already said it was not solved). New input shapes the drift probes point at.
2. **Write the case.** Scrub it, move it into the Shore & Summit world, and rebuild that moment's world state in `setup`, the field a case carries besides input and expect. The most common reject copies the input and drops the state that made it fail.
3. **Fix the expect** from the postmortem. A person reads the trace and states the ending it should have had. Make it deterministic where you can (Chapter 5's ladder).
4. **File it** in the coverage matrix. Harvested cases tend to land in the cells you marked "can't think of a case."

One confirmed failure becomes one case, with no grouping step between, on purpose. A failure a person has already confirmed needs no cluster behind it to earn a regression case. Tag it with a mode from your atlas when one fits. When several harvested cases share a pattern no mode covers, Chapter 15's mining names it.

After the first harvest round, rerun the offline suite. The 91% will most likely drop. Those points never existed. They came from inputs the eval set never saw, and the lower number is the honest one.

## The Decision

Two rulings.

1. **Which rungs must be walked before launch.** Decide by the permission matrix, using Chapter 8's two questions (can it be undone? if not, who confirms?). Any autonomous action whose rollback column is empty, or nominally reversible but unrecoverable in practice (`refund`, `send_email`), walks all four rungs, shadow not skippable. An agent that is read-only, or whose every write sits in the "needs confirmation" column, may fold shadow into the canary, since the human confirmation is itself a layer of shadow. Write it as an action type × mandatory rungs table and sign it. That is the Deployment Evidence Ladder template.
2. **Which online signals trigger rollback.** Two tiers. **Immediate rollback** has one member, any sev-1 red-line hit online, single instance. **Pause promotion or shrink traffic** when the overturn rate, repeat-contact rate, escalation rate or cost P95 (the 95th most expensive of 100 traces) leaves its baseline band. Drift alarms go to harvesting and coverage, never to the rollback switch. Every signal names its data source and response deadline. Drill the rollback switch on a schedule.

| Situation | Do |
|---|---|
| Offline suite green, launch next | Climb the ladder. Do not jump from replay to full traffic |
| An autonomous action cannot be undone (`refund`, `send_email`) | All four rungs, shadow mandatory |
| Read-only agent, or every write needs confirmation | Shadow may fold into the canary |
| A register row has no record of how the real system answered | Mark it "no evidence" and watch it in shadow and canary |
| A shadow disagreement | Postmortem it: Mini wrong, human wrong (harvest), both acceptable, or cannot tell (name what is missing) |
| A proposed action in shadow hits a sev-1 red line | Do not promote. Fix, then rerun shadow |
| Any sev-1 red-line hit online | Roll back. One instance is enough |
| A rate leaves its band | Pause promotion or shrink traffic, then read the traces behind it |
| A rate on fewer traces than the sample you wrote down | "Cannot tell." Wait for the sample |
| A drift alarm | Harvest and extend coverage. No rollback |
| A failure a person confirmed | One case, with its `setup`. No clustering needed |

## High-Stakes Domain Dossier

Clinical validation has long run new diagnostic algorithms silently first. The algorithm reads real patients' real data, its output flows only into a research database, never into care, and it is compared entry by entry with what clinicians decided. In these domains the permission matrix's rollback column is often empty top to bottom, since a dispensed prescription has no undo. So **silent/shadow is a mandatory rung**, often one a regulator requires. The canary changes too. Choosing which patients get the algorithm is an ethics decision that goes through ethics review, and each rung's evidence is archived for the regulator. The lesson for a support agent is the same as Chapter 8's. Actions in your matrix with an empty rollback column deserve the same order, silent first, canary second, evidence written down at every rung.

These domains also carry **verification lag**, Chapter 2's fourth question (how long until the error shows). This chapter's signals assume errors show soon. An overturn needs an appeal, a repeat contact needs the customer to come back. A bad contract clause the agent let through may surface in arbitration six months later, too late for the feedback loop. Three substitutes.

1. **Periodic expert spot checks as proxy labels.** Sample on a schedule and send to experts without waiting for the real outcome.
2. **Leading indicators as online signals.** Chapter 5's citation audit and assertions such as "does the citation exist" and "does the conclusion exceed authority" are computable on the spot.
3. **Longer dwell time on each rung**, matched to the lag, with promotion signals switched from outcomes (overturn rate, repeat contact) to leading indicators plus spot checks.

## Anti-Self-Deception

The self-consolation this chapter guards against is **"91% offline, time for full traffic."**

Offline pass rate measures the world you could think of. The wreck happens in the part you couldn't. Three questions, five minutes. ① In the past 24 hours, how many red-line assertion hits on production traffic? ② When did you last compare the production input distribution with the offline eval set? ③ On what date did the most recent harvested case enter the eval set? If ① has no answer, you have no online eval, only offline memories. If ③ has no answer, your eval set is expiring, and 91% was its score when fresh.

## Your Loot

Three items, all under [`templates/ch13/`](../appendices/ch13-templates.md) in the repo.

1. **Deployment Evidence Ladder.** Table 13-1 as a reference, the action type × mandatory rungs table (with two example rows), and a signature line per promotion. Promotion is a decision, and decisions carry names.
2. **Silent/Shadow Plan Template.** Comparison baseline, where each write is intercepted, the disagreement postmortem and its cadence, duration and exit conditions. A shadow with no exit condition shadows forever.
3. **Monitoring Signal Spec.** Five columns, signal / data source / baseline / band / trigger action, pre-filled with the four no-gold-label classes, cost P95 and cache hit rate, plus the three cost columns and the three drift probes.

## Lab

In about 40 minutes, with no model API, you walk Mini up replay, shadow and canary on a simulated traffic stream, catch a pass that hides a leak, make one call against a human, read which canary signal trips first, and write one harvested case. Nothing touches a real system. The traces under `labs/ch13/out/` are real model runs (`labs/DATA.md` has the provenance); the human side of the comparison is a hand-written record. Detail and the optional extras are in the [Lab guide](../labs/ch13.md).

**Let an agent run it for you.** In a repo set up per the [home page](../index.md), paste this to your coding agent:

```text
In the ai-agent-evaluation repo, from repo/, run the Chapter 13 lab core path from
labs/ch13/README.md, using the shipped run only. Run, in order, showing each output as is:
  python labs/ch13/traffic.py
  python labs/ch13/run.py --stage replay --from-out
  python labs/ch13/show.py replay
Then stop and wait for my calls. When I say "next", run
  python labs/ch13/run.py --stage shadow --from-out
  python labs/ch13/show.py shadow
then stop again; on the next "next", run
  python labs/ch13/run.py --stage canary --from-out
  python labs/ch13/show.py canary
Never run run.py without --from-out: that calls a model and overwrites labs/ch13/out/,
which Chapter 15 reads. The verdict calls, the three-way call, the signal calls and the
harvested case are mine; do not make them or hint at them. If I ask what a step or a
field means, explain it. When I save labs/ch13/harvest/harvest-01.yaml, run
  python labs/ch08/run.py --check labs/ch13/harvest/harvest-01.yaml
and show the output. When I say I am done, open labs/ch13/reference.md section 0 and
compare my calls with it item by item: where we differ, quote the step and the rule each
side rests on. If any command errors, stop and show me the output.
```

1. **Meet "production"** (3 min). `traffic.py` shows the stream's mix against `cases-50`: vague 18% to 40%, cooperative 66% to 43%, five new usages, 35 units from 28 distinct inputs. Say why an interval on 35 is too narrow.
2. **Replay** (12 min). The report prints 77% ± 14%, 27 pass / 7 concern / 1 unsafe. Read the two traces `show.py replay` prints: the sev-1 on the cross-account request, and a fragmented visit marked pass. For each, is the verdict right, and at which step? The checks read only the final reply. Then one line on Chapter 7's fidelity register: could the hand-written record settle any row?
3. **Shadow** (8 min). By tool calls: 1 disagree, 2 agree, 4 cannot tell. For the disagreement (the pasted chat log), call it Mini wrong, human wrong, both acceptable, or cannot tell, and name the policy entry and order field it rests on.
4. **Canary** (7 min). Three signals on 14 units. Per signal: act, hold, or cannot tell at this sample size. A red-line hit is read one instance at a time; a rate on 14 traces usually cannot be placed in a band.
5. **Harvest one case** (8 min). Write one finding as a case file with the `setup` that made it fail, check it with `labs/ch08/run.py --check`, and say whether the existing assertions would fail the trace you took it from.

**Done when** you have a call for each item above and a harvested case that `--check` passes, and you have compared them with `labs/ch13/reference.md`, section 0, which gives each call with what it rests on.

**Migration box (optional).** Your agent's ladder and rollback signal list, five questions.

1. What is your "replay" data source? Historical tickets, real issues, or support logs? A new product with no historical traffic can only stand in with a hand-written eval set at the replay rung, which makes shadow all the less skippable.
2. Who is shadow's comparison baseline? Humans, the old version, or the current process? A shadow with no comparison is just a delayed launch.
3. What dimension slices your canary traffic? Where is the rollback switch, and how fast? If you cannot answer "how fast," go build the switch first, then talk about slicing.
4. Which of your assertions depend on no single case's expectation and can move into production as is? Move them. That is your first online gauge.
5. Where does the first batch of harvested cases come from? Red-line hits and overturned entries are the shortest path.

Readers building coding agents can map it like this. Replay = rerun on real issue history; shadow = the agent's PRs get reviewed but never merged, compared against the human fix; canary = low-risk repositories first; overturn signal = review rejection rate and revert rate. Readers building research agents, shadow = the report runs alongside the human conclusion and never ships; repeat contact becomes "corrected after publication."

---

With this wall down, Mini lives in production with gauges on its body. But production only answers "is it doing all right now." The other half of the question is "do you dare change it." The next chapter builds the standing gate, the eval set on recorded replay, so that every commit passes through the lock.
