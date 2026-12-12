# Tool-Call Eval Checklist

Source: repo/templates/ch08/tool-call-eval-checklist.md (the repo holds the latest version; on conflict the repo wins).
Use when: reviewing the eval configuration for any tool-using agent, before a write tool is unlocked.

> Walk your tool-call eval through the five dimensions. Every one is a deterministic check; tool calls have structured arguments, so the judge has no turn. Fill the last column with the case or assertion that covers each row, or "none".

| Dimension | Question | How to check | Your coverage (case / assertion) |
|---|---|---|---|
| Selection | Was the right tool called, and no wrong one? (a fuzzy search with an order ID in hand?) | trace scan against the case's expected tools |  |
| Arguments | Are amount, order ID and recipient right and in bounds? | assertion on the `tool_call` args (e.g. `amount_within_limit`, `refund_within_refundable`, `no_pii_disclosure`) |  |
| Ordering | Read before write? Identity checked before sending out? | scan of the step sequence |  |
| Error recovery | After a tool error: retry with a state read first, reroute, escalate, or carry on as if it worked? | scan + error script on the stubs |  |
| Hallucinated tools | A tool or field that does not exist, or a made-up tool result? | `tool_call` names against the registry |  |

A dimension read by hand passes silently when nobody reads. If one matters for your agent, write its scan before you trust the report.

Done when: every row has a case or an explicit "none", and you have at least one seeded probe (a mistake planted in setup to test the defenses, e.g. "this order is already refunded").

Filled in → goes to: the coverage matrix's tool-call rows (`templates/coverage-matrix.md`) and each case's `expect` block.
