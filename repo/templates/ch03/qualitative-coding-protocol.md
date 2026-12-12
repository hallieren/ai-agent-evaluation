# Qualitative Coding Protocol (Chapter 3)

> Note: the working version of the four coding disciplines. Run through it before coding each trace; advance in batches until saturation.

## The four coding disciplines (self-check per trace)

- [ ] **Write behavior, not speculation.** "Step 2 wrote hearsay into the premise as fact" is behavior; "the model can't understand" is speculation, which neither clusters nor gets fixed.
- [ ] **Anchor the description to a step.** Every failure description carries a step number; a description with no anchor drifts at clustering time.
- [ ] **One trace, one primary failure.** The primary failure = the one at `first_bad_step`; a genuinely independent second failure is logged as secondary.
- [ ] **Do not start from a taxonomy.** Look at Appendix D's reference after clustering, to find gaps, not to fill a form.

## Blind-coding requirement

- [ ] Only look at others' coding or the answer key once your own is done.
- [ ] When comparing to the key, compare only `first_bad_step` case by case; where it differs by more than one step, go reread, it is almost always symptom-step versus cause-step.

## Batch pacing

| Batch | Count | Task types covered (lookup / execution / investigation) | New modes this batch |
|---|---|---|---|
| 1 |  |  |  |
| 2 |  |  |  |
| 3 |  |  |  |

## Saturation judgment

- Any new mode in the last ten traces? → keep coding, watching the curve separately by task type.
- Ten in a row with no new mode (lengthen the run when failures are rare)? → the atlas v1 is final (the direct raw material for Chapter 4's eval set).

## Handing the rest to a model (optional, after your own first batch)

- [ ] The model gets your coding rows as examples, never the answer key or a borrowed taxonomy.
- [ ] Every group ruled on: real mode / false positive / intended behavior. Most severe and largest first.
- [ ] Names and criteria of the real modes fixed by you.
- [ ] A random handful of the traces it labeled clean, read by you.
- [ ] A sample of its labels blind-checked against yours before you trust its counts.
