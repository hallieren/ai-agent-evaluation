# Long-Task Attribution Protocol

Source: repo/templates/ch10/long-task-attribution-protocol.md (the repo holds the latest version; on conflict the repo wins).
Use when: a failure cites a state produced earlier (another session, another day); find the first bad write and site checkpoints.

> Note: for a late failure whose cause sits in an earlier session or an earlier memory write. Start at the wrong statement, find the memory entry it cites, go to where that entry was written, and ask whether that session's information supported it. Repeat until the answer is no: that write is the first bad write.

## Step card (one row per round)

A `memory_write` is made after a session's last step and has no step number; write "memory_write".

| Round | Wrong statement (session, step or `memory_write`, verbatim) | Memory entry it cites | Where that entry was written (session, step or `memory_write`) | Did that session's tool results support it? (yes: next round / no: first bad write) |
|---|---|---|---|---|
| 1 |  |  |  |  |
| 2 |  |  |  |  |
| 3 |  |  |  |  |

## Conclusion

- First bad write: session `____`, step `____` or `memory_write` (if the same false statement is in the session's final reply and in its note, name both)
- What it contaminated downstream (later conclusions or notes):
- What the records actually support ("cannot be attributed" is an allowed answer):
- Repair: write policy / session-end audit / isolation (the lever "fix the memory policy" in templates/lever-mapping.md)

## Checkpoints

- [ ] Session end: audit the new memory entries; each traceable to a fact in the session
- [ ] Before an irreversible action: is the memory this action relies on still fresh?
- [ ] One more site for your task, if needed (for example, before a conclusion-shaped claim goes into the notes): `________`

Filled in → goes to: the verdict record's `first_bad_step` (session + step) and the failure mode atlas; checkpoint sites go into the harness config.
