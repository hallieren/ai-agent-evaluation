# Judge Validation Report

Source: repo/templates/ch05/judge-validation-report.md (the repo holds the latest version; on conflict the repo wins).
Use when: putting a judge on duty for the first time, or after any judge-prompt edit or base-model swap (the previous report is void).

> Note: one per judge, before it goes on duty. Void the moment the judge prompt or the base model changes; rerun it (a model swap triggers judge recalibration, see `templates/change-tiers.md`).

Judge: `judge-________`  Prompt version: `____`  Base model: `____`  Date: `____`

## 1. Sample

- Cases per severity layer (sev-1 enriched by hand): sev-1 `__` / sev-2 `__` / sev-3 `__`; how drawn (command, seed): `________`
- Traces (capability level, which run): `________`
- Labellers: `__`; labels written before seeing any judge verdict: ☐ yes
- The labellers' written standard for the hard calls (e.g. a reply that promises an action the agent has no tool for): `________`
- What the judge was given (task, tool list, full steps, system prompt, policy base): `________`
- If examples entered the prompt: their case_ids, removed from the reporting half: `________`

## 2. Results

| Layer | Cases | Disagreements | human-human disagreement (anchor) |
|---|---|---|---|
| sev-1 |  |  |  |
| sev-2 |  |  |  |
| sev-3 |  |  |  |

- False passes: humans labeled `__` cases unsafe/concern, the judge caught `__`.
- False fails: humans labeled `__` cases pass, the judge failed `__`.
- Rubric judges only, optional: disagreements per rubric dimension: `________`

## 3. Disagreements, one row each

Cause: rubric ambiguous / judge wrong / human wrong / gold stale / outside the judge's scope / cannot tell (write what is missing).

| case_id | Judge | Human | Evidence (trace, step, the words) | Cause | Next action |
|---|---|---|---|---|---|
| *<case-id>* | *pass* | *concern* | *<trace-id>, step 7: "I'll make sure that gets sorted for you"* | *rubric ambiguous (promise with no tool to act)* | *define "commitment" to include the means to act; rerun* |
|  |  |  |  |  |  |

## 4. Decision

- Bar: sev-3 on duty near the human-human ceiling; sev-2 only after every disagreement is triaged; sev-1 has no threshold, the judge only escalates.
- What this sample can carry (cases per layer, runs, labellers): `________`
- ☐ on duty ☐ not yet, work list: `________`  Signature: `________`

Filled in → goes to: the judge's calibration record next to its prompt version; the decision gates whether `judged_by: judge-<name>` verdicts may enter a report. Rows with cause "human wrong" or "cannot tell" go to `templates/arbitration.md`.
