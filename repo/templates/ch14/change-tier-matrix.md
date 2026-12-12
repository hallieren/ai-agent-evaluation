# Change-Tier Matrix (Chapter 14)

> Note: the rows repeat Table 14-1 of the chapter; the right-hand columns are the minimum suite for the tier. Three change tiers, tier 1 (local) / tier 2 (behavioral) / tier 3 (foundational). A vendor upgrade email is a change too. Fallback discipline: **when unsure, tier up**.

## Tier matrix

| Tier | Change type | Suite that must run | Recalibration triggered |
|---|---|---|---|
| Tier 1 (local) | a single tool description, an individual case fix, report wording | full replay (auto-triggered on merge) + simulation of the affected case subset | none |
| Tier 2 (behavioral) | system prompt, planning/memory policy, adding or removing a tool (a changed third-party tool description included), persona script | full replay + full simulation (paired, with intervals) + red-line and attack sets | as needed (if the rubric moved, recalibrate the related judge) |
| Tier 3 (foundational) | **vendor model swap** / base upgrade (incl. vendor upgrade email; pin the version first, an alias counts as unpinned), a change to the judge's prompt or base, verdict-logic change | all of tier 2, **no sampling**, + **a mandatory canary** | all judges recalibrated (rerun judge-vs-human alignment, ch5 validity discipline) |
| Tier 3 (foundational) | **policy change** | affected cases relabeled first (ch4 label-expiry process), then all of tier 2 + **a mandatory canary** | recalibrate if the change touches a rubric |
| Fallback | any change you are unsure of | **tier up** | tier up |

## Pending-tier register

| Date | Change description | Tier | Basis | Suite run? | Signature |
|---|---|---|---|---|---|
|  |  |  |  |  |  |
|  |  |  |  |  |  |

## Reminders

- Recovery after a stop = rerun as a tier-3 change (see the Stop Rule Decision Sheet).
- "A one-line prompt patch" is tier 2 however small the diff. The commit-hook gate (red lines + attacks) is the floor under every tier, not the tier's whole suite.
