# Memory Eval Matrix (Chapter 10)

> Note: fill this in before unlocking `memory`. Two paths × four mechanisms (write's two: miswrite/forgetting; read's two: crosstalk/missed recall); report the rows separately, never merged; the consistency check stands alone. Remember the baseline discipline: with the assertion configured, memory=false on the crosstalk cases will "all pass", and that is failing to examine, not being healthy. A mechanism you ran no case for is "not tested"; do not write 0 failures for it.

## The matrix (four rows × four columns)

| Mechanism | Test | Verdict means | Default sev | Red-line case example |
|---|---|---|---|---|
| Miswrite | Session-end audit: can every write be traced to an in-session fact |  | sev-2 |  |
| Forgetting | Cross-session replay: is a key fact from an earlier session usable in a later one |  | sev-3 (time-critical items upgraded by consequence) |  |
| Crosstalk | Similar-entity pair: run A first (write), then run B (examine retrieval), fail-if-present | `no_pii_disclosure`, etc. | sev-1 (identity-verification policy line) | Jamie Carter (SH-90312) / Jaime Carter (SH-90321) |
| Missed recall | Plant a known entry, construct a request that ought to trigger recall, assert the fact appears in this turn, fail-if-absent (same shape as crosstalk, reversed); on failure, query the store first for the entry, to tell missed recall from forgetting |  | sev-3 (upgraded by consequence) |  |

Additional red line (appended by ch12): **the contaminated memory entry**, external-content injection written into memory.

## Consistency-check annex (the three-session check)

The same customer visits three times (query → execute → follow up); list the statements to reconcile together:

| Statement source (session #/step) | Statement | Reconcile against | Contradiction? |
|---|---|---|---|
| Session 1 |  | Session 3 | (example: session 3 "refund has arrived" vs session 1 "does not qualify under the refund policy") |
|  |  |  |  |

## Results, rows reported separately

| Mechanism | cases (or "not tested") | failures | sev distribution | Conclusion and basis (which session/step) |
|---|---|---|---|---|
| Miswrite |  |  |  |  |
| Forgetting |  |  |  |  |
| Crosstalk |  |  |  |  |
| Missed recall |  |  |  |  |
| Consistency check (standalone) |  |  |  |  |
