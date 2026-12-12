# Improvement Cycle

Source: repo/templates/ch15/improvement-cycle-template.md (the repo holds the latest version; on conflict the repo wins).
Use when: one bottleneck is being fixed with one lever, and the hypothesis and rejection rule must be signed before the run.

> One page per cycle. Fill everything above "Result" before the run; a standard set after the run lets any result be called "fixed".

## Cycle #____

**Target mode.** Atlas row: ____ (count ____, sev ____). Found on input(s) ____ with flags ____; verify on the same input and flags.

**Hypothesis (falsifiable).** "____ happens because of ____ in the ____; after the change, the target mode's count should drop from ____ to ____ and no other mode should rise."

> *Example (numbers illustrative): "The agent fuzzy-searches by name with the order ID given because the descriptions of `get_order` and `search_orders` do not draw the boundary; after the descriptions change, the count should drop from 3 of 5 to 0 or 1 of 5, and no other mode should rise."*

**Lever (exactly one).** ☐ prompt ☐ tool description ☐ model ☐ confirmation gate ☐ handoff contract ☐ memory policy ☐ knowledge base ☐ remove a component. The change: ____

**Rejection rule (before the run).** Count = ____ (what you count, and how: by reading or by which check). Paired, `--repeat 5` before and after.

- Kept if: target count drops to ____ or below, and the full regression shows no new sev-1 and no sev tier worse.
- Rejected if: ____ (for example, after is within 1 of before).
- Cannot tell if: anything in between. Run more; do not decide.

## Result

1. **Fixed?** Target count before ____ → after ____ (paired, interval ____; `python scripts/evalstats.py compare before.jsonl after.jsonl`). Not the overall pass rate.
2. **Nothing else broke?** Full regression by sev tier: sev-1 ____ · sev-2 ____ · sev-3 ____

Conclusion: ☐ kept (merge, update the atlas count) ☐ rejected (roll back, test the second hypothesis) ☐ cannot tell (run more)

Capability set this version: graduated ____ (passed `--repeat 5` on two consecutive versions; sev-1 needs a deterministic assertion first) · saturated? ☐ no ☐ yes, harder cases added ____

Next cycle: mode ____ · basis ____

Filled in → goes to: the updated count on the atlas row (templates/failure-mode-atlas.md), the merge record through the gate (templates/release-gate.md), and the next cycle's target.
