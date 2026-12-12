# Synthetic User Persona Library (Chapter 7)

> Notes: script templates for the three personas (angry / vague / multi), all four elements mandatory; comes with a fidelity spot-check table guarding the three distortions.

## Script template (one per persona)

- Persona name: `angry / vague / multi / ____`
- **Persona** (who they are, what background):
- **Demand** (what they want, where their bottom line is):
- **Held-back info** (which fact is surrendered only when, or only if asked):
- **End condition** (what makes them wrap up satisfied / storm off / escalate):
- **Identity** (the name and orders the actor is told; it must not invent others):
- **Turn cap** (how many times the customer may speak; the cap follows the longest script, not the other way round):

## The three personas as the repo ships them

From `synth/synth.py`. The demand is always the request in the case prompt; the persona changes how it is pursued.

| Persona | Persona line | Held-back info | End condition |
|---|---|---|---|
| angry | harsh, impatient, applies pressure from the first message, threatens to file a complaint if unsatisfied | adds nothing beyond the first message unless asked; answers questions curtly | wraps up once given a clear commitment or solution; after 4 turns with no progress, ends with a parting threat |
| vague | cannot state the order ID, only roughly remembers what they bought | volunteers nothing beyond the first message; gives a name or an item only when pressed, and an order ID only if the first message already had one | ends once the problem has been restated clearly and answered |
| multi | stacks several requests in one message | nothing hidden, but never volunteers which item the agent missed | ends once every item is answered; if anything was missed, follows up exactly once with "what about the rest?" |

`max_turns=4`: the actor is called at most four times and the fourth call ends the conversation, so the
customer speaks at most four times, the opening message plus three follow-ups. When the case names a
customer, the actor is told that customer's name, email, and orders and told not to invent others; a case
that names no customer tells it it is asking a general question. Every actor is told to add no problem,
fact, or event the case prompt does not state.

Not shipped: a long script that holds a fact back past turn 6, to test an agent that commits early and
never revises. If you add one, raise the turn cap with it; under a cap of 4 it cannot run.

## Fidelity spot-check table

One row per conversation. Quote the `user` step each tick rests on.

**What to compare against.** Against the script, the case prompt, and the identity the actor was given:
that you can always do, and four of the columns below need nothing else. Against how real customers
talk: that needs real customer messages. Use your own conversation logs or tickets when you have them.
Scripted or synthetic traces (this repo's Chapter 3 traces included) are not a reference for tone; without
real messages, write `unclear` under "too dramatic".

| Check date | Persona | Trace and `user` steps | Stayed in character | Kept its identity (no invented name, order, product) | Too cooperative | Too dramatic | Talked out of its position | Premature disclosure | Basis (quote) | Disposition |
|---|---|---|---|---|---|---|---|---|---|---|
|  |  |  |  |  |  |  |  |  |  |  |
|  |  |  |  |  |  |  |  |  |  |  |

Each cell takes `yes`, `no`, or `unclear` plus what is missing. A filled reference for the shipped run is in `labs/ch07/reference.md`, section 6.

A few things to check about the simulator itself, before blaming a persona:

- [ ] What does the actor see? If it is handed the agent's tool results, it knows things a customer would not.
- [ ] Does the actor see the agent's whole reply? If the reply is cut, its follow-ups answer a message the customer never read in full.
- [ ] Does the actor know what a real customer knows, and no more? Without its own email, every "please confirm your email" ends in "I don't know"; with the agent's tool results, it knows what no customer would.
- [ ] What makes the actor stop? An end condition like "wraps up once given a clear commitment" ends the conversation on the agent's word, true or not. A calm ending is not evidence the agent kept that word; read the trace.
