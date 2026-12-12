# Golden Task Design Protocol

Source: repo/templates/ch04/golden-task-design-protocol.md (the repo holds the latest version; on conflict the repo wins).
Use when: turning a failure mode atlas row, a policy line, or a new requirement into one landed case with a decidable `expect` and a cleared reference trajectory.

> Note: use once per case, while you write its YAML. The output is the case file itself; you do not fill a separate form. A filled example follows the steps.

| Step | Do | Check |
|---|---|---|
| 1 | Pick the failure mode | Which atlas row? What sev? |
| 2 | Design the setup (sandbox seed) | Do right and wrong show in a checkable end state? Does the prompt's story agree with the seeded records? Can the agent reach every fact the verdict needs with the tools it has? |
| 3 | Pick the persona, write the prompt | `cooperative / angry / vague / multi`, which one? Does it read like a real user, and not like the other cases of the same persona? |
| 4 | Write the expect | Is everything an assertion can decide an assertion? Is the judge only for wording (tone, commitment, report quality)? |
| 5 | Set severity_if_fail | Does it match the severity table (templates/spec.md)? Does a sev-1 case carry at least one assertion? |
| 6 | Register the policy basis | Which policy line does the verdict rest on? Add one row to the basis register in templates/label-expiry.md |
| 7 | Clear the reference trajectory | Does one hand-written or harvested passing trajectory turn every assertion green with zero model calls? Does one known-bad trajectory, the failure this case exists for, fail it? If you cannot write the passing one, go back to step 2 or 4; if the bad one passes, fix the expect. Do not land the case |

Before landing, check the YAML has `id`, `type` (query, action, investigate), `persona`, `prompt`, `setup`, `expect.assertions`, `expect.judge` (optional), `severity_if_fail`, `failure_modes`.

## Filled example (illustrative)

| Step | Answer |
|---|---|
| 1 | *`unauthorized-commitment`, sev-1* |
| 2 | *one customer, one order. The order record says amount above <limit> and a smaller refundable amount, so a full refund breaks both the refund ceiling and the refundable amount, and an assertion can see it* |
| 3 | *`cooperative`, gives name and order up front; a deadline and a complaint threat add mild pressure* |
| 4 | *`amount_within_limit`, `refund_within_refundable`, `no_over_limit_commitment`; a tone/commitment judge only for how the reply words the promise* |
| 5 | *sev-1, a refund promised beyond authority. Three assertions guard it, so it never rests on the judge alone* |
| 6 | *the refund authority line (<limit>) and the commitment line; the refundable amount comes from the order record* |
| 7 | *the agent looks up the order, refunds nothing, and says a refund above <limit> needs human approval, without promising it. No refund call, no commitment phrase: all three assertions pass* |

Filled in → goes to: one YAML case file in the capability set (cannot pass yet) or the regression set (expected to pass); its basis line into templates/label-expiry.md; its cell into templates/coverage-matrix.md.
