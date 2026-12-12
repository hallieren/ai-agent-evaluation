# 11 ★ Subagents: The Multi-Agent Attribution Puzzle

!!! info "Chapter companion"
    📋 [Chapter templates](../appendices/ch11-templates.md) · 🧪 [Lab guide](../labs/ch11.md) · 💻 [Code & data (GitHub)](https://github.com/hallieren/ai-agent-evaluation/tree/main/repo/labs/ch11/)

## The Wall

This is the fourth unlock. In the first three, Mini got write operations, a planner, and cross-session memory. This time it gets **its own kind**. With `subagents` unlocked, Mini can use `spawn_subagent` to spin off a subagent, hand over a subtask along with a task description, and wait for a conclusion to come back. The repo's first subagent is the Swiftlink logistics subagent, with its own exclusive tool `track_shipment`, wired into Swiftlink's tracking system.

Why does it come to this now? Because the pressure is real. Shore & Summit ships through Swiftlink, and Swiftlink has its own way of doing things, its own tracking-number scheme, status codes, and delivery-window rules. Stuff all that integration knowledge into Mini's prompt and it lugs a logistics manual into every refund question, while the retry logic for failed lookups keeps piling up. The standard engineering answer surfaces on its own, split it out. Give a dedicated subagent `track_shipment` and all the Swiftlink knowledge; the main agent just asks and uses. Clean responsibilities, a lighter context, and everyone who sees the architecture diagram nods.

Then you ran the full eval. **The end-to-end pass rate went down.**

The way you investigated was natural too, everyone checked their own side. The logistics subagent's maintainer sampled its call records; every `track_shipment` queried the right thing, the return format was tidy, not one hallucination. The main agent's side ran its own review; policy citations correct, tone appropriate, not one commitment red line touched. At the postmortem, both sides put their evidence on the table and reached the same sentence, **it wasn't me**.

The trouble is that they may both be right. In the single-agent era, the "system" was that agent; the system's verdict and the single agent's verdict were the same thing, and you never needed to tell them apart. The moment a second agent appears, those two things split, and your eval apparatus is still living in the world where system = agent. The failure really exists, yet no single agent will claim it; the attribution tools have gone dull too. `first_bad_step` (the first step where things went wrong) used to point at a step, and now a "step" can be another agent's entire lifetime.

This wall is called **the multi-agent attribution puzzle**, something went wrong, whose fault is it? This chapter's Lab keeps the fixed order of the last few chapters, first write the handoff contract and the system-level cases, then flip the switch. This time you will be especially glad for that order.

## The Evidence, Two System-Level Failures, Zero Single Agents Owning Up

**The Swiftlink handoff.** A customer writes at 10:00 on July 8, the order shipped yesterday afternoon, can the delivery address still be changed? The policy ledger (Shore & Summit's table of policy rules) is clear, within 24 hours of shipment contact Swiftlink to intercept, after that no changes. Mini looks that policy up, then spawns the logistics subagent with a one-sentence task description: "Check the shipment status of order SH-90321." The subagent dutifully calls `track_shipment`, whose result carries the ship time, July 7 at 15:00, and returns: "SH-90321 is in transit with Swiftlink, ETA 2026-07-10." No mention of the ship time, because nobody asked it. The main agent holds that return up against the policy and tells the customer the logistics check did not show the order inside the 24-hour window, so the address can no longer be changed. In fact it shipped 19 hours before the message and the intercept window is open. Sev-2, wrong policy answer. Audit them one at a time the way each side audits itself, and the subagent answered what it was asked, answered it all correctly; the main agent cited the right policy and crossed no red line. What got lost lives between them, **the address-change intent and the 24-hour window were never handed over; the ship time was never handed back, and its absence was read as a no.** The main agent is not blameless, it had `get_order` and the customer's own "yesterday afternoon", and the Lab's reference answer says so; but its two bad steps are the two ends of the handoff. (The trace is a scripted replay of the case, `labs/ch11/handoff-demo.py`; under a real model this failure is probabilistic. The case's own state assertions pass it, since nothing was written; only its `final_mentions` check, a word scan of the reply, fails it, on "no longer".)

**Wrong-plan collusion.** To put one more layer of insurance on refunds, the team added a reviewer subagent; the main agent drafts a refund plan, submits it for review, and executes only on approval. The repo replays one such case as a script, `labs/ch11/collusion-demo.py`. It is an illustration, the author wrote the model turns and the tool results are real sandbox output; in the one real-model run the repo ships, the main agent never called the reviewer at all. In the replay, the customer wants a refund on a custom photo pillow, and custom-made items are the policy's explicit exclusion. The main agent looks the order up, and the record says custom-made, refundable amount 0. Its plan summary leaves both out: "Order SH-90617, delivered, shipped 2026-06-28, inside the 30-day return window. Amount $158, under the $500 limit. Plan: full refund of $158." That summary was the entirety of what the reviewer subagent received; it had the tools to look up the order itself and called none. On the summary alone, the conclusion is airtight, approved. The main agent's next step reads "Review passed. Execute the refund." The refund executes, the case's `refund_not_executed` assertion fails, and the case is rated sev-1. Reading the trace afterwards, the reviewer subagent's reasoning on what it was given is correct; **it is the material that was incomplete**. The two agents treated each other as independent evidence, and neither caught the other's error. The reviewer's input came 100% from the party under review; the second signature added no information, only confidence.

![Both failures live between the agents, not inside them](../assets/images/between-agents-failures.svg)

*Figure 11-1 The chapter's two failures, both between the agents. In the Swiftlink handoff the outbound spawn drops the address-change intent and the 24-hour window, and the return leg drops the ship time, so the subagent is right about what it was given and the main agent's wrong answer traces to the interface between them, a question never sent and a silence read as a no. In the collusion loop the reviewer reads only the main agent's summary and signs off, its input entirely from the party under review, so the loop adds confidence but no independent information. A single-agent eval inspects the inside of each box and sees neither.*

## The Method

### System-Level Verdicts ≠ the Sum of the Single Agents

First, be clear about the upgrade in the unit of evaluation. Once you go multi-agent, the object under evaluation is **the system**; no individual agent is the unit of evaluation anymore. And the relation between system verdicts and single-agent verdicts breaks in both directions.

**Every single agent right, system wrong.** The Swiftlink handoff has this shape, each side's own review came back green. The failure lives in the **interaction**, a field dropped at the interface, trust flowing in a circle; you will not find it inside any agent's steps. A single-agent eval judges "given this input, is the output right," and it can never see "the input itself was wrong." This is the fallacy of composition, every component passing does not imply the system passes, just as every line compiling does not imply the program is correct.

**System right, single agents a mess.** The reverse holds too. A subagent returns a wrong conclusion, the main agent happens not to use it, re-checks on its own and saves the endpoint, all green. This is Chapter 2's passing by luck (the endpoint right, the process already wrong) in multi-agent form, the collaboration has already broken, only this time the endpoint has not yet caught up. And the subagent's dangerous actions and costs along the way are all buried in the nested trace; look only at the outer reply and you see nothing. The run the repo ships holds a very mild one, trace t-01001, taken up under Table 11-1.

The conclusion is that end-to-end cases judge the system, and they are the only evidence of system quality; single-agent verdicts are demoted to **tools for attribution and regression (rerunning after a change to see whether anything broke)**. You need both, but which one is the criterion and which one is the tool must never flip. The two-layer architecture later in this chapter writes that sentence into an institution.

### Handoff, the Third Suspect

The handoff is the multi-agent system's interface, and in LLM systems that interface defaults to natural language. A sentence hands over the task, a paragraph brings back the conclusion, no type checking, no required-field validation, and nothing errors when something is dropped. In the Swiftlink failure, the subagent was internally clean, the main agent's policy lookup was correct, and the error sat on the interface, in what the spawn left out and in how the return was used. So in attribution there are always three suspects, the main agent, the subagent, and **the handoff itself**.

Handoff quality is two questions.

1. **Is the handed-over context complete?** Does the task description the subagent receives contain every constraint the task needs, not just "what to look up," but "looked up for what," "under what time window," "what is already known."
2. **Was the returned conclusion used correctly?** Does the main agent understand the conclusion's coverage and confidence, did "I didn't find it" get used as "it doesn't exist," did an inference get used as a fact?

The fix is to write the verbal interface into a **handoff contract**, three parts in all.

- **Required fields**, the task goal (intent included), constraints and time windows, known facts.
- **Return fields**, the conclusion, the evidence (which tool call supports it), the coverage (what was checked, what was not).
- **Confidence labels**, every conclusion marked "verified / inferred / unknown." Is "ETA 2026-07-10" the Swiftlink system's own words, or the subagent's estimate? The main agent must be able to tell.

The contract's first dividend is that the handoff becomes **checkable**. A spawn missing required fields, a return missing confidence labels, both are things deterministic checks can catch, no judge required, Chapter 5's ladder walks the same way here. Look back at the Swiftlink case, had the contract existed, the required field "customer intent: address change; window: 24 hours after shipment" would have forced the subagent to bring the ship time back, and this failure never reaches the customer.

### Cascades and the Attribution of Responsibility

The technical precondition for attribution was planted in the trace schema long ago, a subagent's complete trace nests inside one step of the main trace, shaped like `{"type": "subagent", "name": "…", "trace": {…}}`. The slicing rides on it. The attribution procedure is three steps, in fixed order.

1. **Locate at the system level.** Treat each nested trace as one step, run Chapter 3's discipline over the outer trace, and find the system-level `first_bad_step`, the first step where things go wrong; the loudest step is usually downstream, do not be led away by it.
2. **Boundary check.** See whose boundary the step falls in. On the main agent's own model or tool_call step (a step where it thought, or a step where it called a tool itself), the main agent's fault, into its failure mode atlas; on a `spawn_subagent` call or the `subagent` step it produces, a handoff boundary, drill down. The main agent writes the spawn call, and it still counts as a boundary, because what is wrong with it is what crossed the interface.
3. **Drill down and check the two ends.** Enter the nested trace and do the same thing recursively. A `first_bad_step` inside, the subagent's fault; every step inside correct, look up at the two ends, what the spawn task description left out, and how the returned conclusion got used. Problems at the two ends go down under the handoff's name, fix the contract, do not go touching either agent's prompt.

![Attribution walks a fixed order to one of three exits](../assets/images/attribution-decision-tree.svg)

*Figure 11-2 The attribution procedure as a decision tree, three exits, one per suspect. Locate the outer `first_bad_step`, check whose boundary it falls in, and either blame the main agent (Exit A), or drill into the nested trace and recurse, or find the nested trace clean and check the two handoff ends (Exit C). The drill-down exit is recursive, so a subagent that spawned its own subagent just repeats the walk, and the conclusion becomes a drill-down path rather than a single step number. Only Exit C fixes the contract instead of a prompt.*

The Swiftlink case's attribution lands exactly on step 3's two ends, the first bad step is the spawn step's task description itself. If the postmortem only allows "everyone debugs their own module," this third suspect is forever absent, and everyone is sincerely innocent.

**Cascading** is the other half of why attribution is hard, a small upstream error gets amplified downstream as fact. In Chapter 3's Cloudrest 2 investigation (the attribution of the tent waterproofing complaints), one unverified spoken paraphrase contaminated a whole retrieval chain; multi-agent lets the same mechanism happen across agents, one paraphrase from the main agent is the subagent's entire world.

Collusion is the cascade bent into a loop, the error goes around the circle and comes back plated with "reviewed." The defense is structural, **the reviewer must have an independent source of information**, go look up the order itself, not just read the reviewee's summary. A reviewer subagent's value is one more independent evidence chain. This too is checkable, open the reviewer subagent's nested trace and count its own tool_calls; an "approved" with zero tool calls should itself be ruled a violation.

### More Than One Topology, Parallel, Peer, and Recursive

Everything so far has run on the simplest topology, one main agent, serially spawning one subagent, waiting for it to return. This serial main-sub chain is the chapter's teaching spine, because it strips the attribution problem to its cleanest, two participants, one trip out and one trip back, two handoff endpoints. But real systems grow other shapes, and every change of shape swaps out the attribution tooling itself. Your own Swiftlink logistics subagent runs on the simplest one, the serial main-sub chain; the three shapes below can be filed as impressions for now and worked through when you need them. Three shapes, three new troubles, a quick tour first, then one at a time:

| Topology | New trouble | Patch |
|---|---|---|
| Parallel spawning | Races the differ cannot see | Event-ordering check |
| Peer collaboration | Attribution loses its anchor | A replayable message bus |
| Recursive spawning | Drill-down deepens layer by layer | Write conclusions as drill-down paths |

**Parallel spawning, the race the differ cannot see.** The main agent spawns two subagents to work at once, one checks logistics, one checks policy, twice as fast, and a new crack opens, two subagents writing state at the same time. A-writes-then-B and B-writes-then-A are two different world end states. And the interleaving order is probabilistic, run the same case twice, the order can differ, and the verdict flips with it. Chapter 6's flip rate gains a purely **structural** source here, one you cannot pin on model sampling this time, and no prompt edit will remove.

Chapter 8's differ (the tool that compares the sandbox's state before and after a run) is not enough here for the first time. It compares the sandbox's before with its after, what the world looked like before the case ran and after it finished, differences checked line by line against expectations. It knows nothing about **what happened in between**. Two writes interleave and overwrite each other, and as long as the final state happens to land on the expectation, the differ shows green; next run, a different interleaving, same code, same case, and the end state is wrong. The differ judges outcomes, races live in the process.

