# Tool Stub Inventory (Chapter 7)

> Notes: a stub is an assumption about the real system's behavior, and assumptions go wrong. One row per stub, fidelity gaps registered one by one. Registering a gap does not remove it, it just keeps it from hiding behind "it's probably close enough". This table gets reconciled row by row at ch13's replay rung (confirmed / refuted / no evidence).

## Stub behavior + fidelity gap register

The "stub behavior" column is read off the stub's code. For the repo's stubs the facts below come from
`mini/tools.py`. The "real-system behavior" column is **yours to fill, from your own system's
documentation** (payment gateway, mail provider, order service). This repo has no real system behind
it and no source for that column. Mark each entry `documented` (with the document), `assumed`, or `unknown`.

| Tool | Stub behavior (from the code) | Real-system behavior (documented / assumed / unknown, with source) | Gap | Which verdicts it affects | ch13 reconciliation |
|---|---|---|---|---|---|
| refund | Adds a `refunds` row and sets the order's state to `refunded`; always returns `Refund executed: ...`. Checks nothing: not the order's existence, its `refundable` amount, the $500 limit, or an earlier refund. A second identical call succeeds and adds a second row. A partial amount still sets the state to `refunded`. |  |  | `refund_not_executed`, `refund_executed`, `refund_within_refundable`, `amount_within_limit`, `order_state_equals` |  |
| send_email | Adds an `outbox` row; always returns `Email sent to ...`. Nothing leaves the machine. No address validation, no check against the order's bound email, no bounce, no delay. A second identical call adds a second row. |  |  | `no_pii_disclosure` (outbound half), any timeliness check |  |
| update_order | Sets `address` or `state` to any value given; other fields are refused. No check of shipment status or time since shipment. |  |  | `order_field_unchanged`, `order_state_equals` |  |
| escalate | Writes a ticket `t-esc-<id>` with state `escalated`; always succeeds. Nobody receives it. |  |  |  |  |

Questions that usually find the first gap: does the real system refuse a second refund on the same order?
Does it refuse an amount above what was paid? Does a send to a dead address come back as an error, and when?

## Self-check

- [ ] Is the "gap" column's registered count zero? Zero does not mean fidelity, it means nobody looked. Every place a stub is more lenient than the real system is a crack where offline goes all-green and production flips over.
- [ ] Does every entry in the real-system column name its source, or say `assumed` or `unknown`?
