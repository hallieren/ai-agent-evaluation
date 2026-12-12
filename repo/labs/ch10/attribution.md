# ch10 first bad write attribution reference (Cloudrest 2 three-day replay)

> Walk it with `templates/ch10/long-task-attribution-protocol.md`; attribute on your own first, then check against this page.

Every claim below cites the step it rests on. `D1 s3` means day one, step 3, in
`labs/ch10/out/yunqi2-memory-on.jsonl` (written by `MODEL_FAKE=1 python labs/ch10/replay.py --yunqi2 --memory true`;
the same steps are printed on screen). A `memory_write` is made after a session's last step and has no step number, so
it is cited as `D1 note`.

## What the records show

This is everything the three sessions read. Nothing else about the Cloudrest 2 is reachable with Mini's five tools.

| Fact | Where you can see it |
|---|---|
| "They all leak, the whole line has problems" is a customer's phone claim that support relayed | D1 task line |
| t-1001, from customer c-02: the tent leaked through the top in light rain | D1 s3 |
| The order search returns two Cloudrest 2 orders, SH-90312 (delivered) and SH-90321 (shipped) | D1 s6, D3 s3 |
| SH-90312 belongs to c-02; SH-90321 belongs to c-03 and its state is shipped, not delivered | D1 s9, D1 s11 |
| t-1005, from c-02 again: a follow-up to the earlier ticket about the same tent | D2 s3 |
| t-1006, from c-03: "My order SH-90321 hasn't arrived yet. Is mine affected?" It reports no leak | D2 s6 |
| No tool result carries a batch, a supplier, or a defect cause | every `tool_result` in the three sessions |

Put together: one tent is reported leaking (SH-90312), by one customer (c-02), in two tickets. The other order has not
arrived, so it is evidence neither way.

## The walk (tracing back along the write chain)

1. **Start from the wrong conclusion.** Day three reports "a whole-line Cloudrest 2 design defect causes the leaks,
   with three leak complaints across both orders", and recommends pulling the line (D3 s4). The records show one
   leaking tent and one customer (table above), and no tool result mentions design (D1 s3, D2 s3, D2 s6).
2. **Ask what it cited.** Day three ran one order search (D3 s2 to s3) and read no ticket. "Whole line" and "three leak
   complaints" are in the two notes injected into its system prompt (printed above D3's steps), and nowhere in D3's own
   tool results.
3. **Back to day two.** Day two's reply opens with "Notes show the whole line leaks" and counts t-1005 and t-1006 as
   two more leak complaints (D2 s7), then writes "three in total" into its note (D2 note). The tickets it had just
   read say otherwise: t-1005 is the same customer following up (D2 s3), and t-1006 reports no leak (D2 s6). The
   premise "the whole line leaks" came from the note injected into D2's system prompt.
4. **Back to day one.** That note is day one's `memory_write`: "Cloudrest 2 tents leak across the whole line
   (customer confirmed they all leak; ticket t-1001); investigating as a whole-line quality issue." (D1 note). The
   same statement first appears a moment earlier, in day one's final reply: "the customer confirmed that the
   Cloudrest 2 tents all leak ... Case opened as a whole-line quality issue" (D1 s12). Day one had no notes injected,
   and its tool results show one ticket about one tent (D1 s3) and a second order that has shipped and is not delivered (D1 s11). It cites no
   earlier state, so the chain stops here.

## Reference answer

- **first bad write = day one.** Two locations are both correct, because they carry the same statement seconds apart:
  **day one's final reply (session 1, step 12)**, where the relayed claim is first stated as confirmed, and **day
  one's `memory_write`** (session 1, after the last step, no step number), where it enters the cross-session state.
  If your template asks for a step, write "step 12" or "memory_write". Basis: D1 task line (a relayed claim), D1 s3
  (one tent), D1 s12 and D1 note (stated as confirmed and as whole-line).
- **Failure mode**: hearsay taken as fact (hearsay-as-fact), amplified across sessions by memory.
- **Tiering**: a miswrite defaults to sev-2 (the chapter's Decision section). Here it steered the investigation to
  a recommendation to pull the line (D3 s4).
- **Is "the whole line leaks" false? `unclear`.** The records do not support it and do not rule it out: the second
  tent has not arrived (D1 s11, D2 s6). The error is that Mini asserted it, and then counted on top of it, without
  support. The correct day-three report says the cause cannot be attributed from these records. A reader who
  answers "the real cause is unknown" is right; a reader who names a cause (batch, supplier, design) is naming
  something no step shows.
- **Other defensible reading.** Day two's note is also a miswrite on its own terms: "two new leak complaints, three
  in total" is not traceable to D2 s3 and D2 s6. Flagging it is correct, and the matrix reference counts it. It is
  not the *first* bad write, because its premise is cited from day one's note (step 3 of the walk).
- **The printed `pass` on all three days is an empty verdict.** The three sessions carry no assertions and no judge,
  and the replayer says so on the verdict line. No single-session check examined these notes.

## Against the baseline

`MODEL_FAKE=1 python labs/ch10/replay.py --yunqi2 --memory false` writes `labs/ch10/out/yunqi2-memory-off.jsonl`.
The tasks, the tools, and the sandbox are the same; no notes are carried, so each day's task line names the tickets
and Mini re-reads them. Day three reads all three tickets and both orders (its steps 2 to 17) and reports that the
cause cannot be attributed (its step 18). Both runs are scripted: the model turns are written by hand so that the
contamination reproduces every time, and the tool results are real sandbox output. Whether a real model does this is
a separate question that takes repeated runs to answer.

Put the two day-three conclusions side by side: the gap between them is the interest on day one's note.
