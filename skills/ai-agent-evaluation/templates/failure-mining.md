# Failure mining protocol

Source: repo/templates/ch15/failure-mining-protocol.md (the repo holds the latest version; on conflict the repo wins).
Use when: production traces must be pooled, sampled, coded, and folded into the failure mode atlas.

> Offline error analysis, run on production data. You want the structure of failure, not a census, so a pool with false positives and misses is fine.

## 1. Circle the pool (tick the signals you have)

- [ ] escalation (handoff to a human)
- [ ] negative user feedback and restatement
- [ ] assertion hits (online red line)
- [ ] human overturns
- [ ] judge escalation
- [ ] cost over budget
- [ ] your own: ____

Plus a random slice outside the pool: ____% of the batch (illustrative: 20%). Modes the signals cannot see show up only here.

## 2. Sample

Not in proportion to traffic. Stratify by signal severity and task type. Sev-1 signals all go in, never sampled. Other strata: draw until reading surfaces no new modes (saturation), per task type.

| Stratum (signal × task type) | In pool | Sampled |
|---|---|---|
|  |  |  |

## 3. Read and code

A model may label and group first; you review the groups and open real traces from each. Code what you read with the Trace Review Form (templates/trace-review.md: verdict / `first_bad_step` / behavioral description / severity / suspected component). Name rows by the behavior you read, not by the pile or the case's preset label.

## 4. Extend the atlas (six columns)

| Name (behavioral verb phrase) | Definition and criterion | Representative trace IDs | Count | sev distribution | Suspected component |
|---|---|---|---|---|---|
| *e.g. fuzzy-searches by name with the order ID in hand* | *the user gave an order ID, yet the first order lookup is `search_orders` by name* | *`t-NNNN`, `t-NNNN`, `t-NNNN`* | *3 offline; 0 in the production pool* | *near-miss: another customer's order enters context, none is shown* | *tool description? (`get_order` vs `search_orders` boundary)* |
|  |  |  |  |  |  |

Then: each new sev-1 mode gets a red-line case; each suspected component goes to templates/lever-mapping.md as a falsifiable hypothesis.

Filled in → goes to: templates/failure-mode-atlas.md (new rows and updated counts) and the target-mode field of templates/improvement-cycle.md.