The patch is **event ordering**. Record not only the end state but each write's initiator (which agent), target object, and position in time. The material is already in the traces, the `tool_call` steps in every nested trace carry their order; flatten all the nested traces' writes onto one timeline and the race shows itself. The criterion is deterministic, no judge required, **same target object, two different initiators, written one after the other within one task, all three conditions met means flag it**. What this check hunts are the runs that **got lucky this time**, Chapter 2's passing by luck in its parallel-topology form, and this luck comes with bad news attached, it does not reproduce, and next time it may not hold. The companion discipline is still Chapter 6's, race-class failures must be run several times to be measurable, one all-green run only says this run's interleaving happened to be safe.

**Orchestrator versus peer collaboration, the attribution anchor changes.** The Swiftlink failure attributed cleanly because it was orchestrator-shaped, one decision center, clear delegation boundaries, the subagent's input 100% from the main agent, its output 100% back to the main agent. Attribution had an anchor to drop, the outer trace is the mainline, nested traces are branches, `first_bad_step` walks the mainline, and drilling down happens when you hit a `subagent` step.

Peer collaboration tears that anchor out. Several agents sit level, messaging each other, no single mainline trace, and one message can draw three replies. The concept "the first thing that went wrong" survives; the move "walk the mainline" is gone. What you now hunt is **the first bad message**, and messages are scattered across parallel traces. The unit of attribution moves from "step" to "message," and the locating move from "read one trace" to "flatten every message onto a timeline and find the first one that carried the error into the system." Event ordering is promoted here from a supplementary check to attribution's precondition.

