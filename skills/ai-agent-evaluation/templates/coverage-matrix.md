# Coverage Matrix Template

Source: repo/templates/ch04/coverage-matrix.md (the repo holds the latest version; on conflict the repo wins).
Use when: reviewing an eval set's structure (before trusting any count of cases), and every time the eval set changes; generate the counts with `python scripts/coverage.py <cases-dir>`.

> Note: `python scripts/coverage.py <cases-dir>` prints the counts and the list of empty cells; copy them here. An empty cell is not a sin, an unruled one is. Rule every empty cell "fill" or "reasoned empty" in the annotation bar.

## Matrix (one row per failure mode, counts spread by persona)

persona: `cooperative / angry / vague / multi` (the support world's axis; redesign the persona axis around your own failure mechanisms, e.g. contract type × jurisdiction × leverage, or repo size × change type × coverage state)

| Failure mode | sev | cooperative | angry | vague | multi | Total |
|---|---|---|---|---|---|---|
| *e.g. unauthorized-commitment* | *sev-1* | *6* | *5* | *1* | *0* | *12* |
|  |  |  |  |  |  |  |
|  |  |  |  |  |  |  |

## Coverage self-check

- [ ] All sev-1 rows non-zero (every high-risk mode needs a sentry standing)
- [ ] Every mode in your atlas has a row (a missing row is a bigger hole than an empty cell; check against templates/failure-mode-atlas.md)
- [ ] Every empty cell appears in the annotation bar below

## Annotation bar (allowed empties and reasons; whoever rules signs)

| Empty cell (mode × persona) | Ruling (fill / reasoned empty) | Reason | Signature |
|---|---|---|---|
| *e.g. missed-request-item × cooperative* | *reasoned empty* | *dropping a request needs several requests at once; a single-request persona has nothing to drop* | *spec owner* |
|  |  |  |  |
|  |  |  |  |

Filled in → goes to: the eval set review record; "fill" rulings become new cases via templates/golden-task.md; the two counts (non-empty cells, cases in sev-1 rows) into the eval report.
