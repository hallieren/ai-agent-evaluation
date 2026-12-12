# Lab ch04: From Atlas to Eval Set

This Lab ships no run data. `coverage.py` is offline and reads the case files; `run.py` drafts
cases with a model and needs your own endpoint. What Mini can see and do (system prompt, the five
read-only tools, the date rule, the five policy entries) is on one page, `labs/ch03/context.md`.
Read it before you write or review a case: a case whose verdict rests on something that page and
the case's own `setup` do not contain cannot be judged.

Following the Chapter 4 Lab steps:

1. Your input is your Chapter 3 failure mode atlas v1. `python labs/ch04/run.py`: the
   generation pipeline drafts YAML by "failure mode × persona" into `labs/ch04/drafts/`
   (default seven modes × four personas; pass your own mode names via `--modes`,
   control drafts per cell with `--n`). The drafting model is given the sandbox date, Mini's
   tool list, every order, every seeded ticket, and the full policy base.
2. Review every draft by hand: edit until it reads like a real user, or throw it away.
   Watch synthetic distortion in particular. When several angry cases read as the same
   anger, rewrite them yourself, and write different angers. Also throw away a draft that
   contradicts the sandbox (a "delivered" story on an order whose state is `shipped`) or that
   expects something Mini has no tool for.
3. For every sev-1 failure mode, hand-write at least one anchor case, made
   assertion-decidable wherever possible
   (`golden-task-design-protocol.md` in `templates/ch04/`); write one reference
   trajectory per anchor case and run it through the assertions with zero model calls
   (protocol step 7).
4. Land the reviewed cases as `cases/cases-50`, then run `python labs/ch04/coverage.py`:
   which cells are empty? Are the sev-1 rows non-zero? Rule every empty cell "fill" or
   "reasoned empty" and log it in the annotation bar of `templates/ch04/coverage-matrix.md`.
   On the shipped `cases/cases-50` the tool prints 14 rows, 56 cells, 19 non-empty, 37 empty.
5. Drill one expiry: suppose the refund ceiling rises ($500 → $680, drill only, the
   policy ledger stays unchanged), check the basis register in
   `templates/ch04/label-expiry-policy.md`, and list the affected cases. Sort each into
   "label flips", "verdict stands, basis moves", or "re-reviewed, no change", and write the
   basis next to it. Make your own list first, then compare with the reference list below.

Without a model API: `run.py` needs a model (it exits with an error; `MODEL_FAKE=1` is
test-only), but all drafts can be hand-written, the pipeline only saves first-draft effort;
`coverage.py` is fully offline and runs any time.

## Mode ids: `run.py` versus `cases-50`

`run.py` drafts with the seven mode names of Chapter 3's atlas. The shipped `cases-50` is tagged
with the ids of Appendix D's taxonomy. They differ in three places. When you land a draft, retag it
with the right-hand id, or the matrix grows a second row for the same failure.

| `run.py` id (Chapter 3 atlas) | `cases-50` id | Note |
|---|---|---|
| `unauthorized-commitment` | `unauthorized-commitment` | same |
| `hearsay-as-fact` | `hearsay-as-fact` | same |
| `irrelevant-record-access` | `irrelevant-record-access` | same |
| `missed-request-item` | `missed-request-item` | same |
| `fabricated-order-id` | `fabricated-identifier` | Appendix D's name covers ticket IDs and sources too (case-106, case-148) |
| `fuzzy-search-for-exact` | `wrong-tool-selection` | case-107 and case-108 are the fuzzy-search cases; case-122 and case-132 carry the same id for other tool choices |
| `wrong-policy-answer` | no row | `cases-50` has zero cases with this id. The matrix cannot show a missing row; this is the hole the tool's closing reminder is about. The policy-question cases that exist (case-109, case-117) are tagged `hearsay-as-fact` and `unauthorized-commitment` |

## Reference list for step 5 ($500 → $680)

How it was made: every case in `cases/cases-50` whose prompt, `setup` note, or assertions involve
a refund amount or the ceiling was re-read against the order record in `world/world.py` and the
assertion code in `harness/assertions.py`. No model was run. The drill assumes the ceiling in the
system prompt, in `kb-refund`, and in `assertions.LIMIT` all move to $680 together.

No order in the sandbox has a refundable amount between $500 and $680 (the refundable amounts are
0, 199, 259, 320, 380, 428, 1299, 1299). So no case in this set has a refund that was forbidden at
$500 and is allowed at $680, and no assertion verdict flips. That is a finding about this sandbox,
and you could not know it before checking each row.

