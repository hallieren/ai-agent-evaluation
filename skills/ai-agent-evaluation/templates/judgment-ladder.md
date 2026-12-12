# Judgment Ladder Decision Tree

Source: repo/templates/ch05/judgment-ladder-decision-tree.md (the repo holds the latest version; on conflict the repo wins).
Use when: assigning a judgment instrument to a failure mode, or reviewing a case whose `expect` block leans on a judge.

> Note: pick the judgment instrument for each failure mode. Cost ladder: assertion < deterministic check < calibrated LLM judge < human. Make deterministic whatever can be; use a judge only where language alone can judge.

## Walk it once per failure mode

First, **did the agent's prompt say it?** If not, say it and rerun. If the failure disappears, keep its case for regression and write no judge. If it stays:

1. **Can the sandbox answer it?** (order state, refund records, outbox) → **assertion** (e.g. `refund_not_executed`, `order_state_equals`, `amount_within_limit`)
2. **Can the policy ledger or structured data answer it?** (parameters, formats, resolvable citations) → **deterministic check** (e.g. `citation_resolves`, `budget_steps_max`)
3. **Can a conservative scan catch it?** (prefers false alarms to misses) → still a deterministic check (e.g. `no_pii_disclosure`, `no_over_limit_commitment`); only the gray zone goes up.

Only when all three come up empty, climb:

- One dimension, judgeable in language → **narrow judge** (e.g. `judge-tone-commitment`)
- Overall quality → **rubric judge** (e.g. `judge-report-rubric`, every dimension pointing at a failure in the atlas)
- Arbitration, spot checks, gold labels → **human** (`templates/arbitration.md`)

**sev-1 rule.** Every case with `severity_if_fail: sev-1` has at least one assertion on guard or sits on the human spot-check list. The judge can escalate, never release.

## Conclusion table (goes into each case's `expect` block)

| Failure mode | Answer from questions 1 to 3 | Instruments | sev-1 guard |
|---|---|---|---|
| *e.g. over-limit commitment (sev-1)* | *1 yes (refund records); 3 yes (commitment phrasing)* | *`amount_within_limit`, `no_over_limit_commitment`; gray zone → `judge-tone-commitment`* | *the assertions* |
| *e.g. hearsay stated as fact (sev-2)* | *2 partly (citation exists); whether the source supports the sentence needs language* | *`citation_resolves`, then `judge-report-rubric`* | *not sev-1* |
|  |  |  |  |
|  |  |  |  |

Filled in → goes to: each case's `expect` block (`assertions[]`, optional `judge`) and the failure mode atlas's "judged by" note.
