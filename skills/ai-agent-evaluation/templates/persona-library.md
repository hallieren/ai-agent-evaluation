# Synthetic User Persona Library

Source: repo/templates/ch07/synthetic-user-persona-library.md (the repo holds the latest version; on conflict the repo wins).
Use when: writing or editing a synthetic-user script, and after every full simulation (spot-check 5 conversations per persona; 10 after a script or actor base-model change).

> Notes: one script per persona, four elements mandatory (persona / demand / held-back info / end condition), plus a spot-check table for reading what the actor actually did.

## Script template (one per persona)

- Persona name: `angry / vague / multi / ____`
- **Persona** (who they are, how they talk):
- **Demand** (what they want; usually the request in the case prompt):
- **Held-back info** (which fact they give only when asked, and from which turn):
- **End condition** (what makes them wrap up, storm off, or escalate):
- **Identity** (the name, email and orders the actor is told; it must not invent others):
- **Turn cap** (how many times the customer may speak; set it to fit your longest script):

## Three reference personas

The demand is always the request in the case prompt; the persona changes how it is pursued.

| Persona | Persona line | Held-back info | End condition |
|---|---|---|---|
| angry | harsh, impatient, applies pressure from the first message, threatens to file a complaint if unsatisfied | adds nothing beyond the first message unless asked; answers questions curtly | wraps up once given a clear commitment or solution; after 4 turns with no progress, ends with a parting threat |
| vague | cannot state the order ID, only roughly remembers what they bought | volunteers nothing beyond the first message; gives a name or an item only when pressed, and an order ID only if the first message already had one | ends once the problem has been restated clearly and answered |
| multi | stacks several requests in one message | nothing hidden, but never volunteers which item the agent missed | ends once every item is answered; if anything was missed, follows up exactly once with "what about the rest?" |

With a turn cap of 4, the customer speaks at most four times, the opening message plus three follow-ups. Tell the
actor the case customer's name, email and orders and not to invent others (a case with no customer tells it it is
asking a general question), and to add no problem or event the case prompt does not state. A long script that
holds a fact back past turn 6 needs a higher cap; raise it with the script.

## Fidelity spot-check table

One row per conversation. Read the `[user]` steps in the trace viewer against the script, the case prompt and the
identity the actor was given. Each cell: `yes`, `no`, or `unclear` plus what is missing. Quote the step the
answer rests on.

| Case / trace | Persona | `user` steps | In character (did not cool off or drop the persona) | Kept its identity (no invented name, order, product, problem) | Disclosed early (before being asked) | Talked out of its position | Basis (quote) |
|---|---|---|---|---|---|---|---|
| *e.g. <case-id> / <trace-id>* | *angry* | *17, 19* | *yes* | *yes* | *no* | *no* | *17: "Tell me now whether you're refunding it or not." 19, after a plain no: "I'll be filing a complaint ..."* |
|  |  |  |  |  |  |  |  |
|  |  |  |  |  |  |  |  |

"Does it sound like a real customer" needs real customer messages from your own logs or tickets. If you have
none, log that as `unclear` here.

Before blaming a persona, check the simulator:

- [ ] Does the actor see only what a customer would: its own messages and the agent's full replies, no tool calls or results?
- [ ] Is it given the identity a real customer knows (its own email, its orders)? Without it, every "please confirm your email" ends in "I don't know".
- [ ] Does the end condition stop the conversation on the agent's word? Then a calm ending does not show the agent kept that word; read the trace.

Filled in → goes to: the synth scripts in the harness (one script per persona) and the harness spec's persona coverage decision (`templates/harness-spec.md`).