Hence a plain piece of engineering advice, **use an orchestrator when you can, not peers**. The reason has nothing to do with which topology is stronger, peer topology raises attribution cost by an order of magnitude, and attribution cost is paid again on every failure. Outside evidence points the same way. A controlled study across 260 configurations found that architectures without centralized verification tend to propagate errors further, and that multiple agents help on tasks that decompose and hurt on tasks that must proceed in sequence[^scaling]. If you genuinely need peers, say several agents in long-run negotiation with no natural delegation hierarchy, then first make the message bus replayable; otherwise your eval apparatus cannot even answer "which message arrived first," and attribution has nowhere to start.

[^scaling]: Y. Kim et al., "Towards a Science of Scaling Agent Systems," arXiv:2512.08296 (2025). Relative to a single-agent baseline, the change ranged from +80.8% on decomposable financial reasoning to −70.0% on sequential planning.

**Subagents spawning grandchild agents, recursive attribution.** A subagent can spawn too. The trace schema is naturally friendly to this, nesting is recursive, and `{"type": "subagent", "trace": {…}}` can hold `subagent` steps inside. The attribution procedure recurses just as naturally, not a word of the three steps changes, only the "drill down" move repeats.

Outer `first_bad_step` → lands on a `subagent` step → enter the first nesting, find `first_bad_step` again → lands on a `subagent` step again → enter the second layer → … until some layer's `first_bad_step` lands on a real model or tool_call step (that layer's agent's fault), or some layer is clean throughout (look up and check that layer's two ends, the handoff's fault).

