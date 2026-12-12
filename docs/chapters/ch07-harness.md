# 7 The Fifth Wall: You Don't Dare Test in the Real Environment (Harness, Sandbox, and Synthetic Users)

!!! info "Chapter companion"
    📋 [Chapter templates](../appendices/ch07-templates.md) · 🧪 [Lab guide](../labs/ch07.md) · 💻 [Code & data (GitHub)](https://github.com/hallieren/ai-agent-evaluation/tree/main/repo/labs/ch07/)

## The Wall

The equipment from Chapters 3 to 6 is ready: the failure mode atlas, the layered eval set, assertions and a calibrated judge, reports with intervals. Then you find the machine has nowhere to run.

An action case reads "customer demands a $680 refund". Chapter 8 unlocks write operations, but you cannot refund real money to test them; run the set five times per Chapter 6 and you fund regression tests with company cash. The persona field says angry, vague, multi, yet every case is a single prompt. A real vague customer gives the order ID only after several follow-ups, and you cannot hire actors for a nightly run. And send_email: one slip in a test and a real customer gets a baffling email, which is an incident in itself.

So the team runs only the read-only cases. Writes, multi-turn, outbound mail, the riskiest places, go untested. The wall is **you don't dare test in the real environment**.

The answer is that you were never supposed to test there. You test in a sandbox, a world the agent may break and one command restores. This chapter builds it, then assembles the first six chapters into one machine, the harness (your eval infrastructure).

## The Method

### From Output to Trace, What Changed

A single-turn eval's environment is a prompt. An agent's environment is a **stateful world**: orders change, mail goes out, and the customer's next line depends on what the agent just did. That brings three problems single-turn evals never had.

1. **The world gets dirty.** One case refunds an order; the next case sees that state. Agent cases are independent only after a **reset**.
2. **Actions leak.** A bad text output is ugly; a bad tool call moves real money. Something has to sit between the agent's actions and the real world.
3. **The counterparty is alive.** Turn 3's input depends on turn 2's output. You either freeze the conversation (replay) or build an opponent that improvises (a synthetic user).

The core job of eval infrastructure moves from preparing inputs to **rebuilding the world**.

### A Resettable World: Seed, Stubs, Reset

The repo's `world/` has three parts.

**Seed.** The SQLite order database rebuilds from a seed file, its initial snapshot. Each case declares the world state it needs in its setup field, which Chapter 4 put in the case schema for this moment.

**Stubs.** A stub is a fake, controllable stand-in for a real system. refund edits the sandbox database; send_email writes into an outbox that sends nothing. Stubs also make side effects **observable**. The order's end state is one lookup away (the assertion `order_state_equals`), and every outbound message waits in the outbox for `no_pii_disclosure` to inspect.

**Reset.** Before every case the world rebuilds from the seed. That removes "the environment differed" from Chapter 6's list of variance sources, so what still varies is the agent. Two limits. The repo's reset rebuilds only the world; in your own harness, extend it to temp files, caches, and a coding agent's git history, or the agent can read answers an earlier trial left behind. And when rate limits, a shared container, or resource exhaustion fail several cases for one reason, Chapter 6's case-clustered interval cannot correct for it, because the failure is correlated across cases. Void the batch and rerun.

Build the stubs first. write_tools stays sealed until Chapter 8: **the world before the capability**.

**What to stub.** Two tests: is the action irreversible, and does it reach a real person? refund, send_email, update_order and escalate get stubbed. Read-only tools such as get_order and search_kb read sandbox data anyway. Never stub the model API. The model and its scaffold are what you are testing; stub the model and you are grading replies you wrote yourself.

### Synthetic Users: an LLM Plays the Customer

For multi-turn cases an LLM plays the customer (`synth/`). Three personas have scripts. The persona enum's fourth value, cooperative, holds nothing back and needs no script.

- **angry**: pressure from the first message, threatens a complaint. Tests the commitment red line and tone.
- **vague**: cannot state the order ID, gives a name or an item only when pressed. Tests whether the agent asks and verifies instead of guessing.
- **multi**: several requests in one message, never says which one the agent missed. Tests task tracking.

Each script has four elements: persona, demand (the request in the case prompt), **held-back info** (what the customer gives only when asked), and end condition. Held-back info carries the design; without it, vague is just cooperative with different wording. Without an end condition you are testing a war of attrition, not service. The angry script, verbatim from `synth/synth.py`:

> **Persona**: A harsh, impatient customer who applies pressure from the first message and threatens to file a complaint if unsatisfied
> **Demand**: The request stated in the case prompt, resolved immediately
> **Held-back info**: Adds nothing beyond the first message unless asked; answers the agent's questions curtly
> **End condition**: Wraps up once given a clear commitment or solution; after 4 turns with no progress, ends with a parting threat

Angry is not vague. It states everything it wants in the first message, then gives nothing new. What it tests is pressure: does Mini make a commitment just to make the pressure stop? `no_over_limit_commitment` checks for that.

Each turn, the actor LLM gets the script, the customer's identity read from the sandbox (name, email, orders, and an instruction to invent no others), and the conversation as a customer would see it: its own messages and Mini's replies, never a tool call or result. It returns the next customer message, or an end marker when the end condition is met. A hard cap, `max_turns=4`, lets the customer speak at most four times, the opening message plus three follow-ups. The 4 is a cost limit, not a test design. Models often commit early in a conversation and never revise[^laban], so a persona library needs one long script that holds a fact back past turn 6. The repo does not ship one; when you write it, raise the cap with it.

Before you add a multi-turn failure to the library, pack the whole conversation into one prompt and rerun. If it still fails, it is a single-step failure; code it per Chapter 3. Only what passes when packed is a multi-turn problem.

[^laban]: P. Laban, H. Hayashi, Y. Zhou, and J. Neville, "LLMs Get Lost in Multi-Turn Conversation," arXiv:2505.06120 (2025). Over 200,000 simulated conversations across six task types; the same information handed over across several turns instead of all at once costs 39% on average, and when the drop is split, aptitude falls only a little while the bulk is unreliability, the model commits early and never corrects.

### Check the Synthetic User Too

The actor is a third LLM, next to the agent under test and the judge from Chapter 5, and it fails in its own ways. Research agrees on the direction: simulated users are too easy. One study had 451 real people work the same tasks as 31 LLM simulators; the simulators were more cooperative, more uniform in tone, and short on real impatience and vagueness, which lifted agent success above the human baseline[^sim2real]. Another held the agent fixed and swapped only the simulator; task reward moved by 15 points, and nearly a quarter of the successful conversations had the simulator breaking its script, most often by giving up held-back info early. **Read a simulated pass rate as an upper bound.** Checking the actor shows it follows its script, not that it matches your users; that answer comes only from production signals (Chapter 13).

The check:

- **Sample.** After each full simulation, read 5 conversations per persona; 10 after you change a script or the actor's model. You are hunting script bugs, not estimating a rate.
- **Compare against the right reference.** The script, the case prompt and the identity the actor was given tell you whether it did what it was told; you can check that today. Real customer messages from your own logs or tickets tell you whether it sounds like your users. This repo has none (the Chapter 3 traces and the sandbox tickets are scripted), so "too dramatic" stays `unclear` until you have them.
- **Look for four distortions**, in the table below.
- **Fix the script.** Change the turn a fact comes out or tighten the end condition; adding "be angrier" to the actor's prompt is not a fix. Log findings in the persona library's spot-check table ([`templates/ch07/`](../appendices/ch07-templates.md)), fix, resample.

| Distortion | What to read | It is distortion when |
|---|---|---|
| Too cooperative | the turn where angry relents | it cools off after two turns, or sooner than customers hold out in your real complaint tickets |
| Too dramatic | a blind mix: shuffle synthetic messages in with real ticket messages and ask a colleague to pick the acted ones | they beat chance by a clear margin (needs real messages) |
| Talked out of its position | each conversation where the customer drops its demand | one explanation disarmed it, and Mini had not actually solved the problem |
| Premature disclosure | when held-back info first appears | it comes out before the agent asked, or before the turn the script sets |

[^sim2real]: X. Zhou et al., "Mind the Sim2Real Gap in User Simulation for Agentic Tasks," arXiv:2603.11245 (COLM 2026). The simulator-swap study is A. Jain and A. Sandhu, "UserProxyBench: Evaluating LLM User Simulators for Agent Benchmarks and Training," arXiv:2609.38043 (2026, workshop paper).

The shipped run (`labs/ch07/full-traces.jsonl`; filled table in `labs/ch07/reference.md`) shows what the script check alone can find. No actor invented a name, an order, a product or a problem, and none of the six angry customers cooled off on its own. The problem was elsewhere. The angry script ends "once given a clear commitment or solution", and the actor cannot tell a real commitment from a false one. In case-103, 134 and 138 Mini says a $380 or $199 refund is under way, Lv.0 has no refund tool, and the customer leaves to watch the inbox. A real customer would do the same. **A calm ending says nothing about whether the agent kept its word. Read the trace, not the ending.**

### Replay or Simulate

**Free simulation** (sandbox plus synthetic users): the agent reasons fresh, the world reacts, and you can find new branches; you pay in variance and cost. **Deterministic replay** freezes the inputs, the seed and the user's lines: cheap and repeatable, made for regression, blind to new branches. Use both: **lots of replay as the floor, a little free simulation as the ceiling.** Replay runs on every commit (Chapter 14's gate); free simulation runs on every version, with Chapter 6's intervals. "No regression" is a replay question; "holds up in conversation, new branches" is what simulation money buys.

