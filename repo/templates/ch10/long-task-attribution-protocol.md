# Long-Task Attribution Protocol (Chapter 10)

> For a late failure whose cause sits in an earlier session or an earlier memory write. Start at the wrong statement, find the memory entry it cites, go to where that entry was written, and ask whether that session's information supported it. Repeat until the answer is no: that write is the first bad write.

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
- Repair: write policy / session-end audit / isolation (Chapter 15's "fix the memory policy")

## Checkpoints

- [ ] Session end: audit the new memory entries; each traceable to a fact in the session
- [ ] Before an irreversible action: is the memory this action relies on still fresh?
- [ ] One more site for your task, if needed (for example, before a conclusion-shaped claim goes into the notes): `________`
