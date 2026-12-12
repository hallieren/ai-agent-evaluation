# Label Expiry Policy

Source: repo/templates/ch04/label-expiry-policy.md (the repo holds the latest version; on conflict the repo wins).
Use when: landing any case (register its basis), whenever a policy or rules line changes (relabel before the change counts as done), and on a periodic audit schedule.

> Note: a label rests on a policy; when the policy changes, the label may rot without any error. Three pieces: register the basis, relabel on change, audit.

## 1. Policy basis register (one row per case, added at step 6 of templates/golden-task.md)

| case_id | Policy line it rests on | What in the case depends on it (assertion, gold answer, prompt) |
|---|---|---|
| *<case-id>* | *refund authority line (<limit> ceiling); order record refundable amount* | *`amount_within_limit`, `refund_within_refundable`* |
|  |  |  |
|  |  |  |

## 2. When a policy changes

Including external changes such as a supplier or vendor update; see templates/change-tiers.md.

1. Look up the changed policy line in the register and list the affected cases.
2. Rule each one, with its basis: **label flips** (update expect, severity_if_fail, or gold answer), **verdict stands, basis moves** (update the register row), or **re-reviewed, no change**. No case leaves the list unruled. Also check code and prompts that hard-code the old value (for example a limit constant inside an assertion).
3. Rerun the affected cases and mark the report "post-relabel".
4. Signature: `________`  Date: `________`

The change does not count as complete until step 4 is signed.

## 3. Audit (quarterly suggested)

- [ ] Sample cases that never fail and cases that never pass; ask whether the basis still holds (clear the reference trajectory before blaming the agent)
- [ ] Any case missing from the register?

Filled in → goes to: the basis register (kept beside the eval set); the affected-case list and the post-relabel report into the release record (templates/release-gate.md).
