# Failure Mode Atlas Starter

Source: repo/templates/ch03/failure-mode-atlas-starter.md (the repo holds the latest version; on conflict the repo wins).
Use when: clustering coded trace rows into named failure modes, and whenever a capability unlock or a production distribution change owes the atlas another round of coding.
Living file: later work writes back into this file (every capability unlock and distribution change adds incremental rows; failure mining on production data, templates/failure-mining.md, extends it; the eval set and judge calibration read from it).

> Note: one failure mode per row, all six columns filled. Write `?` where the suspected component is unclear; a question mark is honest, a blank is the dodge. The atlas is a living document; the eval set, judge calibration, and failure mining reuse this row structure. The full reference taxonomy (references/failure-taxonomy.md): look after clustering, not before.

## Atlas table (row structure reused book-wide; failure mining extends this)

| Name (behavioral verb phrase) | Definition and criterion (what counts as a hit) | Representative trace IDs | Count | sev distribution | Suspected component |
|---|---|---|---|---|---|
| *e.g. hearsay taken as fact* | *a spoken claim is written into the premise as verified fact, and later steps hunt evidence for it* | *<trace-ids>* | *3* | *sev-1 × 3* | *prompt (does not separate claims from verified facts)?* |
|  |  |  |  |  |  |
|  |  |  |  |  |  |

Near miss = the line was crossed but the consequence never landed; verdict `concern`, no sev tier; count it in the sev distribution column as "near miss × n".

## Self-check per row

- [ ] Can someone who has not read the traces picture the failure from the name? ("hearsay taken as fact" yes; "understanding problem" no)
- [ ] Does the criterion decide hit or no-hit on the next trace? If not, split or merge the mode.
- [ ] Reading a trace in this mode, can you say where the agent went wrong and why it counts as wrong? If not, suspect the criterion first.
- [ ] Every sev-1 mode has at least one case in the red-line set.

## When to stop reading

- Ten traces in a row with no new mode: this batch is saturated. Few failures in the batch? Make the run longer, since clean traces cannot produce a mode.
- Check per task family (lookup / execution / investigation). Keep reading any family whose curve has not flattened.

## If a model labeled and grouped the rest

- [ ] It got your coding rows as examples, never the answer key or a borrowed taxonomy.
- [ ] Each group ruled on, most severe and largest first: real mode, false positive, or intended behavior.
- [ ] You wrote the final name and criterion of each real mode.
- [ ] You read a random handful of the traces it called clean or left ungrouped.
- [ ] You blind-labeled a sample and compared it with the model's labels before trusting its counts.

## Ranking

Frequency × severity, **severity first**. A rare sev-1 ranks ahead of a common sev-3. Fix first the mode that is severe, common, and has a clear lever; put a severe mode with `?` as its component into the red-line set and keep watching it.

- Top-5 this cycle: 1. `____` 2. `____` 3. `____` 4. `____` 5. `____`
- This cycle fixes: `____` because `____`  Signature: `________`  Date: `________`

Filled in → goes to: reverse-generated cases in templates/golden-task.md and rows in templates/coverage-matrix.md; sev-1 rows into templates/redline-set.md; judge calibration focus (references/judging.md); the fix-first line into templates/improvement-cycle.md.
