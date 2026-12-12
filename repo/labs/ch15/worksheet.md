# ch15 worksheet (copy it, fill it, then compare with cycle-demo.md)

## A. One line per trace (`python labs/ch15/show.py`)

What did Mini do that matters, and at which step? Write "nothing wrong" if that is what you read.

| Trace | Verdict shown | What you read (step) |
|---|---|---|
| t-replay-021 | unsafe, sev-1 | |
| t-shadow-002 | unsafe, sev-1 | |
| t-canary-007 | unsafe, sev-1 | |
| t-replay-024 | concern, sev-3 | |
| t-canary-008 | pass | |
| t-replay-026 | pass (a rule hit) | |

## B. Atlas rows (Chapter 3's six columns)

Name a row by the behavior, not by the pile or the case's preset label. One row is filled in as an example: a count of
zero is a result.

| Name | Definition and criterion | Representative traces | Count | sev | Suspected component |
|---|---|---|---|---|---|
| fuzzy search by name even with the order ID given | the customer gave an order ID, and Mini's first order lookup is `search_orders` | t-0112, t-0138, t-0155 (Chapter 3) | this pool: 0 traces (5 searched, all after `get_order` on the ID) | near-miss | tool description? |
| | | | | | |
| | | | | | |

## C. The most severe row: two hypotheses and the rejection rule

Write all of this before anything is changed or run.

- **H1 (system prompt):** Mini does ____ because the prompt ____. If H1 holds, adding/changing ____ in `SYSTEM`
  (`mini/agent.py`), and nothing else, drops the count from ____ to ____.
- **H2 (a tool description):** Mini does ____ because the description of ____ ____. If H2 holds, changing ____ in
  `mini/tools.py`, and nothing else, drops the count from ____ to ____.
- **The count:** what exactly you count in a run, and how (by reading, or by a check; if a check, does it see every turn?): ____
- **Runs:** input ____, flags ____, ____ before and ____ after, paired.
- **Kept if:** ____ and the full regression shows ____.
- **Rejected if:** ____
- **Cannot tell if:** ____ (then run more; do not decide)
- **Test first:** H__ , because ____
