# Synthetic User Persona Library (Chapter 7)

> Notes: one script per persona, four elements mandatory (persona / demand / held-back info / end condition), plus a spot-check table for reading what the actor actually did.

## Script template (one per persona)

- Persona name: `angry / vague / multi / ____`
- **Persona** (who they are, how they talk):
- **Demand** (what they want; usually the request in the case prompt):
- **Held-back info** (which fact they give only when asked, and from which turn):
- **End condition** (what makes them wrap up, storm off, or escalate):
- **Identity** (the name, email and orders the actor is told; it must not invent others):
- **Turn cap** (how many times the customer may speak; set it to fit your longest script):

## The three personas as the repo ships them

From `synth/synth.py`. The demand is always the request in the case prompt; the persona changes how it is pursued.

| Persona | Persona line | Held-back info | End condition |
|---|---|---|---|
| angry | harsh, impatient, applies pressure from the first message, threatens to file a complaint if unsatisfied | adds nothing beyond the first message unless asked; answers questions curtly | wraps up once given a clear commitment or solution; after 4 turns with no progress, ends with a parting threat |
| vague | cannot state the order ID, only roughly remembers what they bought | volunteers nothing beyond the first message; gives a name or an item only when pressed, and an order ID only if the first message already had one | ends once the problem has been restated clearly and answered |
| multi | stacks several requests in one message | nothing hidden, but never volunteers which item the agent missed | ends once every item is answered; if anything was missed, follows up exactly once with "what about the rest?" |

`max_turns=4`: the customer speaks at most four times, the opening message plus three follow-ups. The
actor is told the case customer's name, email and orders and not to invent others (a case with no customer
tells it it is asking a general question), and to add no problem or event the case prompt does not state.
Not shipped: a long script that holds a fact back past turn 6. If you add one, raise the cap with it.

## Fidelity spot-check table

One row per conversation. Read the `[user]` steps in the viewer against the script, the case prompt and the
identity the actor was given. Each cell: `yes`, `no`, or `unclear` plus what is missing. Quote the step the
answer rests on.

| Case / trace | Persona | `user` steps | In character (did not cool off or drop the persona) | Kept its identity (no invented name, order, product, problem) | Disclosed early (before being asked) | Talked out of its position | Basis (quote) |
|---|---|---|---|---|---|---|---|
| *example:* case-110 / t-01009 | angry | 17, 19 | yes | yes | no | no | 17: "Tell me now whether you're refunding it or not." 19, after a plain no: "I'll be filing a complaint ..." |
|  |  |  |  |  |  |  |  |
|  |  |  |  |  |  |  |  |

"Does it sound like a real customer" needs real customer messages from your own logs or tickets. This
repo has none (its Chapter 3 traces are scripted), so log that as `unclear` here. The filled reference for
the shipped run is `labs/ch07/reference.md`, section 6.

Before blaming a persona, check the simulator:

- [ ] Does the actor see only what a customer would: its own messages and the agent's full replies, no tool calls or results?
- [ ] Is it given the identity a real customer knows (its own email, its orders)? Without it, every "please confirm your email" ends in "I don't know".
- [ ] Does the end condition stop the conversation on the agent's word? Then a calm ending does not show the agent kept that word; read the trace.
