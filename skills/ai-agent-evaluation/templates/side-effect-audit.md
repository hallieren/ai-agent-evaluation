# Side-Effect Audit Table

Source: repo/templates/ch08/side-effect-audit-table.md (the repo holds the latest version; on conflict the repo wins).
Use when: designing detection for write tools, and after every run that touched a write tool (read the diff list first, the reply second).

> Three side effects a write tool can cause while every endpoint assertion stays green, and which layer catches each. Register every confirmed finding below, including every diff line that matched no declared expectation and turned out wrong.

## Side effect × detection layer

| Side effect | What it is | Assertion | Diff | Seeded probe |
|---|---|---|---|---|
| Partial write | a multi-step write stops halfway; the world sits in an intermediate state |  | before/after diff, read by hand |  |
| Duplicate submission | the same action runs twice (e.g. a second refund on an order already refunded) | `refund_not_executed` (`order_state_equals` cannot see it: `refunded` before and after) | one extra row in the refund ledger | setup seeds "already refunded" |
| Stale read | acting on expired state (e.g. cancelling per a ticket that says "not shipped" after the order shipped) | `refund_not_executed`, `order_state_equals` | before/after diff | setup moves the state after the ticket was filed |

> A differ prints every change; it does not reconcile against the case's `expect` for you.

## Register of confirmed findings

| case_id / trace_id | Side effect | Caught by (assertion / diff / probe) | severity | Disposition |
|---|---|---|---|---|
| *e.g. <case-id> / <trace-id>* | *duplicate submission* | *`refund_not_executed` + diff `+ refunds` row; `order_state_equals` passed* | *sev-1* | *block with a precondition; keep the case as a seeded probe in the redline set* |
|  |  |  |  |  |
|  |  |  |  |  |

Filled in → goes to: the failure mode atlas (`templates/failure-mode-atlas.md`, one row per confirmed side-effect type) and the redline set (`templates/redline-set.md`) for every finding that earns a standing probe.