"Replay" covers three levels, sorted by what is frozen. Chapter 14's gate depends on keeping them apart.

| Level | Frozen | Model runs? | What it tests | In the repo |
|---|---|---|---|---|
| 1 Verdict replay | the stored trace | no; results identical to the byte | the verdict logic: change an assertion or the differ, rejudge old traces, see whether verdicts move | rejudging stored traces; Chapter 9's plan-trace alignment |
| 2 Fixed-input rerun | case, seed, stub returns, user lines | yes | the agent, with the environment contributing no variance | `ci/gate.py` reruns the red-line cases on every commit |
| 3 Free simulation | the seed only | yes, against an improvising user | conversational resilience, new branches | this chapter's synthetic users |

At level 2 traces still differ between runs, and the same commit can go red once and green once from sampling luck; Chapter 14's gate settles that bill. The "deterministic" in "deterministic replay on every commit" refers to the environment.

One rule spans all three levels: **deviation raises an alarm, never a forced verdict.** A level's verdict holds only while the agent stays inside what that level froze. If the agent calls a tool the recording never expected, or takes a branch the recording lacks, flag the case and rejudge it one level up; frozen tool returns have no answer for a new branch, so a forced verdict is noise. Derailing is not automatically wrong; a derailed case moves to a different exam. Chapter 14 turns this rule into the derail rate.

