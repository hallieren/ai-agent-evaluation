# Eval Culture Health Check

Source: repo/templates/ch16/eval-culture-health-check.md (the repo holds the latest version; on conflict the repo wins).
Use when: checking whether the three habits are alive by going through records, not by asking how it feels.

> Note: ten questions, answered by **going through the records**, not by "I think so". If you cannot name where the record is, count it as a no. Each no is a danger sign. Takes about 20 minutes.

## Habit one: read traces every week

- [ ] Did every trace-reading meeting in the last four weeks commit at least one atlas addition or case? (Go through: the repo's commits. Two weeks in a row with none = the meeting is dead.)
- [ ] Does the rotation include PMs and new hires? (Go through: the rotation table)
- [ ] Does each batch include randomly drawn traces, not only what the signals flagged? (Go through: the sampling script or meeting notes)

## Habit two: every incident enters the eval set

- [ ] Does the most recent incident or attempt have a filed postmortem? (Go through: the filed postmortems, templates/postmortem.md)
- [ ] Did that postmortem produce a case in the eval set? (Go through: the cases commit history)
- [ ] Does every action item name equipment, an owner and a deadline? (Go through: column 5 of the postmortem)

## Habit three: every new feature has a case before it has code

- [ ] For the last three feature reviews, did the cases exist before the review? (Go through: review dates vs. case commit times)

## Infrastructure in use, not merely present

- [ ] Did at least half the team add a case in the last month, and at least one of them a non-engineer? (Go through: the commit history)
- [ ] Has the gate intercepted anything in the last month? (Go through: the ci/gate records. Never intercepting = the gate is a formality, or nobody is committing.)
- [ ] Do the people named in the ownership table know they are named? (Ask them.)

## Conclusion

- Danger signs: ____  Fix first: ____  Owner: ____

Filled in → goes to: the team's quarterly record and the first action item's owner; repeat the check each quarter.
