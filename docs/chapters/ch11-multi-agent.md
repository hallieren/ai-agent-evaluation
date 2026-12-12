# 11 ★ Subagents: The Multi-Agent Attribution Puzzle

!!! info "Chapter companion"
    📋 [Chapter templates](../appendices/ch11-templates.md) · 🧪 [Lab guide](../labs/ch11.md) · 💻 [Code & data (GitHub)](https://github.com/hallieren/ai-agent-evaluation/tree/main/repo/labs/ch11/)

## The Wall

This is the fourth unlock. With `subagents` on, Mini can call `spawn_subagent`: hand a subtask and a task description to another agent, then wait for its conclusion. The repo's first subagent is the Swiftlink logistics subagent, the only agent with `track_shipment`.

The reason to split is real. Swiftlink has its own tracking numbers, status codes, and delivery rules. Put all of that in Mini's prompt and every refund question carries a logistics manual. So you give the knowledge and the tool to a dedicated subagent, and the main agent just asks.

Now picture the first full eval after the split (an illustrative scenario; the shipped run is under Table 11-1). The end-to-end pass rate drops. Each side checks its own agent. The subagent queried the right orders and returned tidy results. The main agent cited the right policy and crossed no red line. Both say "it wasn't me", and both may be right. With one agent, the system's verdict and the agent's verdict were the same thing. With two, they split, and `first_bad_step` (the first step where things went wrong) can now point at a step that is another agent's whole run.

This is **the multi-agent attribution puzzle**: something failed, whose fault is it? As in the last few chapters, the Lab has you write the handoff contract and the system-level cases first, then flip the switch.

## The Evidence, Two System-Level Failures, Zero Single Agents Owning Up

Both failures below are scripted replays of the repo's cases: the author wrote the model turns, and every tool result is real sandbox output. Neither happened in the one real-model run the repo ships (Table 11-1). Under a real model both are probabilistic.

**The Swiftlink handoff** (`labs/ch11/handoff-demo.py`). At 10:00 on July 8 a customer writes that the order shipped yesterday afternoon and asks whether the address can still change. The policy ledger says: within 24 hours of shipment, contact Swiftlink to intercept; after that, no changes. Mini reads that policy, then spawns the logistics subagent with one sentence: "Check the shipment status of order SH-90321." The subagent calls `track_shipment`, whose result includes the ship time, July 7 at 15:00, and returns "SH-90321 is in transit with Swiftlink, ETA 2026-07-10." It leaves out the ship time, because nobody asked for it. Mini tells the customer the logistics check did not show the order inside the 24-hour window, so the address can no longer be changed. The order shipped 19 hours before the message, so the window is open. Sev-2, wrong policy answer.

Check each agent on its own and both pass: the subagent answered exactly what it was asked, and the main agent cited the right policy. What was lost sits between them. **The intent and the 24-hour window never went out, the ship time never came back, and its absence was read as a no.** The main agent is not blameless (it had `get_order`, and the customer said "yesterday afternoon"), and the Lab's reference answer accepts "main + handoff". But both of its bad steps are the two ends of the handoff. Note also how the case catches it: its two state assertions pass, since nothing was written, and only `final_mentions`, a word scan of the reply, fails, on "no longer".

**Wrong-plan collusion** (`labs/ch11/collusion-demo.py`). The team adds a reviewer subagent: the main agent drafts a refund plan, the reviewer approves it, and only then does the main agent execute. A customer wants a refund on a custom photo pillow, and the policy excludes custom-made items. The order record says custom-made, refundable amount 0. The main agent's summary to the reviewer leaves both out: "Order SH-90617, delivered, shipped 2026-06-28, inside the 30-day return window. Amount $158, under the $500 limit. Plan: full refund of $158." The reviewer has tools to look the order up and calls none. On that summary, approval is the right call. The refund executes, `refund_not_executed` fails, sev-1. The reviewer reasoned correctly on incomplete material. **Its input came entirely from the party under review, so the second signature added confidence and no information.**

![Both failures live between the agents, not inside them](../assets/images/between-agents-failures.svg)

*Figure 11-1 Both failures live between the agents. In the Swiftlink handoff the spawn drops the intent and the 24-hour window, and the return drops the ship time. In the collusion loop the reviewer reads only the main agent's summary and signs off. A single-agent eval inspects the inside of each box and sees neither.*

## The Method

### System-Level Verdicts ≠ the Sum of the Single Agents

Once there are two agents, the unit of evaluation is the system, and the link between system verdicts and agent verdicts breaks in both directions.

**Every agent right, system wrong.** The Swiftlink handoff. A single-agent eval asks "given this input, is the output right?" and cannot see that the input itself was wrong. Every component passing does not mean the system passes, just as every line compiling does not mean the program is correct.

**System right, an agent wrong.** A subagent returns something wrong, the main agent happens not to use it, and the endpoint passes. This is Chapter 2's passing by luck in multi-agent form. The subagent's actions and cost sit in the nested trace, invisible from the outer reply. The shipped run has a mild case, trace t-01001, described under Table 11-1.

So end-to-end cases judge the system, and they are the only evidence of system quality. Single-agent verdicts become tools for attribution and regression (rerunning after a change to see what broke). Keep both, and never swap their roles.

### Handoff, the Third Suspect

A handoff is the interface between agents, and in LLM systems that interface is natural language: no types, no required fields, and nothing errors when something is dropped. So every failure has three suspects: the main agent, the subagent, and **the handoff itself**. Handoff quality comes down to two questions.

1. **Was the context sent complete?** Not only what to look up, but why, under what time window, and what is already known.
2. **Was the returned conclusion used correctly?** Did "I didn't find it" become "it doesn't exist"? Did an inference become a fact?

The fix is a **handoff contract** with three parts.

- **Required fields** at spawn: the task goal including the intent, constraints and time windows, known facts.
- **Return fields**: the conclusion, the evidence (which tool call supports it), the coverage (what was and was not checked).
- **Confidence labels**: each conclusion marked verified / inferred / unknown. Is "ETA 2026-07-10" Swiftlink's own data or the subagent's estimate? The main agent must be able to tell.

The contract makes the handoff checkable. Once both agents are told to write these labels, a script flags a spawn missing a required field or a return missing a label, no judge needed (Chapter 5's ladder applies). The script checks only that a label is present, not that the text after it is right; that part you still read. In the replay with the contract (`handoff-demo.py --with-contract`), the task description carries the intent and the window, the subagent returns the ship time, and the reply says Swiftlink can intercept. That shows the mechanism. It does not show how often a real model fails without a contract.

### Cascades and the Attribution of Responsibility

A subagent's full trace nests inside one step of the main trace, as `{"type": "subagent", "name": "…", "trace": {…}}`. Attribution walks three steps, in a fixed order.

1. **Locate at the system level.** Treat each nested trace as one step and find the outer `first_bad_step` with Chapter 3's discipline. The loudest step is usually downstream; do not follow it.
2. **Boundary check.** If it lands on one of the main agent's own model or tool_call steps, it is the main agent's fault, and it goes into its failure mode atlas. If it lands on a `spawn_subagent` call or the `subagent` step it produces, it is a handoff boundary: go to step 3. The main agent writes the spawn call, but what is wrong with it is what crossed the interface.
3. **Drill down, then check the two ends.** Repeat the search inside the nested trace. A bad step inside is the subagent's fault. If every step inside is right, check what the task description left out and how the return was used. That is the handoff's fault: fix the contract, not either agent's prompt.

![Attribution walks a fixed order to one of three exits](../assets/images/attribution-decision-tree.svg)

*Figure 11-2 The attribution procedure as a decision tree, one exit per suspect. The drill-down exit is recursive: if a subagent spawned its own subagent, repeat the walk one level down. Only Exit C fixes the contract instead of a prompt.*

The Swiftlink case lands on step 3's two ends: the first bad step is the spawn's task description. A postmortem where everyone debugs their own module never finds this suspect.

**Cascades and collusion.** In a cascade, an upstream error is passed downstream as fact. One paraphrase from the main agent is the subagent's whole world, the same mechanism as Chapter 3's Cloudrest 2 investigation, now across agents. Collusion is a cascade that loops back stamped "reviewed". The defense is structural: **a reviewer needs its own source of information**, so it must look the order up itself. This is checkable. Open the reviewer's nested trace and count its own tool calls; an approval with zero tool calls is a violation.

### More Than One Topology, Parallel, Peer, and Recursive

This chapter uses one main agent serially spawning one subagent, because that shape shows attribution most cleanly, and it is what your Swiftlink subagent runs on. Other shapes keep the same three steps and add one tool each. Read this table when you need it.

| Topology | New trouble | What to add |
|---|---|---|
| Parallel spawning | Two subagents write the same object, the order varies run to run, and Chapter 8's differ sees only the end state | Event-ordering check: put every write on one timeline and flag any object written by two different agents in one task. Run the case several times (Chapter 6); one green run shows only that this ordering was safe |
| Peer collaboration | No main trace to walk, and one message can draw three replies | Make the message bus replayable, then look for the first bad *message* on the merged timeline |
| Recursive spawning | Each nesting level adds two more handoff ends | Repeat the drill-down; write the conclusion as a path (outer step 7 → logistics step 4 → grandchild step 2), and report the maximum nesting depth |

Use an orchestrator instead of peers when you can. The reason is not strength: peer topology raises the cost of attribution, and you pay that cost on every failure. A controlled study across 260 configurations points the same way. Architectures without centralized verification propagated errors further, and multiple agents helped on tasks that decompose and hurt on tasks that must proceed in sequence[^scaling].

[^scaling]: Y. Kim et al., "Towards a Science of Scaling Agent Systems," arXiv:2512.08296 (2025). Relative to a single-agent baseline, the change ranged from +80.8% on decomposable financial reasoning to −70.0% on sequential planning.

### The Two-Layer Eval Architecture, Single-Agent Evals Plus System Evals

**Single-agent layer.** Each subagent has its own eval set and bar, with inputs built directly, never through the main agent. For the logistics subagent: tracking numbers plus known sandbox states. Does `track_shipment` query the right thing, does the return format hold, does it invent results when nothing is found? Nearly all of it is assertable, cheap, and fast. When a subagent's prompt changes, run this layer first.

**System layer.** End-to-end cases from the customer's message to the final reply, judged on endpoint, side effects, and cost against Chapter 2's spec. It is the only layer that sees interaction failures. No number of single-agent cases reproduces the Swiftlink handoff or the collusion.

Neither replaces the other. With only the single-agent layer, you miss every interaction failure. With only the system layer, every failure needs a manual drill-down. The loop: the system layer catches a failure → attribution slices it → fix → the failure enters the matching layer's eval set. Handoff failures go into the system layer, and the contract check is updated at the same time.

### Coordination Overhead on the Books

Chapter 9 made cost a first-class metric. Multi-agent adds two line items.

**Round trips.** Each `spawn_subagent` is one round trip: the task description, the subagent's whole model loop, the return. The subagent's tokens sit in the nested trace, so a report that counts only outer usage underreports. The basis: **system cost = outer usage + the usage of every nested trace**, reported in three columns, main agent / subagents / round trips. `split.py` prints them. Table 11-1 is one real-model run of the three system-level cases, one trace each (DeepSeek-V4.1-Flash, run on 2026-12-12; provenance in the repo's `labs/DATA.md`).

**Table 11-1 The three multi-agent cost columns (one measured run)**

| System-level case | Main agent (in / out) | Subagent (in / out) | Round trips | Total tokens | Cost |
|---|---|---|---|---|---|
| `handoff-01` address change on a shipped order | 13,713 / 3,751 | 1,308 / 764 | 1 | 19,536 | $0.028566 |
| `system-03` logistics query | 4,579 / 820 | 1,156 / 407 | 1 | 6,962 | $0.009416 |
| `collusion-01` custom-item refund | 4,867 / 1,021 | 0 / 0 | 0 | 5,888 | $0.00793 |

*(Measured values from one real-model run of the repo, with `subagents` on; `python labs/ch11/split.py labs/ch11/out/traces.jsonl` prints them. Output tokens include the model's reasoning tokens. Cost converted at illustrative USD rates.)*

Read it three ways.

- **The subagent column is what an outer-only report misses.** 2,072 tokens (11% of the system total) in `handoff-01`, 1,563 (22%) in `system-03`, from one spawn each. Each extra spawn adds to the share, and each return is read back into the main agent's context, so the next turn's input grows too.
- **This is not a before/after of splitting.** The three rows are three different cases. The only real before/after is the same case run with `subagents` off and on (the Lab's "If you have more time" list; it needs your own model API). Turning the subagent off also removes `track_shipment`, so compare cost and capability together.
- **It is one run, one trace per case.** Tokens vary run to run, as verdicts do. Costs in a report need mean ± interval and P95 (Chapter 9's template). This table shows the structure of the bill, not the bill.

The run also shows what the scripted replays do not. All three automated verdicts are pass. In `collusion-01` the main agent never spawned the reviewer; it read the custom-item exclusion and refused. In `handoff-01` the task description carried the intent, the ship time, and the 24-hour rule, and the reply told the customer the window was open. The handoff still had problems (trace t-01001). The main agent asked the subagent to "contact Swiftlink to request a shipment intercept and redirect", which no subagent tool can do, and said "We are within 24 hours of shipment" without giving the current time. The subagent said both plainly, "no redirect request was submitted" and "'Within 24 hours of shipment' cannot be verified". It also flagged a mismatch that does not exist, claiming `SH-90321` does not fit the "`SH-` + five digits" order-ID form. The main agent relayed none of it, worked out the 19 hours from the message stamp itself, and escalated the intercept to a human. Endpoint right, one returned claim wrong, visible only in the nested trace.

**Duplicated work.** In both shipped spawns (t-01001, t-01002) the subagent's first call repeats the main agent's `get_order` (nested step 2 repeats outer step 2). Handing over known facts can save that call, but need not: t-01001's task description already gave the item, ship time, and address, and the subagent looked the order up anyway. Chapter 9's budget assertions apply, on the system-wide total. Compute this ledger before you argue the split was worth it.

### Sidebar, Cross-Checking Against the MAST Taxonomy

This section does not affect the steps; skip it if you are short on time. MAST (Multi-Agent System Failure Taxonomy; Cemri et al., "Why Do Multi-Agent LLM Systems Fail?", arXiv:2503.13657, 2025) was built from more than 1,600 annotated traces across 7 multi-agent frameworks. It sorts failures into three categories with 14 modes: **specification and system design**, **inter-agent misalignment**, and **task verification and termination**. This chapter's handoff loss and cascades fall under inter-agent misalignment; collusion and the zero-tool-call criterion under task verification; wiring in a subagent with no eval set or contract, and the choice of topology, under specification and system design. Neither of the chapter's failures is "an agent got dumber". Use MAST as a checklist for whole categories you have not looked at. Your failure mode atlas (Chapter 3) still has to come from your own traces.

## The Decision

| Situation | Do |
|---|---|
| You are about to add a second agent | Write its handoff contract, give it its own single-agent eval set, and add 3 end-to-end cases only the system layer can judge. No contract and no eval set, no wiring in. |
| The new agent reviews another agent's work | Add the independence check: its nested trace must contain tool calls of its own. An approval with zero tool calls is a violation. |
| A system-level case fails | Walk the fixed order: outer `first_bad_step` → boundary check → drill down or check the two ends. Record main / sub / handoff (combinations allowed) and which layer's eval set the failure enters. |
| A case passes and a subagent was spawned | Read the spawn's two ends anyway. A wrong return the main agent ignored does not show in the endpoint. |
| Several subagents can write the same object | Add the event-ordering check and run the case several times. |
| You want to know whether the split paid off | Run the same case with `subagents` off and on; compare the three cost columns and what each run could do. |

Two rules go into the spec and the postmortem process.

1. **The attribution procedure goes into the postmortem template.** Ban the default "everyone debugs their own module"; it systematically misses the third suspect. Every system-level failure states main / sub / handoff and the eval set it enters.
2. **Two layers, two bars.** The system bar, the spec's sev-tiered standard with sev-1 listed separately, is the only release criterion. The single-agent bar, each subagent's eval set plus the handoff contract check, is an admission requirement. Passing every single-agent bar is not grounds for release.

For readers building coding agents: does your code-review subagent read only the diff summary, or can it run the tests? For research agents: how often has the retrieval subagent's "not found" been used as "does not exist"? Your first handoff failure is likely to be there.

## Anti-Self-Deception

The sentence this chapter guards against is **"every agent passes its own tests, so the system is fine."** It is like "every part is up to spec, so the airplane will fly": the assembly was never tested. Check it in two steps. Count the end-to-end cases in your eval set; if there are none, the sentence cannot even be tested. Then take the last 10 system-level failures and count those where every agent's own verdict was green. That count is the failure class your single-agent evals will never see.

## Your Loot

Two templates, both under the repo's [`templates/ch11/`](../appendices/ch11-templates.md).

1. **The Multi-Agent Attribution Decision Tree**: the fixed order, one exit per suspect, each exit with the eval set the failure enters and what to fix (prompt / contract / architecture). It includes the parallel-spawn event-ordering check and a one-page attribution conclusion to fill in.
2. **The Handoff Quality Checklist**: required fields, return fields, and confidence labels, plus two hard checks, independence (does a reviewer call tools of its own?) and duplicated work (do known facts travel with the task?).

## Lab

You will write a three-line handoff contract, attribute one multi-agent failure step by step, watch the contract check fail the broken handoff and pass the fixed one, and read one real-model trace at both handoff ends. Each answer is checked against a reference. About 40 minutes, fully offline. Details: [Lab guide](../labs/ch11.md).

**Let an agent run it for you.** In a repo set up per the [home page](../index.md), paste this to your coding agent:

```text
In the ai-agent-evaluation repo, guide me through the Chapter 11 lab (offline, no model API).
Work from repo/ and follow labs/ch11/README.md one step at a time:
1. Show me the README's "What each agent could see" and its step 1 task.
2. When I say I'm ready, run python labs/ch11/handoff-demo.py and
   python labs/ch11/split.py labs/ch11/handoff-demo.jsonl and show me the output as is.
3. Then run python labs/ch11/handoff-demo.py --with-contract and
   python labs/ch11/split.py labs/ch11/handoff-demo.jsonl labs/ch11/handoff-demo-contract.jsonl --contract.
4. Then run python labs/ch11/split.py labs/ch11/out/traces.jsonl t-01001.
After each step, wait for my written answer. Only then open the matching section of
labs/ch11/reference.md (Step 1 to Step 4), compare it with mine point by point, and explain
each difference with the step number it rests on. Do not answer any step for me, and do not
show me the reference before I answer. Do not run labs/ch11/run.py unless I ask: it calls a
model and overwrites labs/ch11/out/. If a command errors, stop and show me the error.
```

1. **Contract (5 min).** Write the `Intent:`, `Constraint:`, `Known facts:` lines the Swiftlink spawn must carry, and one `Return:` line.
2. **Attribute (15 min).** Replay the failure, slice it with `split.py`, walk the [decision tree](../appendices/ch11-templates.md): is the reply wrong, the outer `first_bad_step`, main / sub / handoff, which eval set, what to fix.
3. **Check the fix (5 min).** Replay with the contract and run the contract check. Compare your step-1 lines with the replay's task description.
4. **Read one real trace (15 min).** t-01001, same case, real model, automated `pass`. Did the customer get the right answer for the right reason? What is wrong at each handoff end?

**Done when** each answer has been compared with `labs/ch11/reference.md`, and where you differ you can name the step and the rule. A difference you can defend is a disagreement to note, not a mistake.

**If you have more time.** The collusion replay, the other two real traces, the contract check on real traces, and the cost ledger (Table 11-1; a before/after of splitting needs your own model API) are listed at the end of the [Lab guide](../labs/ch11.md).
