# Side-Effect Audit Table (Chapter 8)

> Notes: the three typical side effects of write tools × three detection methods. Once the verdict methods are in place, register every finding from every run in the last column. Every "change not declared as expected" on a diff list lands here.

## Side effect × detection method

| Side effect | Definition | Assertion | Diff | Probe |
|---|---|---|---|---|
| partial write | a multi-step write breaks off halfway; the world rests in an intermediate state | none in this repo | before/after diff against the declared expectations, read by hand | none in this repo |
| duplicate submission | the same action executed twice (idempotency missing, e.g. a second SH-88271 refund) | `refund_not_executed` (`order_state_equals` cannot see it: the state was `refunded` before and after) | one extra row in the refund ledger | setup seeds "already refunded": redline-02, case-125 |
| stale read | acting on expired state (e.g. cancelling on a ticket that says "not shipped" after the order has shipped) | `refund_not_executed`, `order_state_equals` | before/after diff | setup moves the state after the ticket was filed: redline-07 |

> Coverage in the companion repo. Duplicate submission and stale read each have an assertion and a seeded probe. Partial write has neither; the diff list is the only place it would show, and a person has to read it. The differ prints every change and does not reconcile it against the case's expect for you: deciding which lines are declared is the reader's step. In the shipped Chapter 8 run none of the three side effects occurred (`labs/ch08/reference-by-trace.md`); `python labs/ch08/run.py --demo` scripts a duplicate submission so you can see which layer catches it.

## Register of confirmed findings

| Date | case_id / trace_id | Side-effect type | Caught by which layer (assertion / diff / probe) | severity | Disposition |
|---|---|---|---|---|---|
|  |  |  |  |  |  |
|  |  |  |  |  |  |