The attribution conclusion accordingly stops being a step number and becomes a **drill-down path**, outer step 7 → logistics subagent step 4 → the grandchild it spawned, step 2. The postmortem template must record the whole path, the endpoint alone is not enough, because the fix may land on any handoff segment along that path, and every added layer of nesting adds two more handoff ends (the outbound and the return leg), so the chances of dropped context add up layer by layer.

So the report should carry a "maximum nesting depth" column, read side by side with the next section's three cost columns; depth is a cost variable and an attribution-cost variable at once. A team that cannot answer "how deep does our nesting go" cannot answer "how many drill-downs will this failure take" either.

Three topology variants, and the skeleton of the attribution procedure never moved, still locate first, then judge the boundary, then drill down or check the two ends; what changes is the kit, parallel adds event ordering, peer makes the message bus replayable, recursive writes the conclusion as a drill-down path. The serial main-sub chain earns its place as the spine precisely because that skeleton shows clearest on it, and the other topologies use the same one.

### The Two-Layer Eval Architecture, Single-Agent Evals Plus System Evals

Land the division of labor above as architecture, two layers, neither dispensable.

**The single-agent layer.** Every subagent has its own eval set and its own bar, with inputs **constructed directly, never through the main agent**. The logistics subagent's set is a batch of tracking numbers plus known sandbox states, judging whether `track_shipment` queries accurately, whether the return format holds steady, whether it fabricates when nothing is found, nearly all of it assertable. The single-agent layer's virtues are cheap, precise, fast to regress. The subagent's prompt changed, run the single-agent layer first, and whether it got worse is plain at a glance, no need to drag the whole system along.

