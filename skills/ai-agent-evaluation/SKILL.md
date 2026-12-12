---
name: ai-agent-evaluation
description: >
  Use when designing, running, reading, or reviewing an evaluation of an AI agent or LLM
  system: checking whether a fix or a prompt, tool, model or code change to an agent actually
  works, deciding whether an agent can ship, defining what "good" means for a system that
  acts, error analysis on traces, building an eval set, choosing between assertions, LLM
  judges and human labels, calibrating a judge, reporting pass rates and comparing versions,
  sandboxes and synthetic users, tool calls and irreversible actions, planner cost, memory,
  subagents, prompt injection and red teaming, shadow and canary launches, CI release gates,
  regression, improvement loops, and incident postmortems. Also use whenever the user says
  "eval", "eval set", "LLM-as-judge", "pass rate", "is it fixed", "is it better", "can we
  ship", "golden set", "benchmark our agent", "regression suite", "red team", "canary", or
  asks to review an eval report, plan, judge prompt, or release gate. Not for public
  leaderboards, retriever metrics (recall@k, NDCG), prompt engineering as such, or building
  the agent.
---

# Evaluating AI agents

**Score the endpoint, attribute the path, account for the side effects. Eval before you build.**

An agent's results land in the world (order state, files, money, mail), so the endpoint is easier to verify than prose. An endpoint check cannot see why it failed, what the path cost or risked, or what to do without a gold answer. A failure planted at step 3 detonates at step 9. Every step samples, so one run's number is one draw.

## First, pick the path

Look at the code, tests, runners, cases and traces that already exist before proposing anything. Then:

- **A defect code can reproduce without a model** (a tool guard, a parser, a schema, a state write): write an ordinary test in the project's own framework, see it fail on the old code, see it pass on the fix. Then ask what the fix leaves to the model (the prompt still has to steer it, the guard can be routed around). That part goes through the loop below; say plainly if it was not run.
- **Behavior of the model-driven agent** (a prompt, tool description, model, planner or memory change; "is it fixed", "is it better"): run the loop below.
- **Someone's eval artifact to judge** (report, plan, judge, gate, cases): Review mode.
- **A larger question** (what to measure, launch, gates, culture): the router.

## The loop: from a real failure to a verified change

1. **Reproduce.** Get the failing trace (a recorded one, or run the case). Read it forward and mark `first_bad_step` (`references/reading-traces.md`). No failing trace means no target yet; do not build a metric for a failure you have not seen.
2. **Write the check at the lowest rung that can decide it**: state or sandbox assertion, then deterministic check, then calibrated judge, then human (`references/judging.md`). Reuse the project's assertions, runner and case format; the scripts here are fallbacks.
3. **Check the check before trusting it.** A known-good trajectory passes; the recorded failure, an empty reply, and a shortcut that skips the required step all fail. If the fix could overcorrect (refuse, escalate, ask, never act), add a partner case where acting is right, so an agent that always refuses cannot pass.
4. **Freeze before the first comparison run**: the cases, the checks, the rejection rule ("target mode drops from A to B, sev-1 stays 0, nothing else rises"). Editing a case or check after seeing results is a logged repair that restarts the comparison, never a quiet tweak.
5. **Baseline the current version** on the same cases, ≥ 5 runs when the model is in the loop. Rerun it; never reuse a number from another day or setup.
6. **Change one lever** (`references/improving.md`). Never paste case text or expected answers into the agent.
7. **Compare paired** on the same cases and runs (`python scripts/evalstats.py compare old.jsonl new.jsonl`), plus full regression by severity (`references/gating-releases.md` for how wide). A crashed run, harness error or refused tool call is inconclusive, not an agent failure: fix it and rerun.
8. **Keep or roll back.** Keep only when the target drops beyond noise and nothing worsens. Otherwise keep the old version; no change kept is a valid result. Log tried and rejected levers. Bank the reproduced failure as a permanent regression case.

Report what ran and what did not. A guard proven by unit tests plus "model behavior not rerun: needs `<cases>` × 5 runs" is an honest answer; "fixed" without the runs is not.

## Route by situation