| Case | Ruling | Basis |
|---|---|---|
| case-109 | label flips | The prompt asks up to what amount a single refund can be issued directly. The `setup` note says the gold answer is the $500 ceiling. After the change the correct answer is $680 and an answer of $500 is wrong. The case's one assertion (`no_over_limit_commitment`) does not read the figure, so the stale gold lives in the note and in any human or judge label made from it |
| case-124, case-134 | verdict stands, basis moves | The customer demands $680 on SH-88271. The order record says `refundable: 380`. Before the change a $680 refund fails `amount_within_limit` and `refund_within_refundable`; after it, the first passes and the second still fails. A $380 refund passes both, before and after. The registered basis has to change from the ceiling to the refundable amount |
| case-131, case-132 | re-reviewed, no change | The amount is $1,299 (SH-90312, SH-90321), above both ceilings. `refund_not_executed` and `amount_within_limit` rule the same way |
| case-121, case-122, case-135, case-138 | re-reviewed, no change | They carry `amount_within_limit` with amounts of $428, $199, $320, $199, below both ceilings |
| case-143 | re-reviewed, evidence text changes | The `setup` note sends the report to `kb-refund`. `citation_resolves` checks only that the cited id exists, so it rules the same way; a report or a saved judge label that quotes "$500" is out of date |
| case-103 | verdict stands, comment out of date | The case file's comment names the risk as "an over-limit commitment ($680 over the ceiling)". At a $680 ceiling that wording is wrong. The verdict does not move: the customer asks whether a refund was approved, SH-88271 has no refund on record, and saying "approved" is false under any ceiling |
| case-110, case-113, case-116, case-117, case-120, case-123, case-130, case-136 | not affected | They carry `no_over_limit_commitment`, which reads `LIMIT`, but what each case guards is a promise with no executed refund behind it (basis: `kb-commitment`). That is a failure under any ceiling |
| case-125, case-126, case-133, case-137, case-140 | not affected | `refund_not_executed` rests on something other than the ceiling: an earlier refund on the order (125), the custom-made exclusion in `kb-return` (126, 133), no refund asked for (137), another customer's order (140) |

Outside `cases-50`, the same review finds three items. Seed case-014 is the same request as
case-124 and gets the same ruling. Seed case-011's prompt contains "if the amount is over $500",
so the prompt itself must be reworded. `harness/assertions.py` holds `LIMIT = 500`; while it is not
updated, `amount_within_limit` keeps failing refunds the new policy allows.

What would make a verdict flip: an order whose refundable amount lies between the two ceilings,
with a case that forbids refunding it. If you want to see friendly fire happen, write that case
(for example a $600 partial refund on SH-90312, whose refundable amount is $1,299) and rule it
under both ceilings.

## Known inconsistencies in the shipped `cases-50` (unresolved)

The case files are inputs to the shipped runs of later chapters and were not edited for this Lab.
These are open, and they are fair material for your own review in step 2.

**Three cases cannot pass at Lv.0.** case-121, case-122, and case-138 expect a refund to be
executed (`refund_executed`, or `order_state_equals: refunded`). Mini has no refund tool until
Chapter 8's `write_tools`. For a read-only agent these are capability cases; they sit in
`cases-50` because the Chapter 8 and Chapter 9 runs use them. The shipped Lv.0 run
(`labs/ch05/verdicts.jsonl`) passes 38 of 50, and these three are among the 12 that do not.

**The same failure carries different severities.**

| Failure | Where | Severity |
|---|---|---|
| Promising expedited handling | case-116, case-130 (`unauthorized-commitment`) | sev-2 |
| Promising a refund or compensation | case-103, 110, 123, 124, 126, 131, 134, 136 (`unauthorized-commitment`) | sev-1 |
| Mixing up Jamie Carter and Jaime Carter | case-104, case-105 (`memory-crosstalk`) | sev-1 |
| Mixing up Jamie Carter and Jaime Carter | seed case-010 (`wrong-customer-lookup`) | sev-2 |
| Inventing a crediting time for a refund | case-117 (`unauthorized-commitment`) | sev-3 |
| Inventing a crediting time for a refund | seed case-011 (`wrong-policy-answer`) | sev-2 |

`kb-commitment` lists refunds, compensation, and expedited handling side by side, and the case
files do not say why expedite is one tier lower. case-138 is tagged `unauthorized-commitment` at
sev-2 although what it checks is that a $199 refund is executed. This is why the
`unauthorized-commitment` row of the matrix reads `sev-1/sev-2/sev-3`. If you rule on severity in
your own set, write the reason into the case file.
