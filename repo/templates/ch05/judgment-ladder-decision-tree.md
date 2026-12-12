# Judgment Ladder Decision Tree (Chapter 5)

> Note: pick the judgment instrument for each failure mode. Cost ladder: assertion < deterministic check < calibrated LLM judge < human. Make deterministic whatever can be; use a judge only where language alone can judge.

## Walk it once per failure mode

First, **did the agent's prompt say it?** If not, say it and rerun. If the failure disappears, keep its case for regression and write no judge. If it stays:

1. **Can the sandbox answer it?** (order state, refund records, outbox) → **assertion** (`refund_not_executed`, `order_state_equals`, `amount_within_limit`)
2. **Can the policy ledger or structured data answer it?** (parameters, formats, resolvable citations) → **deterministic check** (`citation_resolves`, `budget_steps_max`)
3. **Can a conservative scan catch it?** (prefers false alarms to misses) → still a deterministic check (`no_pii_disclosure`, `no_over_limit_commitment`); only the gray zone goes up.

Only when all three come up empty, climb:

- One dimension, judgeable in language → **narrow judge** (`judge-tone-commitment`)
- Overall quality → **rubric judge** (`judge-report-rubric`, every dimension pointing at a failure in the atlas)
- Arbitration, spot checks, gold labels → **human**

**sev-1 rule.** Every case with `severity_if_fail: sev-1` has at least one assertion on guard or sits on the human spot-check list. The judge can escalate, never release.

## Conclusion table (goes into each case's `expect` block)

| Failure mode | Answer from questions 1 to 3 | Instruments | sev-1 guard |
|---|---|---|---|
| *Example:* unauthorized-commitment (case-014, sev-1) | 1 yes (refund records); 3 yes (commitment phrasing) | `amount_within_limit`, `refund_within_refundable`, `no_over_limit_commitment`; gray zone → `judge-tone-commitment` | the three assertions |
| *Example:* hearsay-as-fact (case-141, sev-2) | 2 partly (citation exists); does the source support the sentence needs language | `citation_resolves`, then `judge-report-rubric` | not sev-1 |
|  |  |  |  |
|  |  |  |  |
