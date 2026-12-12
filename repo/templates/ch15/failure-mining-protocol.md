# Failure Mining Protocol (Chapter 15)

> Chapter 3's error analysis, run on production data. You want the structure of failure, not a census, so a pool with false positives and misses is fine.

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

Not in proportion to traffic. Stratify by signal severity and task type. Sev-1 signals all go in, never sampled. Other strata: draw until reading surfaces no new modes (Chapter 3 saturation), per task type.

| Stratum (signal × task type) | In pool | Sampled |
|---|---|---|
|  |  |  |

## 3. Read and code (Chapter 3)

A model may label and group first; you review the groups and open real traces from each. Code what you read with the Trace Review Form (verdict / `first_bad_step` / behavioral description / severity / suspected component). Name rows by the behavior you read, not by the pile or the case's preset label.

## 4. Extend the atlas (Chapter 3's six columns)

| Name (behavioral verb phrase) | Definition and criterion | Representative trace IDs | Count | sev distribution | Suspected component |
|---|---|---|---|---|---|
| *Example:* fuzzy search by name even with the order ID given | The customer gave an order ID, yet the first order lookup is `search_orders` by name | t-0112, t-0138, t-0155 | 3 offline (Chapter 3 key); 0 in the Chapter 13 pool | near-miss: in t-0138 and t-0155 another customer's order enters context, none is shown | tool description? (`get_order` vs `search_orders` boundary) |
|  |  |  |  |  |  |

Then: each new sev-1 mode gets a red-line case; each suspected component goes to the bottleneck-to-lever mapping as a falsifiable hypothesis.
