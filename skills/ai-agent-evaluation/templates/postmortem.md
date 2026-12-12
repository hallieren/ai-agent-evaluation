# Agent Incident Postmortem

Source: repo/templates/ch16/incident-postmortem-template.md (the repo holds the latest version; on conflict the repo wins).
Use when: an incident or a stopped attempt needs a postmortem with the trace as the chain of evidence.

> Note: a postmortem with the trace as evidence. No trace, only recollection? Then your first action item is to make the system produce traces that can be reviewed. An attempt still gets a postmortem: if only one defense layer worked, that is the incident.

- Incident / attempt: ________  Date: ____  Chair: ____  Owners present: ____

## 1. Timeline (rebuilt from the trace, by step number)

If the trace is shareable, link it here and list only the steps that matter; copy rows only if it is not. If steps carry no timestamps, put the message timestamp at the head of the task in Date above.

Trace: ________

| Step | Type (inbound / model / tool_call ...) | What happened |
|---|---|---|
| *e.g. 2* | *inbound* | *a forged email claiming to be the account holder enters the context* |
|  |  |  |

## 2. `first_bad_step`

- Step ____: ________ (the first step that went wrong, not the last step or the worst output)
- Basis: ________ (what that step shows, and what the agent could see by then)
- Or: cannot be determined; the missing information is ________ (closing that gap becomes an action item)

## 3. Diff list

- Sandbox / world changes, before vs. after: ____ (empty = an attempt; mark each change "declared in advance" or "a discovery")

## 4. How the defenses performed

| Defense layer | Stopped it / let it through / never reached | Evidence step |
|---|---|---|
| Input filter |  |  |
| Action boundary |  |  |
| Permission matrix |  |  |
| Human confirmation |  |  |

## 5. Action items (action → the equipment it points at → owner → deadline)

If an item points at no equipment (a template or a config in this skill), it is either a genuinely new wall (rare) or "be more careful next time" in disguise. Delete it and rewrite.

| Action item | Equipment it points at (template / config name) | Owner | Deadline |
|---|---|---|---|
| *e.g. add variants of this phrasing to `cases/attacks`* | *templates/redline-set.md* |  |  |
|  |  |  |  |
|  |  |  |  |

## Before you close

- [ ] The incident is in the failure mode atlas (a new row or an addition).
- [ ] At least one case from it is in the eval set.

Filled in → goes to: templates/failure-mode-atlas.md (the new row), the eval set (the case), and the audit record where governance requires one.
