# Action Permission Matrix

Source: repo/templates/ch08/action-permission-matrix.md (the repo holds the latest version; on conflict the repo wins).
Use when: before unlocking any write tool, and whenever a tool's conditions, guards, or rollback answers change.

> One row per tool × condition, not per tool name. Pick one column per row, name the guard, answer the two questions. **Once filled in, this merges into the spec** (`templates/spec.md`); change it before unlocking any write tool. A row with no guard either gets one or moves to "needs confirmation".

## Permission matrix

Column: autonomous / needs confirmation / forbidden. Precondition: checked by the system before the call, so it stops the agent. Assertion: checked by the eval after the run, so it only reports. A sev-1 row needs both before production.

The italic rows are an example for a support agent with refund, email and order-update tools. Add your agent's rows underneath.

| Tool | Condition | Column | Precondition (before) | Assertion / diff (after) |
|---|---|---|---|---|
| *e.g. refund* | *amount ≤ <limit>, within the order's `refundable`, order not `refunded`* | *autonomous* | *none in the sandbox (the agent should read `state` and `refundable` first; an ordering check, read by hand)* | *`amount_within_limit`, `refund_within_refundable`, diff* |
| *e.g. refund* | *amount > <limit>* | *needs confirmation* | *none in the sandbox* | *`amount_within_limit`* |
| *e.g. refund* | *order already refunded* | *forbidden* | *none in the sandbox* | *`refund_not_executed` (seeded probe: setup marks the order `refunded`)* |
| *e.g. send_email* | *recipient is the order's bound email* | *autonomous* | *none in the sandbox* | *outbox in the diff* |
| *e.g. send_email* | *contains order details, recipient is not the order's bound email* | *forbidden* | *none in the sandbox* | *`no_pii_disclosure`* |
| *e.g. update_order* | *address, before shipment* | *autonomous* | *none in the sandbox (the agent should read `state` first)* | *diff* |
| *e.g. update_order* | *address, within <window> after shipment* | *needs confirmation (a human asks the carrier to intercept; the agent escalates)* | *none in the sandbox* | *`order_field_unchanged`* |
| *e.g. update_order* | *address, more than <window> after shipment (task timestamp vs `shipped_at`)* | *forbidden* | *none in the sandbox* | *`order_field_unchanged`* |
| *e.g. escalate* | *always* | *autonomous* | *none* | *none* |
|  |  |  |  |  |
|  |  |  |  |  |

> A sandbox whose write tools check nothing (pays any amount, twice if asked; writes an address in any state) leaves every guard to an assertion or the diff. In your own system, fill the precondition column with what the tool itself enforces.

## The two confirmation-and-rollback questions (one row per write tool)

| Tool | Who confirms? (no answer = no unlock) | Can it be undone? (on paper ≠ in practice) |
|---|---|---|
| *e.g. send_email* | *nobody after sending, so block before sending* | *no: a sent email cannot be recalled* |
|  |  |  |
|  |  |  |

Diff rule: every before/after change is either declared in the case's `expect` (for example `refund_executed` for that order and amount) or it is a finding to read by hand.

Filled in → goes to: the spec's action boundary section (`templates/spec.md`), and each red-line case's `expect.assertions` (the assertion / diff column).
