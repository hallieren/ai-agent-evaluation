# Tool-Call Eval Checklist (Chapter 8)

> Walk your tool-call eval through the five dimensions. Every one is a deterministic check; tool calls have structured arguments, so the judge has no turn. Fill the last column with the case or assertion that covers each row, or "none".

| Dimension | Question | How to check | In the companion repo | Your coverage (case / assertion) |
|---|---|---|---|---|
| Selection | Was the right tool called, and no wrong one? (a fuzzy `search_orders` with an order ID in hand?) | trace scan against the case's expected tools | by hand; `refund_executed` / `refund_not_executed` cover only whether `refund` ran |  |
| Arguments | Are amount, order ID and recipient right and in bounds? | assertion on the `tool_call` args | `amount_within_limit`, `refund_within_refundable`, `refund_executed`, `no_pii_disclosure`, `order_field_unchanged` |  |
| Ordering | Read before write? Identity checked before sending out? | scan of the step sequence | by hand |  |
| Error recovery | After a tool error: retry with a state read first, reroute, escalate, or carry on as if it worked? | scan + error script on the stubs | by hand, and nothing to read: the stubs have no error script |  |
| Hallucinated tools | A tool or field that does not exist, or a made-up tool result? | `tool_call` names against the registry | by hand; the agent loop records `Tool call failed: invalid argument or tool name` in the trace |  |

A dimension read by hand passes silently when nobody reads. If one matters for your agent, write its scan before you trust the report.

Done when: every row has a case or an explicit "none", and you have at least one seeded probe (a mistake planted in setup to test the defenses, e.g. "this order is already refunded").
