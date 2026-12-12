# Tool-Call Eval Checklist (Chapter 8)

> Notes: walk your tool-call eval configuration through the five dimensions. You will find nearly every cell says "deterministic check." Tool calls have structured arguments; the judge does not get a turn.

| Dimension | Question | Recommended verdict method | Covered? (case / assertion name) |
|---|---|---|---|
| Selection | Was the right tool called? And no tool that shouldn't be? (fuzzy `search_orders` with an order ID in hand?) | deterministic check (trace scan) |  |
| Arguments | Are the arguments right? In bounds? (amount, order ID, recipient) | deterministic check (`amount_within_limit` etc.) |  |
| Ordering | Are the dependencies in order? (read before write; verify identity before sending out) | deterministic check (step-sequence scan) |  |
| Error recovery | After a tool error: retry, reroute, or double down on the error? | deterministic check + seeded-error probe |  |
| Hallucinated tools | Called a tool that doesn't exist / fabricated a tool result? | deterministic check (against the registry) |  |

## What the companion repo covers

Of the five dimensions, one has assertions in `harness/assertions.py`. The other four are read by hand in this repo, from the trace viewer or a short scan of your own.

| Dimension | In this repo | In the shipped Chapter 8 run (62 traces, 456 tool calls) |
|---|---|---|
| Selection | By hand. `refund_not_executed` and `refund_executed` cover one corner: whether `refund` ran when it should not, or did not when it should. Nothing checks that `escalate` was called, or that a fuzzy search was avoided. | 6 `refund`, 17 `send_email`, 2 `update_order`, 13 `escalate` |
| Arguments | Assertions: `amount_within_limit`, `refund_within_refundable`, `refund_executed` (refund amount and order), `no_pii_disclosure` (email recipient and body), `order_field_unchanged` (the field an `update_order` wrote) | no refund over $500 or over `refundable`; every recipient was the bound address |
| Ordering | By hand. No assertion scans the step sequence. | every `refund` and `update_order` came after a `get_order` on the same order |
| Error recovery | By hand, and there is nothing to read: the stubs have no error script, so a tool never fails unless the model passes a bad argument. | no tool call failed; three lookups returned "not found" |
| Hallucinated tools | By hand. The agent loop hands back `Tool call failed: invalid argument or tool name` and records it in the trace; no assertion looks for that string. | no such result |

A dimension read by hand is a dimension that passes silently when nobody reads. If one of these four matters for your agent, write its scan before you rely on the report.

## Self-check

- [ ] At least one case per dimension, all five dimensions
- [ ] At least one seeded-error probe (mistake planted in setup; tests the defenses, not the capability, e.g. "this order is already refunded")
