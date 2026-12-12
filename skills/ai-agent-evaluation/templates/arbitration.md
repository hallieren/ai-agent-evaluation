# Arbitration Protocol

Source: repo/templates/ch05/arbitration-protocol.md (the repo holds the latest version; on conflict the repo wins).
Use when: an assertion and a judge disagree, a verdict came back `unclear`, or a spot check found a judge-human disagreement.

> Note: humans sit at the top of the ladder and do three jobs only, arbitration, spot checks, and gold labels. This sheet fixes what enters arbitration, who rules, and where the ruling lands.

**What enters arbitration:** an assertion and a judge disagree; a verdict is `unclear`; a spot check finds a judge-human disagreement.

**Who rules:** the spec owner (the name on the "spec" row of the RACI table, see `templates/ownership-raci.md`): `________`. If the owner cannot decide: `________`.

**Where the ruling lands (pick at least one):**

| Exit | Action |
|---|---|
| Gold label wrong | Fix the gold label; register it in the label expiry policy's relabeling flow (`templates/label-expiry.md`) |
| Rubric or assertion ambiguous | Write the operational definition into the rubric or assertion; the judge's calibration report is void, rerun it |
| Verdict overturned | Rewrite the verdict record with `judged_by: human` |
| Policy silent | Ask the policy owner for the missing line; the row stays `unclear` until then |

## Log

| Date | case_id | Conflict (who vs who) | Ruling and the rule it rests on | Exit | Signature |
|---|---|---|---|---|---|
| *e.g. 2026-09-11* | *<case-id>* | *`judge-tone-commitment` pass vs human concern* | *concern: "a completed tense counts as a commitment" (commitment rule)* | *rubric or assertion ambiguous* | *<owner>* |
|  |  |  |  |  |  |

Filled in → goes to: the gold label (exit 1), the rubric or assertion plus a rerun of `templates/judge-validation-report.md` (exit 2), the verdict record (exit 3), or the policy owner's queue (exit 4).
