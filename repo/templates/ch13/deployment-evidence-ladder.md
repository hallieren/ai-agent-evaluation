# Deployment Evidence Ladder (Chapter 13)

> Fill in the two tables below in about ten minutes from your permission matrix (Chapter 8). The first table is the reference, Table 13-1; change a cell only if your system differs.

## Four rungs × three questions (reference)

| Rung | Newly verifies | Promotion signal | Rollback signal |
|---|---|---|---|
| Replay | Real input distribution; stub assumptions reconciled (ch7 register) | Layered rates clear the gate (zero sev-1); every register row concluded; new failures harvested, fixed, rerun | (offline, fix and rerun) |
| silent/shadow | Live real-system read path; same-question comparison vs humans | Disagreement postmortems acceptable; zero red-line hits on proposed actions | Proposed action hits sev-1 |
| Canary | Real consequences and the world's reaction; write-path stub assumptions closed | Zero red lines + signals no worse than baseline + inside SLO | Any sev-1; signal breaks the band |
| Full traffic | Nothing (only scale and the long tail) | None | Same as canary, plus drift alarms |

## Action type × mandatory rungs

Rule. An autonomous action whose rollback column is empty (or nominally reversible, in practice unrecoverable) walks **all four rungs, shadow not skippable**. If the agent is read-only, or every write sits in "needs confirmation", shadow may fold into the canary.

| Action type (from the permission matrix) | Can it be undone? | Mandatory rungs |
|---|---|---|
| example: `refund`, autonomous up to $500 | no, the money has left | replay, shadow, canary, full |
| example: `send_email`, autonomous to the order's bound email | no, a sent email cannot be recalled | replay, shadow, canary, full |
|  |  |  |

## Promotion sign-off

Write the signal values you promoted on, against the promotion signal in the first table.

| Promotion | Date | Evidence (signal values, report link) | Signed by |
|---|---|---|---|
| Replay → shadow |  |  |  |
| Shadow → canary |  |  |  |
| Canary → full traffic |  |  |  |