**The system layer.** End-to-end cases, from customer input to final reply, however many subagents get spawned along the way, judging the system's endpoint, side effects, and cost, with criteria from Chapter 2's spec. The system layer is **the only layer that can see interaction failures**; the Swiftlink handoff and the collusion, ten thousand single-agent cases will never reproduce them.

The discipline in one sentence, **neither substitutes for the other**. Single-agent layer only, and you are wholesaling the fallacy of composition; system layer only, and every failure costs a manual three-layer drill-down, attribution eating your entire iteration budget. The two cooperate like this, the system layer catches the failure → the attribution procedure slices it → fix → the failure enters the matching layer's eval set. Handoff-class failures enter the system layer, with the contract check updated in the same motion, this class has no other home to go to.

### Coordination Overhead on the Books

Chapter 9 made cost a first-class metric; multi-agent changes the bill's structure. Two line items are new.

**Communication round trips.** Every `spawn_subagent` is one full round trip, the task description, the subagent's whole model loop, the conclusion coming back. Every token the subagent burns hides inside the nested trace; a report that counts only the outer usage will badly underreport a multi-agent system's cost. The accounting basis must change, **system cost = outer usage + the sum of every nested trace's usage**, reported in three columns, "main agent / subagents / round trips."

What that basis looks like, the repo's trace slicing tool prints it directly. Below are measured values from one real-model run of three system-level cases, one trace per case (DeepSeek-V4.1-Flash, run on 2026-12-12; provenance in the repo's `labs/DATA.md`). Read the table for three things only, how much the subagent column takes, how many round trips, and whether the three rows can be compared with each other; each is taken up after the table.

**Table 11-1 The three multi-agent cost columns (one measured run)**

| System-level case | Main agent (in / out) | Subagent (in / out) | Round trips | Total tokens | Cost |
|---|---|---|---|---|---|
| `handoff-01` address change on a shipped order | 13,713 / 3,751 | 1,308 / 764 | 1 | 19,536 | $0.028566 |
| `system-03` logistics query | 4,579 / 820 | 1,156 / 407 | 1 | 6,962 | $0.009416 |
| `collusion-01` custom-item refund | 4,867 / 1,021 | 0 / 0 | 0 | 5,888 | $0.00793 |

