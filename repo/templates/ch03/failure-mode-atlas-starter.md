# Failure Mode Atlas Starter (Chapter 3)

> One failure mode per row, all six columns filled. Write `?` where the suspected component is unclear. The atlas is a living document; Chapters 4, 5, and 15 reuse this row structure.

| Name (behavioral verb phrase) | Definition and criterion (what counts as a hit) | Representative trace IDs | Count | sev distribution | Suspected component |
|---|---|---|---|---|---|
| hearsay taken as fact (example) | a spoken claim is written into the premise as verified fact, and later steps hunt evidence for it | t-0117, t-0160 | 3 | sev-1 × 3 | prompt (does not separate claims from verified facts)? |
|  |  |  |  |  |  |
|  |  |  |  |  |  |
|  |  |  |  |  |  |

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