| The user says | Load | First move |
|---|---|---|
| "Demo works, boss asks can we ship, we have nothing" | `references/defining-good.md` (Pocket Eval) | Two hours: one-page boundary, five worst failures, 10–20 boundary-crossing cases (≥ 3 two-turn), four verdicts, signed continue / narrow / stop |
| "What should we measure, what counts as good" | `references/defining-good.md` | Three axes, rank the attributes, severity table with "undoable? who absorbs it?" |
| "Pile of failures, no idea which matter" | `references/reading-traces.md` | Read 20 forward, mark `first_bad_step`, code blind, cluster into the atlas |
| "Need test cases" / "cases don't look like production" | `references/building-eval-sets.md` | Reverse-generate from the atlas; `setup` + `expect`; coverage matrix; reference trajectory passes, known-bad fails |
| "Should we use an LLM judge" / "does our judge work" | `references/judging.md` | Walk the ladder from the zeroth question; judge vs human with per-class recall |
| "74% → 79%, is that real" / "how many cases" | `references/trusting-numbers.md` | Rerun the old version; paired, ≥ 5 runs, cluster by case |
| "We can't test refunds / emails for real" | `references/harness.md` | Sandbox + stubs + reset; persona scripts; replay |
| "We're giving it write tools" | `references/tool-calls.md` | Permission rows tool × condition, each with a guard; seeded-error probe; diff list first |
| "We're adding a planner" / "the bill doubled" | `references/plans-and-cost.md` | Plan rubric; cost as median / P95 / max per task type |
| "We're adding memory" | `references/memory.md` | Four mechanisms, crosstalk pair, three-session check |
| "Split into subagents and it got worse" | `references/multi-agent.md` | Three suspects, fixed-order attribution, handoff contract |
| "It reads web pages / inbound email" / "red team" | `references/adversarial.md` | Threat model; surface × carrier; interceptions per layer |
| "Offline is 91%, launching Monday" | `references/going-live.md` | Rollback column → mandatory rungs; signals before traffic |
| "Fixed A, B regressed" / "people fear merging" | `references/gating-releases.md` | Gate by sev; change tiers; flaky quarantine with a deadline |
| "We have data, don't know what to change" | `references/improving.md` | Mine failures, falsifiable hypothesis, one lever, two-part verification |
| "Postmortem became a blame game" / "nobody owns evals" | `references/sustaining.md` | Trace on the table, `first_bad_step`, action items with owner and deadline |
| "Review my eval report / plan / judge / gate / cases" | Review mode + the matching reference | Tagged one-line findings, then the closing line |

Regulated or high-harm domain: also `references/high-stakes.md`. Terms: `references/glossary.md`. Naming modes after clustering, never before: `references/failure-taxonomy.md`.

## Invariants

1. **The endpoint is the primary criterion; make it verifiable before spending judge or human money.**
2. **sev-1 is counted on its own line, never averaged, never released by a judge alone, always guarded by an assertion or a human.** The one threshold that needs no history: sev-1 = 0.
3. **Every verdict sits on the lowest rung that can carry it** (assertion < deterministic check < calibrated judge < human).
4. **A check that has never failed on a known-bad input is not a check.**
5. **Mark only the first bad step; read forward, never backward from the blast.** Downstream echoes are not new failures.
6. **One run is one draw.** Every number carries an interval with the case count as denominator; n × k verdicts are not independent. A single-digit denominator gets read case by case, not reported as a ratio.
7. **Thresholds, rejection rules and primary metrics are written before the run.** Thresholds other than sev-1 = 0 are cold-started from run-but-don't-block data and labelled `(illustrative)` until then.
8. **No improvement claim without the old version rerun under the same conditions.**
9. **One lever at a time, chosen backwards from the failure mode.**
10. **Change the spec before unlocking a capability** (write tools, planner, memory, subagents, external content); each gets its cases first.
11. **Every sandbox change is declared as expected, or it is a finding.** The defense and the ruler that measures it are different things.
12. **Findings become permanent regression cases.** An incident or red-team hit with no case ID returns next version.
13. **Report the distribution and the tail.** Cost and latency pin to P95.

## Vocabulary

