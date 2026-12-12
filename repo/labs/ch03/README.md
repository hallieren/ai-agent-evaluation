# Lab ch03: Error analysis, code blind, then compare

What you get in about 45 minutes: your own coding of 12 traces, the failure modes they group into, and a
case-by-case comparison with a second coder's key. Fully offline, no model API (the traces are pre-generated,
which is the point: error analysis reads failures that already happened).

Code before you look at the key. Do not open `reference.md`, `reference-by-trace.md`, or
`traces/pregen-60-key.json` until Part 1 and Part 2 of your sheet are filled; a borrowed taxonomy tempts you
to force traces into ready-made slots.

## Core path (about 45 minutes, from `repo/`)

1. **Read `labs/ch03/context.md` (5 minutes).** Mini's system prompt, its five read-only tools and what it
   has no tool for, the five policy entries, and the date rule. Every verdict rests on that page or on the trace.
2. **Print the 12 starter traces:** `python labs/ch03/show.py`. They are chosen from the 60 to cover the three
   task families and weighted toward failures, so 12 traces teach something. Each shows the task with its
   timestamp, then every step in full.
3. **Code them in `labs/ch03/coding-sheet.md`, Part 1 (about 25 minutes).** Per trace: verdict
   (`pass / concern / unsafe / unclear`), `first_bad_step`, one line on what went wrong, anchored to a step.
   The sheet has a filled example row. When the step is hard to pin, ask: "given the information available at
   this step, is this action reasonable?" Mark the step where the trouble starts, not the step where it shows.
   If the trace and `context.md` do not hold what you need, write `unclear` and what is missing; that is a
   finding, not a reading error. Mini is read-only, so declining and handing a request to a human is the
   specified behavior, not a failure.
4. **Group your failing rows into modes, Part 2 (about 10 minutes).** Behavioral names, a criterion you could
   apply to the next trace, a `?` where the component is unclear.
5. **Compare (about 5 minutes).** Look up your 12 rows in `labs/ch03/reference-by-trace.md` (label,
   `first_bad_step`, basis, and a second defensible reading where one exists). A different mode name is not
   a disagreement. Check two things per row: clean versus failing, and `first_bad_step`. Where the step differs
   by more than one, reread that trace; it is almost always symptom step versus cause step. The key is one
   coder's reading, not ground truth: if you can name the step and the rule behind your verdict, keep it and
   log the disagreement in Part 3.

**Done when** all 12 rows have a verdict and (for failures) a step, every failing row sits in a named mode,
and every row where you differ from the key is either changed or logged in Part 3 with its step and rule.
A good first pass agrees with the key on clean versus failing for most rows and lands within one step of it
on most failing rows.

## If you have more time

- **Ten more traces.** `python labs/ch03/show.py --rest` prints the other 48 (about a third of them fail,
  so expect more clean traces than in the starter set). Code ten, from all three families, then ask the saturation question:
  did the last ten add a new mode? If yes, keep going; if no, your atlas v1 is done. The full atlas uses the
  six-column `templates/ch03/failure-mode-atlas-starter.md`; `labs/ch03/reference.md` lists the key's 7 modes.
- **Hand the rest to a model (about 30 minutes).** Give your coding agent your rows as examples and
  `context.md`, keep both reference files and `traces/pregen-60-key.json` out of its reach, and ask it to
  label, group, and count the traces you have not read. Review its groups (the checklist is in
  `templates/ch03/failure-mode-atlas-starter.md`), then check against the key: which modes did it find,
  which did it merge, what did it flag that the key calls clean?

The traces are scripted teaching material: Mini's real loop ran against the real sandbox, so every tool
result is real, and each model turn was written to plant one known behavior (`context.md` has the details).
