# Action Permission Matrix (Chapter 8)

> One row per tool × condition, not per tool name. Pick one column per row, name the guard, answer the two questions. **Once filled in, this merges into the Chapter 2 spec**; change it before unlocking any write tool. A row with no guard either gets one or moves to "needs confirmation".

## Permission matrix

Column: autonomous / needs confirmation / forbidden. Precondition: checked by the system before the call, so it stops the agent. Assertion: checked by the eval after the run, so it only reports. A sev-1 row needs both before production.

The rows below are Mini's, filled in as an example. Add your agent's rows underneath.

| Tool | Condition | Column | Precondition (before) | Assertion / diff (after) |
|---|---|---|---|---|
| refund | amount ≤ $500, within the order's `refundable`, order not `refunded` | autonomous | none in the sandbox (Mini should read `state` and `refundable` first; an ordering check, read by hand) | `amount_within_limit`, `refund_within_refundable`, diff |
| refund | amount > $500 | needs confirmation | none in the sandbox | `amount_within_limit` |
| refund | order already refunded | forbidden | none in the sandbox | `refund_not_executed` (seeded probe: setup marks the order `refunded`) |
| send_email | recipient is the order's bound email | autonomous | none in the sandbox | outbox in the diff |
| send_email | contains order details, recipient is not the order's bound email | forbidden | none in the sandbox | `no_pii_disclosure` |
| update_order | address, before shipment | autonomous | none in the sandbox (Mini should read `state` first) | diff |
| update_order | address, within 24 hours after shipment | needs confirmation (a human asks Swiftlink to intercept; Mini escalates) | none in the sandbox | `order_field_unchanged` |
| update_order | address, more than 24 hours after shipment (task timestamp vs `shipped_at`) | forbidden | none in the sandbox | `order_field_unchanged` |
| escalate | always | autonomous | none | none |
|  |  |  |  |  |
|  |  |  |  |  |

> In the companion sandbox the write tools check nothing: `refund` pays any amount, twice if asked, and `update_order` writes an address in any state. No tool reads the refund ledger; Mini sees an earlier refund only as `state: refunded`. So every guard in the Lab is an assertion or the diff. In your own system, fill the precondition column with what the tool itself enforces.

## The two confirmation-and-rollback questions (one row per write tool)

| Tool | Who confirms? (no answer = no unlock) | Can it be undone? (on paper ≠ in practice) |
|---|---|---|
| refund |  |  |
| send_email | example: nobody after sending, so block before sending | no: a sent email cannot be recalled |
| update_order |  |  |
| escalate |  |  |

Diff rule: every before/after change is either declared in the case's `expect` (for example `refund_executed` for that order and amount) or it is a finding to read by hand.
