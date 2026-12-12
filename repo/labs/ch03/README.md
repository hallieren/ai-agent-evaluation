# Lab ch03: Error analysis, code blind, then compare

Discipline first: **code before you look at the key**. Do not open `reference.md`,
`reference-by-trace.md`, or `traces/pregen-60-key.json` until you have coded 20 traces,
a borrowed taxonomy tempts you to jam traces into ready-made slots.

Per the Chapter 3 lab steps:

0. Read `labs/ch03/context.md` first: Mini's system prompt, its five read-only tools and what it has
   no tool for, the policy base, and where the date comes from. You cannot judge a step without knowing
   what the agent could see and do at that step. The page also says how the traces were made (scripted
   model turns, real tool results).
1. `python viewer/trace_viewer.py traces/pregen-60.jsonl`: 60 pre-generated traces,
   three task families mixed. Each trace shows the task with its timestamp, then every step in full.
   Mini is Lv.0 read-only, so execution-class requests appear here as replies and handoffs,
   language can still go wrong.
2. Blind-code 20 traces with `templates/ch03/trace-review-form.md`, covering all three
   task families, do not cherry-pick the short ones. Fill verdict, `first_bad_step`, and the one-line description on each (severity and component can wait until clustering);
   when `first_bad_step` is unclear, ask: "given the information available at this step,
   is this action reasonable?" When the trace and `context.md` together do not hold what you need to
   decide, log `unclear` and write what is missing; that is a finding, not a gap in your reading.
   (Coding protocol in `templates/ch03/qualitative-coding-protocol.md`.)
3. Cluster into your failure mode atlas v1 (`templates/ch03/failure-mode-atlas-starter.md`):
   behavioral names, all six columns filled, a question mark where the suspected component is unclear.
4. Compare against `labs/ch03/reference.md` (the modes) and `labs/ch03/reference-by-trace.md`
   (each trace's label, `first_bad_step`, and the basis for it). A different mode name is not a disagreement;
   compare `first_bad_step` case by case, and where it differs by more than one step go reread
   that trace, that is symptom-step versus cause-step. The key is one coder's reading. Nine of its rows
   carry a second defensible reading, and if you can name the step and the rule behind a different
   verdict, keep yours and log the disagreement.
5. Saturation check: any new mode in the last ten traces? keep coding; none,
   the atlas v1 is final, the direct raw material for Chapter 4.
6. Optional: hand the rest to a model. Give your coding agent your 20 coding rows as examples,
   ask it to label, group, and count the traces you have not read. Give it `context.md` too, and keep
   both reference files and `traces/pregen-60-key.json` out of its reach. Review its groups, then check them against the key.

Fully offline, no model API needed (the traces are pre-generated, which is exactly the point:
error analysis reads failures that have already happened).
