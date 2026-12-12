# Bottleneck-to-Lever Mapping

Source: repo/templates/ch15/bottleneck-lever-mapping.md (the repo holds the latest version; on conflict the repo wins).
Use when: an atlas row has a suspected component and one lever must be chosen by evidence before anything changes.

> Use it backwards: start from the failure mode, then look up the lever. One lever per cycle.

## Eight levers × failure classes

| Lever | Failure class it treats | Cost and blast radius (regression width) |
|---|---|---|
| Edit the prompt (system instructions) | Behavior and phrasing: unauthorized commitment, answering flat when it should escalate, tone | Cheap; but globally coupled, any trajectory can be caught in it, **full regression is mandatory** |
| Edit the tool description | Wrong tool choice, wrong parameters, hallucinated tools | Cheap and narrow: only trajectories that use that tool are touched |
| Swap the model | Capability failures: several modes running high at once, nothing else moves them | Most expensive: the judge is fully recalibrated, and change tiers (templates/change-tiers.md) put you on the largest suite |
| Add a confirmation gate (a row in the permission matrix) | Irreversible actions: duplicate refunds, unauthorized execution | Doesn't lower the error rate, lowers the harm; the price is human confirmation volume |
| Edit the handoff contract | Multi-agent context loss, reviewing off a summary | Medium; only the subagent path is touched |
| Fix the memory policy | Crosstalk, misremembering, cross-session contradictions | Medium; must be verified with multi-session replay |
| Fix the knowledge base or retrieved content | Grounding failures: the policy document itself is wrong or stale, the agent cites it correctly and answers entirely wrong | Cheap; touches every trajectory citing that content, and triggers gold-label relabeling (label-expiry policy) |
| Remove a component (a prompt instruction, a validation layer, a tool, a context reset) | Stale scaffold assumptions: patches written for the old model fighting each other on the new one, the cost tail | Cheap; blast radius same as the prompt, full regression is mandatory; verified by the non-inferiority criterion, and if nothing degrades the simpler version stays |

No lever reaches it -> add a gate: the harm goes behind human confirmation. Fine-tuning is not a lever here; a fine-tuned model is a new model (tier 3, judge recalibrated, largest suite).

## Check before you move it

- [ ] Was this lever chosen by **evidence** or by **habit**? (The habit is the prompt.)
- [ ] Two plausible components? Write both as falsifiable hypotheses. Traces favor neither: test the smaller blast radius first. Traces favor one: test it and pay its regression width.
- [ ] Only one lever moves this cycle.

Record: failure mode ____ · candidate levers ____ · chosen ____ · evidence ____

Filled in → goes to: the Lever field of templates/improvement-cycle.md and the tier ruling in templates/change-tiers.md.
