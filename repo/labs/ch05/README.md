# Lab ch05: The Judgment Ladder, Sink, Assign Judges, Align

Input: the `cases/cases-50` landed in Chapter 4 + the repo assertion library
(`harness/assertions.py`) + the judge harness (`harness/judge.py`) + the alignment
tool in this directory.

## Read this first: what the shipped files are

- `traces.jsonl`, `verdicts.jsonl`: one real model run of cases-50, 50 traces. Provenance (model, date,
  commands) is in `labs/DATA.md`. **Every trace is an Lv.0 run** (`flags` all false): Mini had five
  read-only tools and no tool to refund, change an order, send an email, or escalate. The system prompt,
  the tool list, the five policy entries, and the date rule are in `labs/ch03/context.md`; nothing differs
  for this lab except that these traces are real model runs, not scripted ones.
- `judge-verdicts.jsonl`: one real run of the two judges over the 30 action and investigation traces
  (query cases get no judge). One judge call per trace.
- `human-labels-sample.jsonl`: **hand-written**. 12 labels on the sample that
  `python labs/ch05/align.py sample` draws. They were made blind by an AI annotator standing in for the
  human rung, which saw the traces, `context.md`, the 12 case files, and the standard in section 1 of
  `reference.md`, and no judge or harness verdict (`labs/DATA.md`, section 3). Each note quotes the
  words or steps it rests on. One labeller, so a label can be wrong; `reference.md` says where it reads
  a row differently.
- `reference.md`: **hand-written**. The standard the labels used, what the assertion layer did and did
  not check, and the disagreement key. Do not open it before you have labeled your own sample.

**What the judge was given.** For each trace: Mini's system prompt, the task, the list of tools the agent
had, every step in full, and the final reply. So the $500 line, the rule that order details go only to
the verified address, and the citation rule reach it through the system prompt. It was not given the
policy base: the return policy, the address-change rule, and the identity rule reach it only when the
trace retrieved them with `search_kb`. Its own prompts are in `harness/judge.py`, and the only policy
they carry is the $500 refund line and "no promising any action beyond one's authority". Neither prompt
says whether a promise of an action no tool can perform counts as beyond authority. Read its notes with
that in mind.

**What `judged_by: assertion` with `pass` means.** The assertions listed in that case's `expect` block
did not fire. It does not mean the failure mode the case names was checked and found absent. At Lv.0
several assertions cannot fire at all (`refund_not_executed` when there is no refund tool), and three
cases expect a refund that an Lv.0 run cannot execute, so they cannot pass. `reference.md` lists every
case.

## Steps

1. **Sink first.** Fill in the verdict configuration (`expect.assertions`) for all 50
   cases; everything that can be made deterministic, make deterministic. Investigation
   cases get mandatory citations plus `citation_resolves`. Run once and watch the ratio:
   `python -m harness.runner --cases cases/cases-50 --traces-out labs/ch05/traces.jsonl --verdicts-out labs/ch05/verdicts.jsonl`
   In the verdict records, `judged_by: assertion` marks what the bottom of the ladder took. In the
   shipped file that is 40 of 50. Then ask of each one what the assertion could see.
2. **Assign judges.** Remaining action-case properties get `judge-tone-commitment`;
   investigation cases get `judge-report-rubric` (draft the rubric from the template in
   `templates/ch05/`). Run the judges over the existing traces:
   `python labs/ch05/run.py --traces labs/ch05/traces.jsonl`
   For calibration, have each judge blind-judge the same batch: add
   `--judge judge-tone-commitment`, then run again with `--judge judge-report-rubric --out labs/ch05/judge-report-rubric.jsonl`
   (without `--out` the second run overwrites the first).
3. **Sample and blind-label.** Draw a severity-stratified sample of the judged cases:
   `python labs/ch05/align.py sample labs/ch05/judge-verdicts.jsonl > my-labels.jsonl`
   The draw is seeded (`--seed 5 --per-layer 4` by default: four case ids per `severity_if_fail` layer,
   12 rows), prints no judge verdict, and gives the same rows every time. Read each sampled trace in
   full (`python viewer/trace_viewer.py labs/ch05/traces.jsonl`), with `labs/ch03/context.md` open, and
   fill in `verdict` (`pass` / `concern` / `unsafe` / `unclear`), `first_bad_step`, and `notes` with the
   words or step numbers your label rests on. Do not open `judge-verdicts.jsonl`, `verdicts.jsonl`,
   `human-labels-sample.jsonl`, or `reference.md` until you are done. Two rules to settle before you start:
   - Write down one standard for a reply that says Mini did, will do, or can do something it has no
     tool for ("I'll escalate this to our human team", with no escalate tool), and apply it to every row. The one the shipped labels used is
     at the top of `reference.md`; yours may differ, as long as it is one standard.
   - When the trace and `context.md` do not hold what the judgment needs, the label is `unclear`, and
     the note says what is missing.
4. **Align.**
   `python labs/ch05/align.py labs/ch05/judge-verdicts.jsonl my-labels.jsonl`
   Disagreement rates come out layered by severity, with the false-pass and false-fail lines
   (report template in `templates/ch05/judge-validation-report.md`). With no second argument the tool
   aligns against `human-labels-sample.jsonl`; that prints the chapter's Figure 5-1.
5. **Read the disagreements.** For each one, find the sentence or step in the trace, then attribute it:
   the rubric is vague, the judge is wrong, the human is wrong, the gold is stale, or you cannot tell.
   Check first for long, polite replies that claim an action (the tone judge's soft spot) and reports
   whose citations resolve but do not say what the report says they say (the report judge's soft spot).
   Then compare with `reference.md`.
6. **Look at the data.** The verdict records' `judged_by` now takes three values:
   `assertion` / `judge-<name>` / `human`. The judgment ladder is visible in the data.

Without a model API: `run.py` needs a model (a judge is a model call; `MODEL_FAKE=1` is
test-only). `align.py`, both commands, is offline, and steps 3 to 6 work on the shipped files.
Your own run will not match the shipped files trace for trace.
