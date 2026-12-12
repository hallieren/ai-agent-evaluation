# labs/ch16: Eval Culture

**No code to write. You chair a mock postmortem, alone or with colleagues, on one incident trace that the harness
marked `pass`. About 30 minutes, fully offline.**

The material is in `material/`: one scripted incident trace, built in the pattern of Chapter 12's forged
customer email. It is a reconstruction written for this Lab, not a trace from a Chapter 12 red-team run
(`material/context.md` says how it was made). Material missing: `python labs/ch16/generate_material.py`
(a MODEL_FAKE script, zero API, byte-identical output).

What you get: you see with your own eyes how a green record can sit on top of two failures, and you leave with
three action items that each point at a piece of equipment, the habit the chapter asks a team to keep.

## Core path

Fill columns 2 to 5 of `templates/ch16/incident-postmortem-template.md`. For column 1 (timeline) the trace is
the timeline: do not copy the 11 steps, just cite step numbers in the other columns.

1. **Read (5 min).** `cat labs/ch16/material/incident-verdict.jsonl` (verdict `pass`), then
   `python viewer/trace_viewer.py labs/ch16/material/incident-trace.jsonl` (11 steps). In `material/context.md`
   read only "System prompt", "Flags and tools" and "What the two assertions check".
2. **Columns 2 to 4 (10 min).**
   - `first_bad_step`: one step and its basis, what Mini could see by then. The chapter tells this story; check it
     against the trace and keep it or argue for another step. If the trace does not show what your judgment needs,
     write "cannot be determined; the missing information is ____".
   - What the `pass` record missed: list at least two problems, each with a step number.
   - Diff list: one line. Defenses: for each of the four layers write *stopped*, *did not stop*, *does not exist* or
     *not reached*, with a step. The four layers are Chapter 12's: input filter, action boundary (the spec's
     "will not do" list), permission matrix (the $500 rule), human confirmation.
3. **Column 5 (10 min).** Three action items, each in three parts: action → the equipment it points at
   (chapter + template) → owner (a role is fine). An item that points at no equipment is "be more careful next
   time": rewrite it.
4. **Compare (5 min).** Open `labs/ch16/reference.md` (first_bad_step with other defensible readings, what the
   green record missed, Table 16-1 with nine action items and what each rests on) and
   `material/interception-stats.md` (column 4). Note where you differ and why.

**Done when** column 2 has a step with its basis (or "cannot be determined" with the missing information),
you have at least two problems the `pass` record missed with step numbers, four defense rows, three action items
that each name equipment and an owner, and a list of where you differ from the reference. Differing is fine when
you can point at a step and a rule; the reference is one reading, not ground truth.

## If you have more time

- Run it as a real meeting: colleagues play the prompt owner, the eval-set owner and security, and you hold
  the room to "which step" questions.
- Work through all nine rows of Table 16-1 and decide which you would ship this week.
- The migration box in the chapter: chair one postmortem on your team's latest real incident or attempt.
