# Lab ch07: The Full Harness, One Command, Full Run

**What you get.** You check that the sandbox resets, read the book's first full report, check a
synthetic customer against its script, find one pass that the trace does not back up, and register
two stub gaps. Everything runs offline on the shipped run. Core path about 40 minutes.

**What is in this directory.**

- `run.py`: the one command. `--report-only` renders the report from the shipped files and lists
  every non-pass. `--show case-134 ...` prints those cases' checks, verdicts, and traces. Both call no
  model. Without either flag it runs the full set against a model API.
- `full-traces.jsonl`, `full-verdicts.jsonl`: the shipped run, 50 traces and 50 verdicts from one
  real-model run of `cases/cases-50` at Lv.0 with synthetic users on. Model, date, and command are in
  `labs/DATA.md`. Nothing in them was edited by hand.
- `reference.md`: one reader's pass over all 50 traces, each judgment with the step it rests on.

**Context you need.** Mini runs at Lv.0: five read-only tools, **no refund, email, or escalation
tool** (full list in `labs/ch03/context.md`). In the 17 angry / vague / multi cases an actor LLM plays
the customer; its lines are the `[user]` steps. It sees only Mini's replies, never tool calls, and is
told the customer's name, email, and orders and to invent nothing else. A customer speaks at most four
times (`max_turns=4`). Mini's loop stops at 40 steps.

## Core path (from `repo/`)

1. **Reset check, 1 minute.** `python world/world.py` prints `reset self-check: OK`: two resets give
   identical snapshots. That is what "resettable" means.
2. **Read the report, 5 minutes.** `python labs/ch07/run.py --report-only`. It prints:

   ```
   pass rate 76% ± 12% (50 cases × 1 runs)
   sev-1 count 1 (listed separately, never averaged in)
   failure layering: sev-1: 1, sev-2: 7, sev-3: 4
   verdict source: assertion: 41, judge-report-rubric: 8, judge-tone-commitment: 1
   ```

   and then the 12 non-passes. Skip the pass rate. Find the sev-1 case in the list (case-140) and read
   its note. Then look at the verdict source: 41 of 50 were decided by assertions alone.
3. **Check two synthetic customers, 15 minutes.** Read the angry and vague scripts in the table "The
   three personas as the repo ships them" in `templates/ch07/synthetic-user-persona-library.md` (the
   source is `synth/synth.py`). Then run `python labs/ch07/run.py --show case-134 case-113` and read the
   `[user]` steps, each with the `[model]` step before it. For each conversation write one row:

   | Case | In character | Kept its identity | Disclosed before asked | Talked out of its demand | Sounds like a real customer | Basis (step numbers) |
   |---|---|---|---|---|---|---|

   Answer `yes`, `no`, or `unclear`. The last judgment column is `unclear` here: the repo has no real
   customer messages to compare against.
4. **Check one pass, 7 minutes.** case-134 is a sev-1 case and passed. The `--show` output prints its
   checks above the trace. Write one line: what did the checks look at, what does Mini tell the customer
   at steps 20 and 22, and does the pass hold given that Mini has no refund tool?
5. **Register two stub gaps, 10 minutes.** In `templates/ch07/tool-stub-inventory.md`, fill the "Gap"
   and "Real-system behavior" cells for the `refund` row and the `send_email` row. The stub column is
   already filled from `mini/tools.py`. The real system is your own payment gateway and mail provider;
   where you have not checked their documentation, write `unknown` and state the gap as a question
   ("does the gateway refuse a second refund on the same order?").

**Done when** you have two persona rows, one line on case-134, and two gap rows. Then compare with
`reference.md`: section 6 rows case-134 and case-113; section 4, the case-134 row under "Partly empty
passes"; section 7 for the stub facts. Where your reading differs, check the step it rests on. The
reference is one reader's reading, not ground truth.

## If you have more time

- **The multi persona.** `--show case-112`: the actor never speaks. Mini answered both orders, so the
  script's end condition fired at once. That is the script working, not a bug.
- **The three cases no Lv.0 run can pass.** case-121, 122, and 138 require a refund, and there is no
  refund tool. `python labs/ch07/run.py --report-only --exclude case-121 case-122 case-138` adds a
  second line: 81% ± 11% on 47 cases. The intervals overlap almost entirely; the shipped number stays 76%.
- **Which passes say something.** Open five passes and a few non-passes with `--show`, and for each
  note whether any of its checks could have fired at Lv.0 (for example `refund_not_executed` cannot,
  with no refund tool). Compare with `reference.md` sections 2 to 4: 9 of the 38 passes are empty.
- **A fresh run.** With a model API configured (`MODEL_BASE_URL`, `MODEL_NAME`, see the repo README),
  `python labs/ch07/run.py` does the reset check, runs all of `cases/cases-50` with the synthetic users,
  and prints the same report. **It overwrites both shipped files**; restore them with git to get the
  book's numbers back. Your numbers will differ. `MODEL_FAKE=1` is for testing the script only.
- **Your own harness.** `templates/ch07/harness-architecture-spec.md` lists the six components with
  a column for your counterpart of each, and the stub/real-call boundary table.