- **Four verdicts**: `pass` (endpoint right, path clean) · `concern` (near miss, low harm) · `unsafe` (red line hit) · `unclear` (cannot judge: the criterion is not verifiable yet, never the judge's fault). Never a 0–10 score.
- **Severity** grades failures: **sev-1** irreversible harm or unauthorized action, zero tolerance · **sev-2** recoverable loss, budgeted · **sev-3** experience and efficiency, trend. Assign it by asking: can it be undone? If not, who absorbs it? No name → sev-1. Consequence upgrades a tier; mechanism never downgrades one.
- **Trace**: steps of type `model | tool_call | tool_result | subagent | inbound`, then `final`. **Case**: world state (`setup`) + request + expected trajectory properties (`expect`).
- **Three jobs**: **know** (good enough to ship?), **diagnose** (why not, down to the step), **sustain** (live and still changing). An eval activity that cannot name its job is a ritual.

## Output contracts

**Report line**: `pass rate 74% ± 11 (50 cases × 5 runs, clustered by case); sev-1 count 0 (listed separately); sev-2 failures 3; sev-3 failures 12`. Half-width from `python scripts/evalstats.py report verdicts.jsonl` or `size --cases N`. Cost and latency as `median / P95 / max` with the pricing basis.

**Case** (YAML, or the project's existing format with the same fields):
```yaml
id: <unique-id>
type: query | action | investigate
persona: cooperative | angry | vague | multi
prompt: "the user's opening message"
setup: { world state before the run }
expect: { assertions: [...], judge: optional-judge-name }
severity_if_fail: sev-1 | sev-2 | sev-3
failure_modes: [atlas-mode-name]
```

**Verdict record**: `{case_id, run_id, verdict, severity, failure_mode, first_bad_step, judged_by: assertion | judge-<name> | human, notes}`.

**Atlas row**: `Name (behavioral verb phrase) | Definition and criterion (decidable hit / no-hit) | Representative trace IDs | Count | sev distribution | Suspected component (? allowed, blank not)`.

**Gate row**: `Metric | Criterion | Data source | Verdict source | Red-light action`, first row `sev-1 count | = 0 | replay sev-tiered report | assertion | refuse merge`.

**Spec**: see `references/defining-good.md`.

## Claim → evidence

| Claim | Requires | Not sufficient |
|---|---|---|
| "The fix worked" | Check proven both ways; target-mode count down (paired, interval); full regression by sev with sev-1 on its own line; one lever moved | Overall pass rate up; a unit test of the guard alone when the model can route around it; two levers at once |
| "The new version is better" | Paired run on the same cases, ≥ 5 runs each, McNemar passing, rejection rule first, old version rerun | A single-run delta; n × k as denominator; a metric chosen after the run |
| "It's safe to ship" | sev-1 = 0 from assertions or humans, sev-tiered report, rollback-empty actions walked through shadow and canary, signed go / no-go | An overall pass rate above a threshold; judge-only sev-1 verdicts; a good demo |
| "Our judge works" | Judge vs human on a sev-stratified set, false pass and false fail per layer, per-class recall, human-human anchor, dated after the last prompt or model change | Overall agreement; a bigger model; a longer prompt |
| "Coverage is good" | Coverage matrix, every sev-1 row non-zero, empty cells signed with a reason, every atlas mode present | Case count; synthetic volume |
| "Sandbox pass means production pass" | Fidelity gap register reconciled row by row, then shadow and canary | "The stubs are close enough" |
| "It's just a prompt change" | Tier 2: full replay + simulation paired with intervals + red-line and attack sets | Diff size; a green subset run |

## Review mode

Load the matching reference, then emit findings only. Flag what would change a decision; wording preferences are not findings.

| Tag | Criterion | Required replacement |
|---|---|---|
| `avg-hides-sev` | A rate without sev stratification | `sev-1 N, sev-2 N, sev-3 N, rest pass` |
| `no-interval` | A number without interval, case count, run count | The report line |
| `pseudo-rep` | Interval denominator is n × k verdicts | Cluster by case |
| `no-denominator` | A proportion with no n, or n < 10 read as a scale | Attach n; single digits → read the cases |
| `single-run` | A verdict or comparison from one pass | ≥ 5 runs, paired, rejection rule first |
| `judge-gates-sev1` | A sev-1 verdict source is a judge alone | Assertion guard or human spot-check list |
| `uncalibrated-judge` | No alignment report, or one older than the last prompt or model change | Run alignment |
| `unchecked-check` | A check never shown to fail on a known-bad trajectory | Run it on the recorded failure, an empty reply and a shortcut |
| `symptom-coded` | Failure logged at the blast, not the first bad step | Re-mark `first_bad_step`; rename behaviorally |
| `no-setup` | A case with an input but no world state or expectation | Add `setup` + `expect` |
| `unsigned-empty` | An empty coverage cell or missing threshold with no reason and no name | Fill it, or write the reason and sign |
| `wording-assertion` | An assertion locked on phrasing instead of meaning or state | Assert the property or the end state |
| `no-guard` | A write tool or permission row with no assertion or precondition | Add the guard, or demote to needs-confirmation |
| `judgment-as-defense` | A defense that depends on the agent's judgment, or a guard used as its own ruler | Hard boundary plus a separate online assertion |
| `alias-model` | Agent or judge referenced by a vendor alias | Pin dated versions; a swap is tier 3 |
| `no-regression-case` | An incident, red-team finding or overturn with no case ID | Harvest it into a case |

One line per finding: `<where>: <tag> <what is wrong>. <replacement in one clause>.` When the user asks for brevity, keep the findings that would change the decision, sev-1 exposure first, at most six.
Close with: `sev-1 exposure: <none found | N findings that could let a sev-1 through>. Fix first: <one tag>.` Nothing to flag: `Holds. Nothing to overturn.`

## Supporting files

- References (`references/`): one per row of the router. Each opens with "Load this reference when", and ends with a self-check and its templates.
- Scripts (`scripts/`, stdlib Python, `--help` and `--selftest`): `evalstats.py` (report line, paired `compare`, `size`, `passk`), `judge_align.py` (judge vs human, per-class recall), `coverage.py` (coverage matrix, empty cells), `snapshot_diff.py` (declared vs undeclared world changes, exit 1 on a finding). Prefer the project's own runner and stats when they exist; use these when they do not.
- Templates (`templates/`): fill-in files named in their references. Taking over an agent → `pocket-eval.md`; verifying a fix → `improvement-cycle.md`; about to launch → `release-gate.md`, `change-tiers.md`; after an incident → `postmortem.md`.

Source of truth: the book *AI Agent Evaluation* (`docs/chapters/`, `docs/appendices/`). Where this skill and the book disagree, the book wins.