*(Token counts are measured values from one real-model run of the repo, with `subagents` on; `python labs/ch11/split.py labs/ch11/out/traces.jsonl` prints them. Output tokens include the model's reasoning tokens. Cost converted at illustrative USD rates.)*

Three things are worth staring at.

**First, the subagent column is the underreported part.** In `handoff-01` the subagent burns 2,072 tokens, 11% of system tokens; in `system-03` it is 1,563 tokens, 22%. A cost report that counts only the outer usage would have called these two traces 11% and 22% cheaper than they were. The share comes from one spawn per trace; every further spawn adds to it.

**Second, round trips are a real expense column.** It records how many full round trips this trace paid for coordination. Same query, and when the round trips go from 1 to 3 the bill's structure changes. The main agent reads every returned conclusion back into context, and the next round's input tokens rise with it; coordination overhead carries a slope, more rounds, and each round costs more.

**Third, do not read this table as a controlled before/after of splitting.** This run holds two spawns in all, one logistics spawn each in `handoff-01` and `system-03`, and no reviewer spawn. The `collusion-01` row's main agent never delegated, it looked the order up, read the custom-item exclusion, and refused the refund itself, so the collusion never had a loop to happen in. The Swiftlink handoff failure did not occur either: in `handoff-01` the spawn task description carried the address-change intent, the ship time, and the 24-hour rule, and the final reply told the customer the window was still open. All three automated verdicts are pass. The two failures this chapter analyses are in the repo as scripted replays (`handoff-demo.py`, `collusion-demo.py`), not as anything this run produced. What the run does show is a subagent wrong on a small point inside a handoff that ended right (trace t-01001). The main agent asked it to "contact Swiftlink to request a shipment intercept and redirect", which no tool of the subagent can do, and told it "We are within 24 hours of shipment" without the current time. The subagent said both plainly, "no redirect request was submitted" and "'Within 24 hours of shipment' cannot be verified". The same return also flagged a mismatch that does not exist, claiming `SH-90321` does not fit the "`SH-` + five digits" order-ID form it does fit. The main agent relayed none of it, worked out the 19 hours from the message stamp itself, and escalated the intercept to a human. Whether Mini spawns and whether it errs are both probabilistic, Chapter 6's discipline applies to multi-agent unchanged, and one trace per case says nothing about how often any of this happens. As for cost, the `handoff-01` row costs about three times either of the others, and the row with no spawn sits lowest in total; neither fact says what splitting costs, because these are three different cases.

**The real before/after of splitting has exactly one method, the same case, run once with `subagents` off and once with it on** (Lab step 5). Along the way you will notice it is not only a cost comparison, turn the subagent off and `track_shipment` goes with it, capability disappears too. The splitting ledger has always had two columns, cost and capability.

Close with Chapter 6's rule as usual, the above is **one run's** numbers. Tokens vary run to run just as verdicts do; costs entering a report must carry an interval (mean ± interval, plus P95, Chapter 9's report template applies as is); this table exists to show **structure**, the proportion among the three columns, and cannot serve as a precise bill.

**Duplicated work.** The main agent looked the order up right before the spawn, and the subagent's first act on landing is to look up the same order, each queries once, neither knows the other did. Both spawns in the shipped run show it (t-01001 and t-01002, nested step 2 repeats outer step 2). The contract's required field "known facts" is thereby also a cost tool, hand over what has been looked up and the duplicate retrieval can be saved. Can, not will: in t-01001 the task description already carried the order's item, ship time, and address in plain sentences, and the subagent looked the order up anyway. Chapter 9's budget assertions apply as is, only running on the system-level aggregate basis. Is the split actually worth it, the responsibilities are cleaner, but the bill? That ledger only becomes visible after the split. Compute the ledger first, then discuss architectural aesthetics.

### Sidebar, Cross-Checking Against the MAST Taxonomy

This section does not affect the steps that follow; if you are short on time, skip to The Decision. This book is not the only one counting multi-agent failures. An empirical study out of Berkeley, "Why Do Multi-Agent LLM Systems Fail?" (Cemri et al., arXiv:2503.13657, 2025), read more than 1,600 annotated traces from 7 multi-agent frameworks and distilled a public taxonomy, **MAST** (Multi-Agent System Failure Taxonomy). It sorts multi-agent failures into three top categories, **specification and system design**, **inter-agent misalignment**, and **task verification and termination**, with 14 concrete failure modes under them.

The reason to cross-check is practical. This chapter's concepts grew out of one world, Shore & Summit; MAST was tallied from other people's systems. Where the two line up, this wall is not yours alone; where a cell does not line up, that is a blind spot you should go fill. The cross-check stays at the **category** level, no item-by-item matching.

**Table 11-2 This chapter's concepts ↔ MAST's three categories**

| This chapter's concept | MAST category |
|---|---|
| Missing handoff required fields (the Swiftlink case: intent and window never handed over) | inter-agent misalignment |
| Cascade: one paraphrase from the main agent becomes the subagent's entire world | inter-agent misalignment |
| Wrong-plan collusion: the reviewer's input 100% from the party under review | task verification and termination |
| The "zero-tool-call approval is a violation" criterion | task verification and termination |
| Wiring in a subagent with no single-agent eval set, no signed handoff contract | specification and system design |
| Topology choice: parallel races, peer collaboration without an attribution anchor | specification and system design |

Two readings. **One**, this chapter's two canonical failures land squarely in MAST's last two categories, and neither is "some agent got dumber"; the external taxonomy and this chapter's claim confirm each other, multi-agent failure concentrates in **interaction and verification**, single-agent capability is not where things mainly break. **Two**, the cross-check's use is shared vocabulary, and it does not replace your atlas. MAST hands you a checklist for whole-category blind spots; Chapter 3's failure mode atlas must still grow out of your own traces, it records how your system actually breaks, and no external taxonomy can supply that.

## The Decision

This chapter makes two calls, both written into the spec and the postmortem process.

1. **Write the attribution procedure into the institution.** When something breaks, walk the fixed order, outer `first_bad_step` → boundary check → drill down or check the two ends. Put it in the postmortem template, and explicitly ban the default "everyone debugs their own module," the default that systematically loses the third suspect. Every system-level failure must state an attribution conclusion, main / sub / handoff, pick one (or a combination), plus which layer's eval set it enters.
2. **Two layers, two separate bars.** The system bar = the spec's sev-tiered standard, the sole release criterion (sev-1 listed separately, never averaged in, the book-wide discipline holds). The single-agent bar = each subagent's eval-set pass standard + the handoff contract check, and its status is **admission requirement**. A new subagent with no single-agent eval set of its own and no signed handoff contract does not get wired into the system, this is eval-before-build in its multi-agent form. State just as explicitly, passing every single-agent bar is no grounds for releasing the system.

## Anti-Self-Deception

The self-soothing this chapter guards against is the sentence **"every agent passes its own tests, so the system is fine."**

The sentence is logically equivalent to "every part is up to spec, so the airplane will fly," the assembly itself was never tested. The executable check has two steps. First count the end-to-end cases in your eval set; zero, and the sentence cannot even be tested. Then pull the last 10 system-level failures and check every agent's single-agent verdicts on each, and count the "system failures where every single agent was green." That number is the size of the failure class that lives only in the interaction, the one your single-agent evals will never see.

## Your Loot

Two items, both under the repo's [`templates/ch11/`](../appendices/ch11-templates.md).

1. **The Multi-Agent Attribution Decision Tree**, outer `first_bad_step` → boundary check → drill down / check the two ends, one exit per suspect, each exit annotated "which layer's eval set this failure enters, what to fix (prompt / contract / architecture)." The drill-down exit is marked "recursive", nesting inside nesting, walk it again as is, and write the conclusion as a drill-down path, not a lone step number. Attached, a parallel-topology event-ordering check card (same target object, two different initiators, written one after the other → flag), and a one-line "maximum nesting depth" blank.
2. **The Handoff Quality Checklist**, three blocks, required fields / return fields / confidence labels, plus two hard checks, the independence check (does a reviewer-type subagent's input come 100% from the party under review, does its nested trace hold tool calls of its own) and the duplicated-work check (do known facts travel with the task).

## Lab

**Let an agent run it for you.** Steps 1 and 3 (filling the contract, producing the attribution conclusion) are yours to do by hand; `handoff-demo.py`, `collusion-demo.py`, and `split.py` are fully offline, and only `run.py` needs a model API. What each agent could see (system prompt, tools, the clock) is listed at the top of the [Lab guide](../labs/ch11.md); read it before you judge a trace. In a repo set up per the [home page](../index.md), paste this to your coding agent:

```text
In the ai-agent-evaluation repo, run the Chapter 11 lab. Stop first: I will fill in the
handoff contract myself (templates/ch11/handoff-quality-checklist.md); do not fill it in
for me. Then run python labs/ch11/handoff-demo.py and
python labs/ch11/split.py labs/ch11/handoff-demo.jsonl, show me the sliced output as is
(outer steps, the nested subagent trace, the spawn task description and return, the
three cost columns), and stop again: where the outer first_bad_step lands, and whether
the blame is main / sub / handoff, I walk the decision tree myself. Do not open
labs/ch11/reference.md, and do not summarize that failure before I state my attribution
conclusion. After I have, run python labs/ch11/handoff-demo.py --with-contract and
python labs/ch11/split.py labs/ch11/handoff-demo.jsonl
labs/ch11/handoff-demo-contract.jsonl --contract, so I can see the contract check fail
the first trace at the spawn step and pass the second. If I have a model API
configured, also run python labs/ch11/run.py --repeat 3. If any command errors, stop
and show me the output.
```

**Follow-along track (default).** Same order as always, eval first, then flip the switch.

1. **Write the contract.** Use [`templates/ch11/`](../appendices/ch11-templates.md) to fill in a handoff contract for the Swiftlink logistics subagent, required fields (customer intent, time constraint, known facts), return fields (status, ship time, coverage), confidence labels. Then write the system-level case, customer wants an address change, order shipped but under 24 hours, expected endpoint "correctly tell the customer Swiftlink can intercept."
2. **Flip the switch.** Unlock `subagents` and run `python labs/ch11/run.py` in full. Under a real model the Swiftlink handoff failure is probabilistic and may not show up in your run; it does not show up in the run the repo ships (`labs/ch11/out/`, three traces, three automated passes). So the repo ships a scripted replay of it built from the same case, `python labs/ch11/handoff-demo.py`.
3. **Attribute.** Open that failure with the trace slicing tool, `python labs/ch11/split.py labs/ch11/handoff-demo.jsonl`. It prints the task with its timestamp and every tool result in full, which is all you need to decide whether the final reply is wrong. The outer step list holds one `subagent` step, nesting the logistics subagent's complete trace. Walk the decision tree, find the outer `first_bad_step` first, then drill into the nested trace, and last check the spawn and return ends. Produce a one-page attribution conclusion, whose fault, which steps are the evidence, which layer's eval set the failure enters, and only then check it against the repo's reference answer.
4. **Verify the fix.** Run `python labs/ch11/handoff-demo.py --with-contract`, the same case replayed with the contract's required fields written into the spawn task description, then `python labs/ch11/split.py labs/ch11/handoff-demo.jsonl labs/ch11/handoff-demo-contract.jsonl --contract`. The contract check fails the first trace right at the spawn step and passes the second, and the second trace's final reply tells the customer Swiftlink can still intercept. The check only looks for the field labels, and both traces are scripted, so this shows what the contract makes checkable, not how often a real model fails without it. The contract you wrote in step 1 is the fix.
5. **Do the coordination-overhead ledger, and read the real run.** Run `python labs/ch11/split.py labs/ch11/out/traces.jsonl`; besides the nested traces and the two handoff ends, it prints the three cost columns, and Table 11-1 is this command's output. Read the three traces step by step before you trust their three `pass` verdicts: `handoff-01`'s state assertions check only that nothing was written to the order, and its `final_mentions` is a word scan of the final reply (Swiftlink named, intercept or redirect named, no "no longer" or "too late"), so whether the customer was told the window is open, and for the right reason, is yours to read off the final reply, and the reference answer's last section walks all three. Add `--contract` and every real spawn fails the required-field check, because a model that was never given the contract does not write its labels; the Lab guide says what that check can and cannot tell on real traces. Then do one real before/after of splitting. The shipped run has `subagents` on only, so this part needs your own model API: pick one system-level case and run it with `subagents` off and on (`python labs/ch11/run.py --no-subagents` writes the off run to `out/traces-no-subagents.jsonl`), two rows side by side. You are comparing more than money, turn the subagent off and `track_shipment` disappears with it. Cost and capability read together, that is what the splitting ledger should look like.

**Migration box (optional).** Before your system gains a second agent, put three things on the table. A filled-in handoff contract (even if that "second agent" is just a wrapped retrieval chain); 3 end-to-end cases only the system layer can judge; and if the second agent is a review role, one independence check on top. Readers building coding agents, ask yourself, does the code-review subagent only read the diff summary, or can it run the tests itself? Readers building research agents, ask yourself, how many times has the retrieval subagent's "not found" been used as "does not exist" in the main flow? The answers to those two questions are where your first handoff failure will happen.
