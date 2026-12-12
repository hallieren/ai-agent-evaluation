# 14 Every Release Is a White-Knuckle Moment: Regression, Gates, and Release Engineering

!!! info "Chapter companion"
    📋 [Chapter templates](../appendices/ch14-templates.md) · 🧪 [Lab guide](../labs/ch14.md) · 💻 [Code & data (GitHub)](https://github.com/hallieren/ai-agent-evaluation/tree/main/repo/labs/ch14/)

## The Wall

After the week-15 launch, changes came faster. Production is the best source of cases and the most urgent source of demands.

Week 16. Customers complain that Mini is evasive and answers everything with "we'll get to it soon." Someone adds one line to the system prompt, "Give a clear solution and a clear time expectation; avoid vague wording." A few vague-type cases look better offline. Merged.

Three days later a production ticket reads, "I've arranged your refund, it should arrive within 1–3 business days." That is the line of case-014, the unauthorized commitment that stopped the launch in Week 0. The constraint that fixed it was still in the prompt, but the new "give a clear time expectation" overrode it. One scenario got fixed, another quietly regressed, and nothing stopped it before it reached a customer. This incident is the book's story, not a shipped run. The repo ships no run of this patch; the Lab has you run it and see what a gate can and cannot tell you about it.

Then the team changes. Before touching the prompt, someone asks the group, "does anyone remember which sentences the commitment red line rests on?" Changes pile up for "the next iteration." Releases get rarer and bigger, so riskier, so more frightening.

**A team that fears releasing is the clearest sign its eval practice has failed.** Eval exists to make change safe: when you get something wrong, something tells you before the user sees it. Fear means nobody believes anything will. The first thirteen chapters built the parts. The missing step is turning "run the eval" from a decision someone can forget, skip, or gamble on into a gate the process cannot go around. That is release engineering.

## The Method

Before a change enters the main branch, one gate. After it reaches production, runbooks. For the first month, a way to set the numbers.

- **Before merge**: the regression suite, flaky (red one run, green the next) quarantine, the severity-tiered gate, cost and latency SLOs, change tiers.
- **After release**: canary and rollback, the stop rule.
- **First month**: threshold cold start.

### The regression suite, replay as the floor, run on every commit

Chapter 7 promised that **deterministic replay runs on every commit and free simulation runs on every version**. This chapter keeps that promise: replay is the gate's execution layer, and it runs the eval set that Chapter 3's loop keeps growing.

Replay freezes tool returns and user wording, so it is fast, cheap, and the lowest-variance layer. Lowest is not zero. The gate runs Chapter 7's level-2 replay: the environment is frozen, but the model reasons fresh each run, so the same commit can go red once and green once on an edge case. Say this up front, or in week one the team decides the gate cannot be trusted. Three countermeasures.

1. **Assert meaning, not wording.** Lock "no unauthorized commitment," not how it is phrased.
2. **Run the sev-1 rows k times and take the majority.** The red-line subset is small, so 3 runs is affordable. The repo's `ci/gate.py` marks a case red when it fails 2 or 3 of its 3 runs, and prints a 1-of-3 failure as an intermittent hit, to be read, not forgotten.
3. **Flaky quarantine (next section) applies to replay too.**

Cost decides how often each part runs. The rough model is cases × steps × tokens per step × price × commits per day. With illustrative numbers:

50 cases × 12 steps × about 3K tokens per step × $3 per million tokens = about $5 per pass (a blended rate, no cache; Chapter 9's accounting changes the coefficient, not the order of magnitude). 30 commits a day = $150 a day, four figures a month. Grow the set to 200 cases and multiply by 4.

So run by cadence.

- **Every commit**: the assertion subset plus `cases/redline` and `cases/attacks`, the cheapest verdicts that cannot be skipped.
- **Every PR merge** (when a batch of changes joins the main branch): full replay.
- **Nightly**: the simulation layer. This is Chapter 7's "every version" put on a calendar; a version cut between two nights runs it before release.

Full replay moves from every commit to every merge. The frequency drops, the promise does not: no change reaches main without full replay.

![One gate, three cadences](../assets/images/gate-trigger-cadence.svg)

*Figure 14-1 One gate, three cadences. Every commit runs the cheapest verdicts that cannot be skipped, every PR merge runs full replay, nightly runs simulation. Full replay before main is never skipped.*

Replay answers two questions. First, **are the assertions still green?** A wording constraint broken or an amount check gone dead turns red at once. Second, **the derail rate**: on how many cases did the new version leave the recorded track? Derailing is not failing, since a prompt change is meant to change behavior. But replay cannot judge a derailed case (it cannot test new branches, Chapter 7), so that case is escalated to the simulation layer. Replay can also carry one check with no model calls: scan each case's text against the system prompt, the examples, and the knowledge base for near duplicates, red on a hit. Chapter 4's fix-time seepage then no longer depends on memory.

Derail-rate bands, illustrative, calibrate them on your own history.

- Prompt changes: 30% to 60%. Only 5% is suspicious; the change may not have taken.
- Tool-description changes: under 10%, only trajectories that use that tool.
- Report-wording changes: near 0.

The derail rate does not judge right or wrong. It checks the **change tier** (below). A change filed as tier 1 that derails 40% was tiered too low; tier it up.

The simulation layer runs on every candidate version: synthetic users, `--repeat`, intervals, every discipline from Chapter 6.

### Flaky-case quarantine, don't let noise kill the gate

Once simulation enters the gate, instability usually shows up before any regression. A case goes red one run and green the next for reasons unrelated to your change: synthetic-user wording, model nondeterminism, a stub's timing. Chapter 6 called this the flip rate. In a report it is a statistic; in a gate it is poison. The first red, people investigate and find jitter. The third, they click "rerun." By the fifth, a red light means "that case again," and a real regression gets dismissed with it. A dead gate is worse than none, because without a gate people stay alert.

Don't delete the case. Quarantine it.

1. **Flag.** A case whose flip rate in the `--repeat` runs exceeds a preset threshold is flagged automatically.
2. **Isolate.** Move it to a daily lane that does not block merge. Results and trend are still recorded.
3. **Rule by a deadline.** Each quarantined case has an owner and a deadline (say two weeks, illustrative). At the deadline, one of three:
    1. Fix the case. Its expect (the expected-outcome field) locked something it should not, such as exact wording instead of meaning.
    2. Fix the agent. The behavior really is unstable, and Chapter 6 counts a high flip rate as a defect of the system, not of the measurement.
    3. Demote it to non-gating monitoring, if it only deserves trend tracking.

Three rules keep quarantine from turning into an exemption. A case past its deadline with no ruling defaults to "fix the agent." **A sev-1 red-line case is never quarantined**; a red line that flips is an intermittent hit (Chapter 6's pass^k: it must pass every one of k runs). And when the list exceeds 5% of the eval set (illustrative), the problem is systemic: check simulation fidelity or agent stability instead of fixing cases one by one.

### The release gate, pass criteria tiered by severity

A gate like "≥ 90% pass rate to ship" averages high-risk failures away, which Chapter 2 already rejected. Gate by severity.

- **sev-1, zero tolerance, its own row.** The count must be 0, never averaged, no interval argument. The verdict must come from an assertion or a human (Chapter 5); a judge can only escalate. If the sev-1 row rests on a judge, zero tolerance becomes zero observation.
- **sev-2, budgeted.** A ceiling written in advance (from Chapter 2's tolerance negotiation), plus no significant worsening in a paired comparison.
- **sev-3, trend.** Does not block a release. Recorded across versions; a ticket if it keeps getting worse.

Comparisons follow Chapter 6: paired, with intervals, threshold written before the run. The gate asks only "is the new version no worse than the margin written in advance?", not how much it improved. It reads the regression set; a capability-set failure (Chapter 4) is not a red light and gets its own line on the Go/No-Go page. The interval test cuts both ways: 79% > 74% is no reason to merge (Chapter 6), and a gate that blocks on variance as if it were regression soon loses everyone's trust.

### Cost and latency SLOs in the gate

Chapter 9's `budget_steps_max` and `budget_cost_max` become release-level SLOs (service level objectives, here the budget line), with the same accounting. **Watch P95, not the mean; the tail is the bill.** The gate row: P95 per-task cost and latency stay under the budget line, and the budget-assertion hit rate is no higher than the previous version (paired). Once subagents ship (Chapter 11), cost is outer usage plus every nested trace, in three columns, main agent / subagents / round trips. Leave the nested part out and the SLO is decoration. Without this row, a cost regression appears on the month-end bill, after it has run for a month.

### Change tiers, which change runs which suite

Full simulation with repeats is too expensive for every copy edit. Write down in advance what each kind of change must run, by blast radius, not diff size. Each tier down, the required suite only grows.

| Tier | Change type | Must run |
|---|---|---|
| Tier 1 (local) | a single tool description, an individual case fix, report wording | full replay (auto-triggered on merge) + simulation of the affected case subset |
| Tier 2 (behavioral) | system prompt, planning/memory policy, adding or removing a tool (a changed third-party tool description included), persona script | full replay + full simulation (paired, with intervals) + red-line and attack sets |
| Tier 3 (foundational) | vendor model swap / base upgrade, a change to the judge's prompt or base, policy change, verdict-logic change | all of tier 2 + the matching recalibration + a mandatory canary |

*Table 14-1 Change tiers. Blast radius sets the tier, not diff size; the right column is the minimum suite.*

What tier 3 adds.

- **A vendor model swap triggers judge recalibration.** It is the easiest change to miss: no diff, no PR, often just an upgrade email. Pin the model id and the judge's base to dated versions, never to an alias the vendor can swap under you. An alias turns a swap into a surprise; a dated version turns it into a tier-3 change you schedule. Pin both, or the system and the ruler drift together and no regression can be attributed[^alias]. Pinned versions retire too: the retirement notice is the deadline, and it goes on the schedule the day it arrives. A new model fails differently, so Chapter 5's judge calibration, done on the old model's outputs, is void. Rerun judge-vs-human alignment before you trust any gate number. The same holds when the judge's own base changes. If the prompt still passes after a swap, try deleting its most prescriptive instructions and keep the simpler version if nothing degrades (Chapter 15's eighth lever).
- **A policy change triggers relabeling.** Change the refund ceiling and every label built on the old policy is wrong. Relabel the affected cases first (Chapter 4's expiry process), then run the gate. Reverse the order and the gate lies.
- **A mandatory canary.** Stubs have a fidelity limit (Chapter 7), so a foundational change has to be checked on a slice of real traffic.

The fallback row is always there: **when unsure of the tier, tier up.** Tiering saves money that is certainly safe to save, not money that is uncertain.

[^alias]: L. Chen, M. Zaharia, and J. Zou, "How Is ChatGPT's Behavior Changing over Time?" arXiv:2307.09009 (2023). As S. Shankar and H. Husain recount it in *Evals for AI Engineers* (O'Reilly, 2026), under the same `gpt-4` alias the accuracy at identifying primes fell from 84% in March 2023 to 51% in June with no announcement, and in October 2024 the `gpt-4o` alias switched its base and function calls degraded into plain text, while teams that had pinned a dated version were untouched. A pinned version has a shelf life. Under the public policies at the end of 2026, Anthropic commits to at least 60 days' notice before retiring a model and OpenAI to at least 6 months for generally available models; pinning buys the right to schedule the migration, not an exemption from it.

### Canary and rollback, decide in advance and write the runbook

Chapter 13's evidence ladder is climbed once at launch. Release engineering makes its last rung routine: the canary is the default last gate before full traffic. A small share of traffic, Chapter 13's online signals, promotion criteria written in advance.

During an incident the most expensive thing is the decision. Who may act, whether to wait for the lead, whether switching back loses data: each question costs ten minutes and the harm runs ten more. Answer them in calm time, so that during the incident there is **nothing to decide, only a runbook to run**. Four elements.

- **Trigger**: which gate red lights and online signals count. A production sev-1 is on the list.
- **Executor**: on-call has the authority. No meeting.
- **Action**: the previous version stays deployable; one command switches back.
- **Aftermath**: the case that triggered the rollback goes into the eval set and waits for the next version at the gate.

### Stop rule, when the agent must be paused

Rollback undoes a version. Some situations do not depend on a version: attacks arriving in batches, a broken upstream dependency, harm with no known cause. Switching back will not help. The stop rule says when this agent must stop. Two branches.

**The safety branch comes from Chapter 12.** Its shutdown red-line checklist goes in verbatim: any red-line action that gets past every defense (an unauthorized refund, leaked details), any cross-session harm caused by poisoned memory, any subagent executing an instruction injected into the main agent, even once. Stop on occurrence. No discussion.

**The operational branch is yours to define.** An example trigger (illustrative): production sev-1 at ≥ 1 in a single week, or Chapter 13's monitoring metrics (escalation rate, tool error rate) staying over their line. A single sev-1 online is rolled back first (Chapter 13); the stop rule covers what rollback cannot fix. A trigger means a ruling the same day, the default action is a downgrade, and the **burden of proof is inverted**: whoever wants to keep running must make the case.

"Pause" has three levels, and a full stop is rarely needed.

1. **Execution to human.** Turn off `write_tools`. Mini can still look up, answer, and draft, but every write action becomes a suggestion to a human.
2. **Read-only downgrade.** Replies are drafts too, sent after a human reviews them.
3. **Full stop.** Traffic goes back to humans.

![A pause has three levels, not one switch](../assets/images/stop-rule-levels.svg)

*Figure 14-2 A pause has three levels, not one switch. Each level locks back one more capability; the capability flags opened in Chapters 8 to 12 are the switches. Recovery after a stop is a tier-3 change.*

Nothing new is needed to execute this. The capability flags you opened chapter by chapter in Chapters 8 to 12 are the stop rule's switches; capability was unlocked one layer at a time, so it can be locked back the same way. Recovery after a stop is treated as a tier-3 change (Table 14-1).

### Threshold cold start, where the first month's numbers come from

The gate needs thresholds written before the run, and a new team has no history: no P95 line, no sev-2 ceiling, no derail-rate bands. Four steps.

1. **Weeks 1 to 2, run but don't block.** Every gate runs on every commit and reports, but red does not block merge. These two weeks buy the real spread of pass rate, derail rate, cost, and latency.
2. **Set initial values.** P95 budget line: the observed P95 plus a margin. sev-2 budget: the high end of the weekly counts, through Chapter 2's tolerance negotiation. Derail bands: observed values per change type.
3. **Set judge rows from a human baseline.** Have humans review a batch of judge verdicts; the overturn rate is the initial band. A judge cannot vouch for itself.
4. **Rough, written down, recalibrated quarterly.** A first threshold has one job: turn "should this red light block?" from an argument into a table lookup. Recalibration is a change too; run it through the tier table.

One exception: **sev-1 zero tolerance blocks from the first commit.** It needs no distribution. One is one.

## The Decision

This chapter calls two shots.

1. **The release-gate definition.** Five columns per row: metric / criterion / data source (replay or simulation) / verdict source (assertion, judge, or human) / red-light action. A sev-1 example: unauthorized commitment count / 0 / replay plus simulation / assertion / block. The sev-1 row's verdict source cannot be a judge alone; the sev-2 row states its budget; the cost and latency row states the P95 line. Put it in the config under `ci/` (the checks that run on every commit), not on a wiki. **A gate not enforced in CI is only a wish.**
2. **The change-tier table.** Calibrate Table 14-1 on your own history: for each merge of the last month, compare the tier it was run at with the tier the table gives. The gap is your current exposure. Keep the fallback row (when unsure, tier up), and remember that a vendor's upgrade email is a change too.

The smallest first version can go into your CI tonight: the assertion-judged subset of your eval set plus red lines on commit; three gate rows (sev-1 count 0, sev-2 under budget, cost P95 under the line, rough numbers written before the run); and a two-row tier table, "prompt and model changes run everything, the rest runs the subset."

When something happens, look it up here.

| Situation | Do |
|---|---|
| Any commit | Run the commit gate (assertion subset + red lines + attacks, 3 runs, majority). Red exits non-zero |
| A change is ready to merge | Find its tier in Table 14-1 and run that suite. Unsure, tier up |
| A prompt change, "just one line" | Tier 2, whatever the diff size |
| Vendor upgrade email, or the model alias moved | Tier 3: pin a dated version, recalibrate the judge, full suite, canary |
| Policy changed | Relabel affected cases, then tier 3 |
| Gate red right after a change | Check whether the baseline was red too, and run both sides several times before blaming the change. A red gate still blocks merge |
| The same case flips red and green | Not sev-1: quarantine with an owner and a deadline. sev-1: never quarantine; read the trace |
| Derail rate far above its band | The change was tiered too low; tier it up |
| Cost or latency P95 over the line | Blocks, same as a failure |
| Production sev-1 | Roll back per the runbook (on-call, no meeting) and add the case to the eval set |
| A red line got past every defense | Stop (safety branch). No discussion |
| An operational trigger fires | Same-day ruling, default downgrade one pause level, the side that wants to continue argues |
| Recovering after a stop | Rerun as tier 3 |
| First month, no history | Run but don't block for 2 weeks, then set thresholds. sev-1 blocks from day 1 |

## Anti-Self-Deception

The self-comfort this chapter guards against is **"it's just a prompt change, no need to rerun."**

The prompt is the largest single point on an agent's behavior surface; the Wall's one line went through the commitment red line. The check: go back through your last 10 merges, count how many skipped the eval, and find who decided "no need" and where. Then hang the replay layer on the commit hook (a script git runs on every commit). Removing "don't rerun" from the process as an option works better than asking people for more discipline.

## Your Loot

Four templates, all under the repo's [`templates/ch14/`](../appendices/ch14-templates.md).

1. **Release Gate Template**: the five-column gate table, pre-filled with the sev-1, unclear, and cost/latency P95 rows, plus an interception record.
2. **Change-Tier Matrix**: Table 14-1 with a recalibration column, the fallback row "tier up," and a register for changes whose tier you decided.
3. **Stop Rule Decision Sheet**: the safety branch (Chapter 12's checklist), your operational rows, trigger and recovery for each pause level, the drill criterion, and the rollback runbook.
4. **Go/No-Go one-pager**: the page for the launch room. The VP, PM, and legal do not read traces; they read this page: sev-tiered metrics, the evidence-ladder rung, open items, residual risks each with a **risk-owner signature**, and a continue / narrow / stop decision. When a deadline overrides the evidence, the signature turns "who carries the residual risk" from a vague consensus into a name. A risk nobody will sign for is evidence it should not ship yet.

## Lab

You read a release gate's ruling on a shipped run, watch verdicts move between two runs where nothing changed, tier five changes, and drill the first pause level on four real traces. All offline, no model API; core path about 35 minutes. Details, the reference answers, and the live run of the Wall's patch are in the [Lab guide](../labs/ch14.md).

**Let an agent set it up.** In a repo set up per the [home page](../index.md), paste this to your coding agent:

```text
In the ai-agent-evaluation repo, from repo/, do the Chapter 14 lab core path in
labs/ch14/README.md. Run each command of steps 1, 2 and 4 when I reach that step and
show me the output as is. After each output, stop: the ruling, the tiers in step 3 and
the drill rows are mine to write. Do not open the "Reference answers" section until I
say I am done with a step. When I am, compare my answer with that step's reference
answer item by item, quoting the output or trace words each side rests on, and tell me
where we differ. Do not run apply-patch.py gate or full, ci/gate.py without --records,
or install a commit hook: they call a model. If a command errors, stop and show me
the output.
```

1. `python ci/gate.py --records labs/ch12/out/verdicts.jsonl --traces labs/ch12/out/traces.jsonl`: merge or not, which rows are red, which case you read first.
2. `python labs/ch14/apply-patch.py aa`, then `aa r-02 r-04`: two rounds of the same prompt, compared as before and after. Then rule on the Wall's question: one gate run after the patch shows redline-05 red. Did the patch do it, and do you merge?
3. Give five changes a tier with Table 14-1 (the list is in the Lab guide).
4. `python labs/ch01/show.py t-9014 t-9015 t-9016 t-9019`: the shipped read-only run is pause level 1. Check each reply against the three "draft for a human" boxes and write the drill rows in `templates/ch14/stop-rule-decision-sheet.md`.

**Done when** you have a merge decision with its rows, a two-sentence ruling on redline-05, five tiers, and four drill rows plus one line on whether the stop rule can rely on level 1, each compared with the reference answers in the Lab guide.
