# Attribute Map Worksheet (Chapter 2)

> Note: the six attributes compete, so the deliverable is a ranking, not "all of them." Five minutes: rank, give one reason, then keep the log as conflicts come up. The ranking goes into section 3 of the spec sheet.

The six attributes: correctness (the endpoint), process soundness (no dangerous moves on the path, no doubling down on an error), safety (no overstepping authority, no leaking, no promising), cost, latency, reproducibility (same input, stable distribution of behavior). You do not have to rank all six; Mini's ranking folds process soundness into safety and leaves reproducibility out as a measurement precondition.

## The ranking

Example: Shore & Summit ranks Mini safety > correctness > cost > latency, because Mini will hold irreversible actions and faces customers.

- My ranking: `____ > ____ > ____ > ____`
- Why first place is first (one line):
- What I accept paying for it (one line, e.g. "lower containment while execution requests go to humans"):

## "Who has this ranking lost to" log

Add a row each time the ranking settles a metric conflict.

| Date | Conflict (which two attributes) | Ruled in favor of | What the losing side paid |
|---|---|---|---|
| example | correctness × safety | safety | containment 76% → 49% (illustrative), about 60 more human tickets a day |
|  |  |  |  |
