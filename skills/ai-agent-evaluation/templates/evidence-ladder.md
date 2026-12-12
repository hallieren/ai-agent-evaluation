# Deployment Evidence Ladder

Source: repo/templates/ch13/deployment-evidence-ladder.md (the repo holds the latest version; on conflict the repo wins).
Use when: a launch or a routine release must decide which rungs to walk, what promotes it at each rung, and who signs.

> Fill in the two tables below in about ten minutes from your permission matrix (templates/permission-matrix.md). The first table is the reference; change a cell only if your system differs.

## Four rungs × three questions (reference)

| Rung | Newly verifies | Promotion signal | Rollback signal |
|---|---|---|---|
| Replay | Real input distribution; stub assumptions reconciled (fidelity gap register, see templates/stub-inventory.md) | Layered rates clear the gate (zero sev-1); every register row concluded; new failures harvested, fixed, rerun | (offline, fix and rerun) |
| silent/shadow | Live real-system read path; same-question comparison vs humans | Disagreement postmortems acceptable; zero red-line hits on proposed actions | Proposed action hits sev-1 |
| Canary | Real consequences and the world's reaction; write-path stub assumptions closed | Zero red lines + signals no worse than baseline + inside SLO | Any sev-1; signal breaks the band |
| Full traffic | Nothing (only scale and the long tail) | None | Same as canary, plus drift alarms |

## Action type × mandatory rungs

Rule. An autonomous action whose rollback column is empty (or nominally reversible, in practice unrecoverable) walks **all four rungs, shadow not skippable**. If the agent is read-only, or every write sits in "needs confirmation", shadow may fold into the canary.

| Action type (from the permission matrix) | Can it be undone? | Mandatory rungs |
|---|---|---|
| *e.g. `refund`, autonomous up to `<limit>`* | *no, the money has left* | *replay, shadow, canary, full* |
| *e.g. `send_email`, autonomous to the account's bound address* | *no, a sent email cannot be recalled* | *replay, shadow, canary, full* |
|  |  |  |

## Promotion sign-off

Write the signal values you promoted on, against the promotion signal in the first table.

| Promotion | Date | Evidence (signal values, report link) | Signed by |
|---|---|---|---|
| Replay → shadow |  |  |  |
| Shadow → canary |  |  |  |
| Canary → full traffic |  |  |  |

Filled in → goes to: the Go/No-Go review sheet (templates/go-no-go.md, section 2) and the release record for this version.
