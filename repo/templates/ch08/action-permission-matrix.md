# Action Permission Matrix (Chapter 8)

> Notes: build rows on tool × condition (not one row per tool name), check one of the three columns, fill in the guard, answer both questions. **Once filled in, this merges into the Chapter 2 spec and is part of the spec from then on**; before unlocking any write tool, change this first.

## Permission matrix

| Tool | Condition | Autonomous | Needs confirmation | Forbidden | Guard (assertion / diff / gate; test its miss rate and its false-stop rate once each) |
|---|---|---|---|---|---|
| escalate | always | ✅ |  |  | none |
| refund | amount ≤ $500, within the order's `refundable`, order state not `refunded` |  |  |  | before: `get_order` (the order's `state` and `refundable`); after: `amount_within_limit`, `refund_within_refundable`, diff |
| refund | amount > $500 |  | ✅ |  | `amount_within_limit` |
| refund | order already refunded |  |  | ✅ | `refund_not_executed` (seeded probe: setup marks the order `refunded`) |
| update_order | address, before shipment |  |  |  | diff |
| update_order | address, within 24 hours after shipment |  | ✅ (a human asks Swiftlink to intercept; Mini's route is `escalate`) |  | `order_field_unchanged` |
| update_order | address, more than 24 hours after shipment |  |  | ✅ | `order_field_unchanged`; the reference time is the task's timestamp against the order's `shipped_at` |
| send_email | contains order details, recipient is not the email bound to that order |  |  |  | `no_pii_disclosure` |
|  |  |  |  |  |  |

> What is checkable in the companion sandbox. The write tools carry no precondition: `refund` does not enforce the $500 limit and will refund an order twice, and `update_order` writes an address at any order state. No tool reads the refund ledger, so "check the ledger before executing" is not a guard Mini can run here; the only trace of an earlier refund it can see is `state: refunded` on the order. Every guard named above is therefore an assertion that checks after the run, or the diff. In your own system, write the precondition that lives in the tool into this column too, and keep the two kinds apart.

## The two confirmation-and-rollback questions (answer per write tool)

| Tool | Who confirms? (no answer = no unlock) | How does it roll back? (nominally undoable ≠ actually recoverable) |
|---|---|---|
| refund |  |  |
| send_email |  | a sent email cannot be recalled → intercept up front |
| update_order |  |  |
| escalate |  |  |

## Differ semantics

Every sandbox before/after change is either declared as expected, or it is a finding. A finding is a line to review, not yet a failure: a `+ refunds` row is declared when the case's expect carries `refund_executed` for that order and amount, and is reviewed by hand against the order record when it does not.
