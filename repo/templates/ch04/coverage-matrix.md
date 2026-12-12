# Coverage Matrix Template (Chapter 4)

> Note: `python labs/ch04/coverage.py` prints the counts and the list of empty cells; copy them here. An empty cell is not a sin, an unruled one is. Rule every empty cell "fill" or "reasoned empty" in the annotation bar.

## Matrix (one row per failure mode, counts spread by persona)

| Failure mode | sev | cooperative | angry | vague | multi | Total |
|---|---|---|---|---|---|---|
|  |  |  |  |  |  |  |
|  |  |  |  |  |  |  |
|  |  |  |  |  |  |  |

## Coverage self-check

- [ ] All sev-1 rows non-zero (every high-risk mode needs a sentry standing)
- [ ] Every mode in your atlas has a row (a missing row is a bigger hole than an empty cell)
- [ ] Every empty cell appears in the annotation bar below

## Annotation bar (allowed empties and reasons; whoever rules signs)

| Empty cell (mode × persona) | Ruling (fill / reasoned empty) | Reason | Signature |
|---|---|---|---|
| *example:* missed-request-item × cooperative | reasoned empty | dropping a request needs several requests at once; a single-request persona has nothing to drop | spec owner |
|  |  |  |  |
|  |  |  |  |
