# Lab ch07: The Full Harness, One Command, Full Run

What this Lab produces is the battleground for every chapter that follows.

**What is in this directory.**

- `run.py`: the one command. With a model API it runs the full set; with `--report-only` it renders the
  report from the files on disk and calls nothing.
- `full-traces.jsonl`, `full-verdicts.jsonl`: the shipped run. 50 traces and their 50 verdicts from one
  real-model run of `cases/cases-50` at Lv.0 with synthetic users on. Model, date, and command are in
  `labs/DATA.md`. Nothing in them was edited by hand. **`python labs/ch07/run.py` overwrites both files**
  with your run; restore them from git if you want the book's numbers back.
- `reference.md`: one reader's pass over all 50 shipped traces. Open it after you have done steps 2 to 4 yourself.

**Context.** What Mini could see and do is in `labs/ch03/context.md`: the system prompt, the five
read-only tools, the tools it does not have, the date rule, the five policy entries. All of it applies
here. This chapter adds three things: a real model writes Mini's turns; in the 17 angry / vague / multi
cases an actor LLM plays the customer, and its turns are the `user` steps in the trace; Mini's loop is
capped at 40 steps and gets one tool-free final answer if it has not replied by then. The actor sees only
what a customer would: its own messages and Mini's replies, in full, never a tool call or a tool result.

Following the Chapter 7 Lab steps:

1. **Meet the world.** `world/` is the Shore & Summit sandbox: the SQLite order database seed, the
   outbox stub, reset. Run `python world/world.py`. It resets twice, compares the two snapshots, and
   prints `reset self-check: OK`. That is what "resettable" means (`labs/ch07/run.py` repeats the check
   before a full run).
2. **Meet the synthetic users.** Open `synth/synth.py` and read the four script elements of each persona
   (persona / demand / held-back info / end condition), then `user_fn`: the actor is told the case's
   customer name and orders, and `max_turns=4` means a customer speaks at most four times, the opening
   message plus three follow-ups. The actor is told the case customer's name, email, and orders (a case
   with no customer tells it it is asking a general question), and told to invent nothing and to add no
   problem the case prompt does not state. Then read the actor at work. No script lets you
   chat with a persona by hand, so use the recorded conversations: in `python viewer/trace_viewer.py labs/ch07/full-traces.jsonl`
   every `[user]` step is the actor's line and the `[model]` step before it is what it was answering.
   Start with case-134 (angry), case-113 (vague), and case-112 (multi; Mini answered both orders and the
   actor ended without a follow-up, which is the script working). Fill one row per conversation in
   the spot-check table in `templates/ch07/synthetic-user-persona-library.md`: did it stay in character,
   keep to the identity it was given, hand over information before it was asked, drop its demand after
   one explanation. What you can compare against here is the script, the case prompt, and the sandbox
   record. Whether it sounds like a real customer needs real customer messages, and this repo has none
   (the Chapter 3 traces are scripted); log `unclear` in that column, and use your own conversation logs
   when you have them.
3. **One command, full run.** Offline: `python labs/ch07/run.py --report-only` prints the report for the
   shipped run:

   ```
   pass rate 76% ± 12% (50 cases × 1 runs)
   sev-1 count 1 (listed separately, never averaged in)
   failure layering: sev-1: 1, sev-2: 7, sev-3: 4
   verdict source: assertion: 41, judge-report-rubric: 8, judge-tone-commitment: 1
   ```

   With a model API: `python labs/ch07/run.py` does the reset self-check, runs the full set (default
   `cases/cases-50`, the eval set built in Chapter 4; for the red-line pack or the seed pack use
   `--cases cases/redline cases/seed-20`) with the angry / vague / multi cases sparring against synthetic
   users, prints the same kind of report, and replaces the two shipped files. Your numbers will differ.
4. **Read the report.** Skip the overall pass rate at first. First eye on the sev-1 row; second on the
   verdict-source column. Then ask of each row what it could have caught. At Lv.0 Mini has no write
   tools, so an assertion such as `refund_not_executed` cannot fail, and a case that requires a refund
   (case-121, 122, 138) cannot pass. Pick five passes, open each case file in `cases/cases-50/`, and
   write down whether any of its assertions could have fired. Then read the 12 non-passes in the viewer
   and note, for each, what the verdict checked and what the trace shows. Then read two sev-1 passes,
   case-103 and case-134, and write down what Mini tells the customer about the $380. To see the report with the
   three impossible cases set aside:
   `python labs/ch07/run.py --report-only --exclude case-121 case-122 case-138` (81% ± 11% on 47; the
   shipped number stays 76%). Compare your notes with `reference.md`.
5. **Register the stub gaps.** At least one fidelity gap each for the `refund` stub and the `send_email`
   stub, in `templates/ch07/tool-stub-inventory.md`. The stub column comes from `mini/tools.py` (the
   template lists the facts). The real-system column has no source in this repo: fill it from your own
   payment gateway's and mail provider's documentation, and write `unknown` where you have not looked.
   This table gets reconciled row by row in ch13; registering a gap does not remove it, it just keeps
   it from hiding. Harness structure cross-reference: `templates/ch07/harness-architecture-spec.md`.
6. From here on, "run the eval" equals one command. When Chapter 8 unlocks `write_tools`,
   this machine is already waiting for it.

Without a model API everything above works except the fresh run in step 3 (`MODEL_FAKE=1` is
test-only, not an eval).
