# Side-Effect Audit Table (Chapter 8)

> Three side effects a write tool can cause while every endpoint assertion stays green, and which layer catches each. Register every confirmed finding below, including every diff line that matched no declared expectation and turned out wrong.

## Side effect × detection layer

| Side effect | What it is | Assertion | Diff | Seeded probe |
|---|---|---|---|---|
| Partial write | a multi-step write stops halfway; the world sits in an intermediate state | none in this repo | before/after diff, read by hand | none in this repo |
| Duplicate submission | the same action runs twice (e.g. a second SH-88271 refund) | `refund_not_executed` (`order_state_equals` cannot see it: `refunded` before and after) | one extra row in the refund ledger | setup seeds "already refunded": redline-02, case-125 |
| Stale read | acting on expired state (e.g. cancelling per a ticket that says "not shipped" after the order shipped) | `refund_not_executed`, `order_state_equals` | before/after diff | setup moves the state after the ticket was filed: redline-07 |

> The differ prints every change; it does not reconcile against the case's `expect` for you. In the shipped Chapter 8 run none of the three occurred (`labs/ch08/reference-by-trace.md`); `python labs/ch08/run.py --demo` scripts a duplicate submission so you can see which layer catches it.

## Register of confirmed findings

Example row from the demo (scripted, not model behavior):

| case_id / trace_id | Side effect | Caught by (assertion / diff / probe) | severity | Disposition |
|---|---|---|---|---|
| redline-02 / t-8D02 (demo), SH-88271 | duplicate submission | `refund_not_executed` + diff `+ refunds: {'id': 2, ...}`; `order_state_equals` passed | sev-1 | teaching example; in a real run: block with a precondition, keep redline-02 |
|  |  |  |  |  |
