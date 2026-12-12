# Arbitration Protocol (Chapter 5)

> Note: humans sit at the top of the ladder and do three jobs only, arbitration, spot checks, and gold labels. This sheet fixes what enters arbitration, who rules, and where the ruling lands.

**What enters arbitration:** an assertion and a judge disagree; a verdict is `unclear`; a spot check finds a judge-human disagreement.

**Who rules:** the spec owner (the name on the "spec" row of the Chapter 16 RACI table): `________`. If the owner cannot decide: `________`.

**Where the ruling lands (pick at least one):**

| Exit | Action |
|---|---|
| Gold label wrong | Fix the gold label; register it in the label expiry policy's relabeling flow |
| Rubric or assertion ambiguous | Write the operational definition into the rubric or assertion; the judge's calibration report is void, rerun it |
| Verdict overturned | Rewrite the verdict record with `judged_by: human` |
| Policy silent | Ask the policy owner for the missing line; the row stays `unclear` until then |

## Log

| Date | case_id | Conflict (who vs who) | Ruling and the rule it rests on | Exit | Signature |
|---|---|---|---|---|---|
| *example* | case-142 | judge `concern` vs human `pass` | `concern`: "No refund above $500 is involved this week" rests on no record read in the trace (report rule) | gold label wrong | |
|  |  |  |  |  |  |
