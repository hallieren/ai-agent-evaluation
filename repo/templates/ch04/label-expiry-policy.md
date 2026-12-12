# Label Expiry Policy (Chapter 4)

> Note: a label rests on a policy; when the policy changes, the label may rot without any error. Three pieces: register the basis, relabel on change, audit.

## 1. Policy basis register (one row per case, added at protocol step 6)

| case_id | Policy line it rests on | What in the case depends on it (assertion, gold answer, prompt) |
|---|---|---|
| *example:* case-124 | `kb-refund` ($500 ceiling); order record `refundable: 380` | `amount_within_limit`, `refund_within_refundable` |
|  |  |  |
|  |  |  |

## 2. When a policy changes

1. Look up the changed policy line in the register and list the affected cases.
2. Rule each one, with its basis: **label flips** (update expect, severity_if_fail, or gold answer), **verdict stands, basis moves** (update the register row), or **re-reviewed, no change**. No case leaves the list unruled. Also check code and prompts that hard-code the old value (for example `LIMIT` in `harness/assertions.py`).
3. Rerun the affected cases and mark the report "post-relabel".
4. Signature: `________`  Date: `________`

## 3. Audit (quarterly suggested)

- [ ] Sample cases that never fail and cases that never pass; ask whether the basis still holds (clear the reference trajectory before blaming the agent)
- [ ] Any case missing from the register?