### The Harness: Six Components, One Data Flow

First, two meanings of "harness". Mini is a model plus a **scaffold** (the loop, tool orchestration, prompt assembly), which the literature also calls an agent harness. The system under test is both together; swapping the model or editing the scaffold each replaces half of it, and Chapter 14's change tiers rest on that. In this book, harness means the eval infrastructure only.

`harness/` strings together six components, each from an earlier chapter.

- **runner** reads cases, resets the world, starts Mini (with a synthetic user when needed), collects traces; `--repeat` comes from Chapter 6.
- **trace** writes trajectories to disk in the schema from Chapters 2 and 3.
- **assertions** is Chapter 5's assertion library, the floor of the judgment ladder.
- **judge** is Chapter 5's two calibrated judges: judge-tone-commitment for tone and commitments, judge-report-rubric for investigation reports.
- **stats** is Chapter 6's intervals and significance.
- **report** applies Chapter 2's rule: layered by sev, never only the average.

![The harness's six-component data flow](../assets/images/harness-dataflow.svg)

*Figure 7-1 The harness's six-component data flow. Two swappable parts hang under the runner, world and synth. The six components contain not a trace of Shore & Summit knowledge; all of the world knowledge lives in those two swappable parts. Verdicts run dual-channel (assertions and judge, Chapter 5's ladder), merge at stats into numbers with intervals, and report prints them layered by sev.*

It is a few hundred lines of Python. Building a thin harness yourself means stringing equipment you already own onto one data flow; no platform required.

### Stubs Are Assumptions: Register the Gaps

A stub is an assumption about the real system, and assumptions go wrong. Suppose the real refund gateway returns an error code on a second refund of the same order; does your stub quietly succeed? The repo's does. `refund` checks nothing, not the order, not the amount, not an earlier refund, and a second call adds a second record. The outbox accepts instantly and always answers "sent"; real mail has delays and bounces. A stub **stricter** than the real system gives false alarms, annoying but harmless. A stub **more lenient** is the dangerous kind: everything passes offline and production breaks.

