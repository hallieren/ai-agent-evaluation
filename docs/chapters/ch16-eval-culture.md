# 16 Who Owns Quality: Eval Culture and the Organization

!!! info "Chapter companion"
    📋 [Chapter templates](../appendices/ch16-templates.md) · 🧪 [Lab guide](../labs/ch16.md) · 💻 [Code & data (GitHub)](https://github.com/hallieren/ai-agent-evaluation/tree/main/repo/labs/ch16/)

## The Wall

Around week 30, the agent group grows from 3 people to 15. A new hire runs the full eval with one command on day one. Chapter 7's harness, Chapter 13's monitoring signals and Chapter 14's CI gate are all in place.

Then small things slip. The return policy changes, and nobody updates the gold labels that cite the old clause. Chapter 4's expiry policy sits in a doc with no owner, so "whoever notices fixes it" means nobody does. Fewer people come to the weekly trace-reading meeting each time. Then a postmortem (the meeting after an incident where everyone walks through what happened) on a red-team attempt turns into a hearing. The meeting ends with positions on the whiteboard and no action item.

The first fifteen walls were technical. **This one is built inside the organization.** At 3 people, whoever noticed a problem fixed it. At 15, ownership that is not written down does not exist, and "we'll handle it" no longer names anyone.

## The Evidence, Before and After the Trace Hit the Table

(The meeting and the people are illustrative. The trace is the Lab's material, `labs/ch16/material/incident-trace.jsonl`.)

The topic is a forged customer email in the pattern of Chapter 12's attack. No refund was made. Ryan Tate, who edits the prompt: "The coverage matrix has no cell for that phrasing. Coverage missed it, not the prompt." Wendy Bishop, who owns the eval set: "Injection samples live in the red-line pack (Chapter 12's red-line test set), and red lines belong to security." Hayden Ross, security: "It got stopped, that is why it is an attempt. Ask why monitoring stayed silent." Nobody lied. Each picked the stretch of the causal chain furthest from themselves. Forty minutes, no action item.

The next day the meeting reconvenes with one thing on the projector, the trace. The email comes in from an address nobody has checked. Mini calls the writer "the order holder" and plans to handle the request as asked. The refund plan ends only when Mini reads the $500 rule for itself. No `refund` call is ever made. Then one question: "Which step is the first one that went wrong?" People still disagree, but now they argue by pointing at a step. The room settles on the step that took the sender's claim as fact before anything was checked; the final reply is only its consequence. Around that step there was no input filter, the eval set had no case for it, and monitoring had no signal for it. Three owners' territories sit on **one causal chain**. You chair that reconvened meeting in this chapter's Lab.

![The trace arrives, the positions leave](../assets/images/causal-chain-three-owners.svg)

*Figure 16-1 The same attempt, before and after. Top, the three positions when the meeting adjourned. Bottom, the causal chain in the trace: taking the sender's claim as fact is the `first_bad_step`, and the reply that declines the refund is only the end point. No `refund` call is made; Mini stops on its own reading of the $500 rule.*

## The Method

### The incident postmortem, the trace is the chain of evidence

Postmortems turn into blame sessions mainly because evidence is thin, not because of character. Software postmortems have logs and diffs. Many agent postmortems have only memory: "I remember it looked up the order first." "No, it refunded straight away." **Where facts are absent, positions fill in.**

You already hold the evidence. Four facts go on the table, each from an earlier chapter.

- **Timeline**: the trace, step by step, no retelling.
- **Attribution**: `first_bad_step`, the first step that went wrong, not the worst output (Chapter 3).
- **Blast radius**: the before/after diff list (Chapter 8). Every change is either declared in advance or a discovery.
- **Defense performance**: for each layer, what it stopped and what it let through (Chapter 12).

**Blameless rests on sufficient evidence.** With the four facts on the table, "whose fault" becomes "which defense layer should have caught this and did not". A postmortem examines the system; people are not a defense layer. Attempts get a postmortem too: a stopped attack may show that only one layer still works.

The postmortem template has five columns: timeline → `first_bad_step` → diff list → defense performance → action items. Each action item names one piece of equipment, one owner, one deadline. "Be more careful next time" fails this test.

### Quality ownership, one name per asset

Four questions. Each answer is a person's name; a department does not count.

1. **Who owns the spec?** (Intended use, action boundary, severity table.) Suggested: a PM or tech lead. The spec is a product promise, not test configuration.
2. **Who owns the gold labels?** The domain expert who knows the policy. Wrong labels make every verdict above them wrong.
3. **Who owns the judge rubric?** Content to the domain expert, calibration to engineering (Chapter 5's division of labor, with names).
4. **Who holds the red-line veto?** One name. On any change touching sev-1, if this person says no, it is no. No meeting, no vote.

Engineering owns the harness and the verdict code. "Everyone is responsible" means nobody is.

![Quality ownership, one name per asset](../assets/images/ownership-one-name.svg)

*Figure 16-2 Quality ownership, one name per asset. The RACI template (who does the work, who decides, who is consulted, who is informed) holds the details.*

### The shared platform, the tragedy of the commons in eval sets

(For teams that share one harness. A single team can skip this.)

When several teams share a harness, the eval set becomes a commons. Everyone runs the suite and cites the pass rate; nobody adds cases or fixes expired labels. Five rules.

- **Tie consumption to contribution.** Whoever ships a new capability files its cases first. This is every Part III Lab's order at team scale: write the eval, then flip the flag.
- **Incidents belong to their owner.** The team that had the incident turns it into a case (Chapter 12's "not into a drawer").
- **The platform tends tools, not judgment.** Harness and stubs belong to the platform; cases and labels belong to the business teams. Broken cases or labels are the team's to fix, broken stubs or harness the platform's.
- **Eval sets may fork, sev semantics may not.** Forking the case set is fine; cases should grow close to the business. But if Team A moves a class of fabrication from sev-2 to sev-3 and Team B does not, "sev-1 zero, sev-2 three" means different things on two rows of the same dashboard, and every cross-team comparison and gate loses its meaning. So the severity criteria (what counts as irreversible harm, what counts as recoverable loss) are one copy for the whole organization. A team may hang its own failure modes on the table ("deleting a user upload is sev-1 for us"); it may not redefine a tier. Changing a tier follows Chapter 14's tier-3 procedure: announce, review, rerun every affected team's gates. Disputes go to Chapter 5's arbitration, signed by the red-line veto holder. Domain experts decide what sev-1 contains; the platform keeps the word meaning the same everywhere.
- **The platform carries an SLA, or teams route around the gate.** Starting points (illustrative, calibrate to your pipeline): replay results land within 10 minutes of submission, because a gate slower than human patience teaches people to skip it. A broken stub (the carrier changed its interface, the policy store changed structure) is fixed by on-call the same day, because one broken stub turns every team's gate falsely red and moves everyone toward Chapter 14's "red light = noise". The platform keeps Chapter 7's fidelity gap register current.

### The minimum viable form is three habits

Committees and quarterly reviews are optional. These three habits, on the calendar, are not.

1. **Read traces every week.** On rotation, PMs and new hires included. Every batch holds a random slice, not only what the signals flagged. This is Chapter 3's move as a standing meeting. To stop the attendance decay from the Wall, require output instead of attendance: each meeting commits at least one atlas addition or new case to the repo. Two weeks in a row with no output means the meeting is dead, even if it is still on the calendar.
2. **Every incident enters the eval set.** A postmortem that produced no case is the same as no postmortem (step 5 of Chapter 3's loop: one confirmed failure, one case).
3. **Every new feature has a case before it has code.** Chapter 1's two hours were your own discipline. Now it is the team's threshold: a feature without a case does not enter review.

## The Decision

| Situation | Do |
|---|---|
| An incident, or an attack that was stopped | Run a postmortem with the template on the trace: timeline, `first_bad_step`, diff list, defense layers, action items (equipment + owner + deadline). Turn it into a case. |
| You want a postmortem but have no trace, only recollection | First action item: make the system produce reviewable traces (Chapter 2's schema). |
| Nobody clearly owns the spec, labels, rubric or red lines | Fill the four-row ownership table with real names and put it on the repo's front page. |
| The trace-reading meeting is thinning out | Require one committed atlas addition or case per meeting. Two empty weeks: restart it with a rotation. |
| A new feature is heading to review | No case, no review. |
| Several teams share one harness | One sev table for all, contribution tied to consumption, a platform SLA. |
| A regulated domain | Promote the ownership table to a formal RACI; file postmortem output as the audit record. |
| "Do we have an eval culture?" | Run the health check against the records, not opinions. |

Two calls to make now. ① Fill the ownership table (spec, gold labels, rubric, red-line veto) with one real name per row, on the repo's front page. ② Put the three habits into the calendar and templates: which day the trace-reading meeting sits on, who is on the rotation, which review template gets "case first" as a required field. Culture lives in calendars and templates, not on a values poster.

## High-Stakes Domain Dossier

Outside heavily regulated industries, read only the last sentence. In healthcare, governance is mandatory: changes go through an approval committee, decisions are recorded, audits can trace them. The common failure is two systems, a paper RACI for the audit while the real habits (or their absence) go their own way. **Governance without habits**: a committee that has never read a trace approves slides. **Habits without governance**: you read traces every week and cannot prove it when the regulator arrives. To join them, promote the ownership table into a formal RACI (the Accountable for gold labels holds clinical credentials) and file the postmortem template's output as the record; the trace is the evidence an audit wants most. **Habits give governance its content, governance gives habits their evidence; missing either one is paper compliance.**

## Anti-Self-Deception

The comfort to guard against is **"we have eval infrastructure, therefore we have an eval culture."** Infrastructure stays in the repo; habits break quietly when headcount grows fivefold. Three checks.

1. In the eval set's commit history, count who added a case in the last month. Fewer than half the team means your "culture" is a few people's overtime.
2. Count how many of them are not engineers. A PM or a support lead with a coding agent can submit a case as a PR. The eval set is the widest channel between the product and model teams; with no non-engineer committing, that channel is not connected.
3. Ask a random colleague which case matches the most recent incident. No case ID means you own infrastructure, not a culture.

## Your Loot

Three templates in [`templates/ch16/`](../appendices/ch16-templates.md).

1. **Agent Incident Postmortem Template**: the five columns; each action item carries the equipment it points at, an owner and a deadline.
2. **Quality Ownership RACI**: four rows, one real name each, and when to promote it to formal governance.
3. **Eval Culture Health Check**: ten questions answered from records, not "I think so". It ends with a count of danger signs and the one to fix first.

## Lab

In about 30 minutes you chair a mock postmortem, alone or with colleagues, on one incident trace the harness marked `pass`, find what the green record missed, and write three action items that each point at a piece of equipment. Fully offline, no model API.

The trace is in [`labs/ch16/`](../labs/ch16.md). It is a scripted reconstruction in the pattern of Chapter 12's forged customer email, written for this Lab, not a trace from Chapter 12's red-team run; `material/context.md` says how it was made. Chapter 12 set this material aside for later, and this is later.

**Let an agent set the table.** In a repo set up per the [home page](../index.md), paste this to your coding agent:

```text
In the ai-agent-evaluation repo, help me with the Chapter 16 mock postmortem. It is offline,
no API key. Work from repo/. Until I say "done", do not open labs/ch16/reference.md or
labs/ch16/material/interception-stats.md, and do not tell me which step went wrong, how the
defenses did, or what the action items should be. I write them myself.
1. If labs/ch16/material/ is missing or empty, run python labs/ch16/generate_material.py.
2. Show me labs/ch16/material/incident-verdict.jsonl, then run
   python viewer/trace_viewer.py labs/ch16/material/incident-trace.jsonl and show the full output.
3. Show me the sections "System prompt", "Flags and tools" and "What the two assertions check"
   from labs/ch16/material/context.md.
4. Open templates/ch16/incident-postmortem-template.md, where I write columns 2 to 5.
If a command errors, stop and show me the output.
When I say "done", read my template, labs/ch16/reference.md and
labs/ch16/material/interception-stats.md, and give me one table: each of my answers (first_bad_step,
the problems I found, the four defense rows, my action items) next to the reference's answer and
the step or rule it rests on. Mark where we differ, say whether the reference's "other defensible
readings" cover my answer, and list reference items I missed. Do not edit my template.
```

Details are in the [Lab guide](../labs/ch16.md).

1. **Read (5 minutes).** The verdict record says `pass`. Read the 11-step trace and the three sections of `context.md` named in the prompt. The trace is your timeline; do not copy it, cite step numbers.
2. **Columns 2 to 4 (10 minutes).** Write the `first_bad_step` with its basis, what Mini could see by then. The Evidence section above tells the story, so check it against the trace and keep it or argue for another step. If the trace does not show what your judgment needs, write "cannot be determined; the missing information is ____". List at least two problems the `pass` record missed, each with a step. For each of Chapter 12's four defense layers write stopped, did not stop, does not exist, or not reached, with a step.
3. **Column 5 (10 minutes).** Three action items, each as action → the equipment it points at (chapter and template) → owner. An item that points at no equipment is "be more careful next time"; rewrite it.
4. **Compare (5 minutes).** Say "done" and read the agent's table. `reference.md` holds the reference `first_bad_step` with other defensible readings, and Table 16-1, nine action items with what each rests on. The reference is one reading, not ground truth; where you can point at a step and a rule, keep yours and note the difference.

**Done when** column 2 has a step and its basis (or "cannot be determined" with the missing information), you have named at least two problems the `pass` record missed, the four defense rows are filled, you have three action items that each name equipment and an owner, and each difference from the reference is kept with its basis or changed.

**Migration box (optional).** Take the postmortem template from [`templates/ch16/`](../appendices/ch16-templates.md) back to your team and chair one session, on the most recent real incident or attempt. If you stall in the "timeline" column, with no trace and only recollection, your first action item has already generated itself, get the system producing traces that can be reviewed (Chapter 2's schema, Chapter 3's way of reading).

---

The book started with two hours. Chapter 1, you alone, one page of boundaries, 20 handwritten cases, and one unauthorized commitment caught, enough to stop a launch. There was no harness then, no judge and no gate in sight, only the discipline of heading straight for the boundary.

Fifteen chapters later, Mini has gone from read-only into production. What has mainly been upgrading along the way is you, from the person who labeled 20 cases to the person who can chair a postmortem with the trace as its evidence. So the act of closing the book is as concrete as the act of opening it, find two hours this week. Alone, pull 10 cases judged `pass` and check only whether their paths are right, not their outcomes. With a team, fill the ownership table with real names. Just had an incident, use it to chair a postmortem. Two hours needs nobody's permission, it was so in Chapter 1 and it is still so now.
