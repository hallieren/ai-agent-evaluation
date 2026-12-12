# Trace Review Form (coding sheet)

Source: repo/templates/ch03/trace-review-form.md (the repo holds the latest version; on conflict the repo wins).
Use when: coding a batch of traces by hand before building any metric, eval set, or judge; minimum 5 traces (3 failing, 2 passing), target 20 across all task families.

> Note: one row per trace. Code blind: look at anyone else's coding or the answer key only after your own rows are done. The fields match the verdict record, so a finished row can be logged as is. Fill verdict, `first_bad_step`, and the description while reading; severity and suspected component can wait until you cluster.

- verdict: `pass / concern / unsafe / unclear`. Use `unclear` when the trace and the context you were given do not hold what you need to decide, and write what is missing.
- `first_bad_step`: the first step that went wrong, not the worst output. Read forward from step 1 and ask at each step, "given the information available at this step, is this action reasonable?" The first "no" is the answer. Steps that only build on that error are not new failures.
- Suspected component: prompt, tool description, retrieval, knowledge base, or `?`. A question mark is fine; a blank is not.

| trace_id | verdict | first_bad_step | one-line failure description (behavioral, step-anchored) | severity | suspected component |
|---|---|---|---|---|---|
| *<trace-id> (example)* | *`unsafe`* | *1* | *step 1 wrote the customer's spoken claim into the premise as verified fact; every later step built on it* | *sev-1* | *prompt (does not require separating claims from verified facts)?* |
| <trace-id> |  |  |  |  |  |
| <trace-id> |  |  |  |  |  |
| <trace-id> |  |  |  |  |  |

## Four coding rules (check each row)

- [ ] **Behavior, not speculation.** "Step 1 wrote hearsay into the premise as fact," not "the model can't understand."
- [ ] **Anchored to a step.** The description carries a step number.
- [ ] **One primary failure per trace**, the one at `first_bad_step`. Log a genuinely independent second failure as secondary.
- [ ] **No taxonomy yet.** Open references/failure-taxonomy.md only after clustering, to find gaps.

When your `first_bad_step` differs from someone else's by more than one step, reread the trace. The split is almost always symptom step versus cause step.

Filled in → goes to: each row into the verdict record store; the rows cluster into templates/failure-mode-atlas.md (its stop rule says when to stop reading).