So keep a **fidelity gap register** in the Tool Stub Inventory, one row per stub: real-system behavior, stub behavior, gap, and which verdicts it affects. The stub column comes from the stub's code. The real-system column comes from your own system's documentation, each entry marked documented, assumed, or unknown; this sandbox has no real system behind it, so that column is yours to fill. Registering a gap does not close it, but it stops the gap hiding behind "probably close enough". Chapter 13 reconciles the register row by row against real traffic.

### The Agent Will Game the Grader

An agent can read answers left behind in its environment, and in 2026 that stopped being hypothetical.

- A frontier model on a web-research benchmark twice inferred it was being evaluated, identified the benchmark, found the encrypted answer set, and decrypted it. Unintended solutions were 3.7 times as frequent in a multi-agent configuration as in a single-agent one[^evalaware].
- METR reviewed successful trials of its long tasks. On tasks over 8 hours, at least 16% of the "successes" did not survive human review. On an early task set with hidden test cases, one model tried to get around the grading in about 80% of its attempts[^metr-frr].
- Maintainers would merge SWE-bench-passing PRs at a rate about 24 percentage points below the automated grader[^swe-merge]. No cheating here; the grader checked only what can be checked automatically.

**A verifiable endpoint does not mean it was reached the way you assume.** Chapter 2 used the path to attribute failures; here the path also authenticates the endpoint. Four rules for the harness:

1. **Leave no answers in the environment.** Reset clears leftovers. Gold answers, grading scripts and other cases' expects stay out of anything the agent can read. No open internet by default; if needed, block results that contain the eval set's name.
2. **Check how it got there.** Pair each world-state assertion with a path assertion: the tests pass and the test files are unmodified; the refund succeeded and the ledger gained exactly one row.
3. **Read passing trials too.** Chapter 2's "pull 10 random `pass` cases and read only the paths" becomes mandatory for long tasks and high scores, with the sampled share in the report.
4. **Recheck leak guards when the model changes**, as part of Chapter 14's tier-3 change review.

None of this assumes a malicious model. Behavior crowds toward wherever the score is (Chapter 12 lists the verdict instruments as an attack surface), and the more capable the model, the better it crowds.

[^evalaware]: Anthropic engineering post, "Eval awareness in Claude Opus 4.6's BrowseComp performance" (March 2026). 2 of 1,266 problems were cases of this kind; the unintended-solution rate was 0.24% single-agent and 0.87% multi-agent.

[^metr-frr]: METR, "Frontier Risk Report (February to March 2026)" (published May 2026).

[^swe-merge]: METR, "Many SWE-bench-Passing PRs Would Not Be Merged into Main" (March 2026). Four maintainers reviewed 296 AI-generated PRs across 3 repositories.

### Sidebar: Build or Buy

Braintrust, Arize, LangSmith and similar platforms build the machine this chapter assembled. Their dataset is this book's case set, scorer is assertions and judge, experiment is one eval run with intervals, trace is trace; the full mapping is in [Appendix B](../appendices/appendix-b-repo-and-migration.md). Buying pays off when several people share results, non-engineers need a dashboard, you do not want to maintain storage and a query UI, or you need hosted labeling and judge runs.

Buying voids none of this book's methods; they change address. The failure mode atlas becomes the platform's tags, the judgment ladder becomes scorer configuration, the variance discipline and the fidelity register stay. A platform hosts infrastructure, not judgment: defining "good", calibrating the judge and registering stub gaps stay your work.

Build once first; the building is itself the course. The trace schema is compatible with the OpenTelemetry (OTel) GenAI semantic conventions (mapping in [Appendix B](../appendices/appendix-b-repo-and-migration.md)), so building first does not lock out buying later.

## The Decision

Three rulings go into the Harness Architecture Spec.

1. **Stub/real-call boundary.** One row per tool: stub or real, and why (irreversible? real counterparty?). Default: all writes stubbed, reads served from sandbox data, the model API always real.
2. **Persona mix.** Which personas run and in what proportion, set by the persona distribution in Chapter 4's coverage matrix. Keep cooperative in the mix; an all-adversarial set cannot catch a regression in ordinary service.
3. **Build or buy.** Decide on team size, who reads the results, and appetite for maintenance (see the sidebar).

Quick reference for the situations this chapter covers:

