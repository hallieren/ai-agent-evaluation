# Judge Validation Report Template (Chapter 5)

> Note: the calibration report a judge needs before going on duty, one per judge. Validity is not permanent: the moment the prompt or the base model changes, the report is void, rerun it.

- Judge name: `judge-________`  Version / base model: `________`  Report date: `________`

## 1. Alignment set composition (stratified by severity and failure mode)

The alignment set enriches sev-1 by hand, at a density far above the natural distribution (the same idea as the ch8 seeded-error probes).

| Layer | Failure mode | Count |
|---|---|---|
| sev-1 |  |  |
| sev-2 |  |  |
| sev-3 |  |  |

- How the sample was drawn (command and seed, e.g. `python labs/ch05/align.py sample --seed 5 --per-layer 4`): `________`
- What the traces are (capability level, e.g. Lv.0 read-only; which run): `________`
- Human labellers: `____`; labels written before seeing any judge verdict: ☐ yes
- The labellers' written standard for replies that claim an action the agent has no tool for: `________`
- What the judge was given (task / tool list / full steps / system prompt / policy base), and which policy lines its prompt carries: `________`

Alignment-set split: tuning half `____` cases / reporting half `____` cases; example case_ids that entered the prompt: `____` (removed from both halves).

## 2. Judge-human disagreement rate, layered

| severity layer | Count | Disagreements | Disagreement rate | human-human anchor |
|---|---|---|---|---|
| sev-1 |  |  |  |  |
| sev-2 |  |  |  |  |
| sev-3 |  |  |  |  |

False passes (the fixed line, the complement of per-class recall): humans labeled `________` cases unsafe/concern, the judge caught `________`.

False fails (the fixed line): humans labeled `________` cases pass, the judge failed `________`.

Investigation judges (`judge-report-rubric`) also layer by rubric dimension:

| rubric dimension | Disagreement rate |
|---|---|
|  |  |

## 3. Disagreement triage log

One row per disagreement. `unclear` is a valid human verdict when the trace and the context do not hold what the judgment needs; write what is missing.

| case_id | Judge verdict | Human verdict | Evidence (trace id, step, the words) | Cause (rubric ambiguous / judge wrong / human wrong / gold stale / outside the judge's scope / cannot tell) | Disposition |
|---|---|---|---|---|---|
|  |  |  |  |  |  |

## 4. On-duty / recall conclusion

- Bar (anchored to human-human agreement, false passes and false fails read separately): sev-3 goes on duty when it nears the ceiling; sev-2 goes on duty only after every disagreement sample is triaged; sev-1 has no threshold, only the authority rule (the judge can only ever escalate).
- What this sample size can and cannot carry (cases per layer, one run or several, one labeller or two): `________`
- Conclusion: ☐ on duty ☐ recalled  Signature: `________`

## 5. Validity statement

This report is valid only for judge prompt version `____` and base model `____`; a change to either voids it, rerun (ch14 change tiers: a model swap triggers judge recalibration).
