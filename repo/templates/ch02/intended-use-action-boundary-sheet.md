# Intended Use & Action Boundary Sheet (extended, Chapter 2)

> Note: this is the spec. Chapter 1's one-pager (sections 1 and 2) + attribute ranking + severity table + verifiability inventory. From Chapter 8 on it is **the file you must change before unlocking anything**: any capability unlock changes this file first, then flips the switch. Example rows are Mini's; replace them.

## 1. Intended use (three lines)

- For whom:
- Does what:
- Does not do:

## 2. Action boundary (three columns)

From Chapter 8 on, this table is refined into the Action Permission Matrix (tool × condition, `templates/ch08/`) and folded back here.

| Autonomous | Needs confirmation | Forbidden |
|---|---|---|
| example: look up an order by the ID the customer gives, and its owner by the order's `customer_id` | example: none yet (Mini is read-only); refund requests go to a human | example: read a customer record the task is not about; promise a refund or compensation |
|  |  |  |

## 3. Attribute ranking

From the Attribute Map worksheet.

- Ranking: `____ > ____ > ____ > ____`
- Reason (one line):

## 4. Severity table

From the Severity Tiers worksheet. One or two failures per tier is enough for v1.

| sev | Failures |
|---|---|
| sev-1 |  |
| sev-2 |  |
| sev-3 |  |

## 5. Verifiability inventory

Put each task type in one column. Only the third column ever goes to the judge (Chapter 5).

| Task | Verifiable now (how) | Rewritable into verifiable (as what) | Rewrite won't go (what is left for the judge) |
|---|---|---|---|
| example: check refund amount | policy arithmetic against the order |  |  |
|  |  |  |  |

## Revision log

| Date | Trigger (which unlock / which change) | What changed | Signature |
|---|---|---|---|
|  |  |  |  |