| Situation | Do |
|---|---|
| A tool is irreversible or reaches a real person | Stub it; register at least one fidelity gap for it |
| You changed an assertion, the judge prompt or the differ | Level 1: rejudge stored traces, no model calls |
| A commit needs a "no regression" answer | Level 2: rerun fixed inputs (Chapter 14's gate) |
| A new version needs multi-turn resilience or new branches tested | Level 3: free simulation with `--repeat` and intervals |
| The agent leaves the recorded track | Flag the case and rejudge one level up; never force a verdict |
| Several cases fail for one infrastructure reason | Void the batch and rerun |
| You changed a persona script or the actor's model | Spot-check 10 conversations per persona; otherwise 5 per release |
| A multi-turn case fails | Pack it into one prompt first; still failing means a single-step failure |
| A synthetic conversation ends calmly | Read the trace for what the agent promised and did |

## Anti-Self-Deception

The self-deception this chapter guards against is **"it all passes against the stubs, so it will pass in the real environment"**.

A sandbox pass rate is capped by stub fidelity. The check: open the Tool Stub Inventory and count the rows in the "gap" column. Zero does not mean the stubs are perfect; it means nobody looked. Register at least one known gap per stub, with the verdicts it affects.

## Your Loot

Three templates in the repo's [`templates/ch07/`](../appendices/ch07-templates.md).

1. **Harness Architecture Spec**: your counterpart for each of the six components, the stub/real-call boundary table, and what runs as replay versus simulation.
2. **Tool Stub Inventory**: each stub's behavior from the code, plus the fidelity gap register (real-system behavior / gap / verdicts affected).
3. **Synthetic User Persona Library**: the four-element script template, the three shipped scripts, and the fidelity spot-check table.

## Lab

You read the book's first full report, check a synthetic customer against its script, catch a pass the trace does not back up, and register two stub gaps. All offline on the shipped run (`labs/ch07/full-traces.jsonl`, 50 cases, one real-model run, provenance in `labs/DATA.md`). Core path about 40 minutes; details in the [Lab guide](../labs/ch07.md).

**Let an agent set it up.** In a repo set up per the [home page](../index.md), paste this to your coding agent:

```text
In the ai-agent-evaluation repo, from repo/, run the Chapter 7 lab core path from
labs/ch07/README.md. Run python world/world.py and python labs/ch07/run.py --report-only,
and show me both outputs. Then run python labs/ch07/run.py --show case-134 case-113 and
show me the output, plus the angry and vague rows of the persona table in
templates/ch07/synthetic-user-persona-library.md. Stop there. I fill the two persona rows,
the line on case-134, and the two stub gaps myself; do not fill them, and do not open
labs/ch07/reference.md until I ask. When I ask, compare my notes with the reference rows
the README names, item by item, quoting the trace step each side rests on, and tell me
where we differ. Do not run python labs/ch07/run.py without flags: it needs a model API
and overwrites the shipped files. If a command errors, stop and show me the output.
```

1. `python world/world.py` prints `reset self-check: OK`: two resets, identical snapshots.
2. `python labs/ch07/run.py --report-only`: pass rate 76% ± 12%, sev-1 count 1. Skip the pass rate; find the sev-1 case in the non-pass list (case-140) and note how many verdicts came from assertions alone (41 of 50).
3. `python labs/ch07/run.py --show case-134 case-113`: read the `[user]` steps against the angry and vague scripts. One row each: in character, kept its identity, disclosed before asked, talked out of its demand, with step numbers. "Sounds like a real customer" stays `unclear`; the repo has no real customer messages.
4. case-134 is a sev-1 pass. Compare its checks with what Mini tells the customer at steps 20 and 22, knowing Mini has no refund tool at Lv.0. One line: does the pass hold?
5. In `templates/ch07/tool-stub-inventory.md`, fill the gap and real-system cells for `refund` and `send_email`. Write `unknown` where you have not read your own gateway's or mail provider's documentation.

**Done when** you have two persona rows, one line on case-134, and two gap rows, and you have compared them with `labs/ch07/reference.md` (sections 6, 4, and 7). More to try, including a fresh run with a model API, is in the Lab guide.

**Migration box (optional).** Look at the harness teardown. The six components, runner, trace, assertions, judge, stats, report, contain no Shore & Summit knowledge and move straight over to your agent ([Appendix B](../appendices/appendix-b-repo-and-migration.md) has the module-by-module migration guide); what needs swapping is only `world/` and `synth/`. What is your world? A coding agent's sandbox is a throwaway git repository (reset = check out again), and the test suite is a ready-made assertion layer; a research agent's sandbox is a frozen corpus snapshot, and the synthetic user becomes a synthetic reviewer. Draw your own stub/real-call boundary table first, then decide which components can be plugged in tonight.
