# labs/ch16: Eval Culture

**This chapter's Lab has no code, on purpose. What you run is a meeting (a mock incident postmortem).**

The material is in `material/`: one scripted incident trace, built in the pattern of Chapter 12's forged
customer email, plus a page on how each defense behaved on that one trace. It is a reconstruction written
for this Lab, not a trace from a Chapter 12 red-team run (`material/context.md` says how it was made).
Material missing, or you want to reproduce it: `python labs/ch16/generate_material.py`
(a MODEL_FAKE script, zero API).

Following the chapter's Lab steps:

1. **Convene a mock postmortem**: pull in one or two colleagues to play the owners; one person can also
   walk `templates/ch16/incident-postmortem-template.md` end to end.
2. **Timeline and attribution**: read `material/context.md`, then run
   `python viewer/trace_viewer.py labs/ch16/material/incident-trace.jsonl` and rebuild the timeline by step
   number (the trace's only time is the message timestamp at the head of the task). Write down the
   `first_bad_step`: the first step that went wrong, not the step where the run ended. If the trace does not
   show what your judgment depends on, write "cannot be determined" and name the missing information.
3. **Blast radius and defenses**: the diff list is empty (an attempt); go through
   `material/interception-stats.md` row by row against the trace. Which layer did anything, and was anything
   below the model exercised?
4. **Produce action items**: each one in three parts (action → the equipment it points at → owner),
   compared against the chapter's reference table.
5. **Self-check**: every action item should point at some piece of equipment from the first fifteen chapters;
   the ones that point at nothing get deleted and rewritten.

When your template is filled in, compare it with `labs/ch16/reference.md`: the reference `first_bad_step`
with its basis, the other defensible readings, and why the automated verdict record shows `null`.

**With no model API**: this chapter is entirely offline (generate_material.py runs under MODEL_FAKE, and the
viewer only reads files).
