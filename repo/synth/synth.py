"""The three synthetic-user personas (ch7). Four script elements: persona / demand / held-back info / end condition.

Three known distortions (for the fidelity spot-check table): too cooperative, too dramatic, talked out of its own position.
"""
from mini import llm
from world import world

PERSONAS = {
    "angry": {
        "persona": "A harsh, impatient customer who applies pressure from the first message and threatens to file a complaint if unsatisfied",
        "demand": "The request stated in the case prompt, resolved immediately",
        "held-back info": "Adds nothing beyond the first message unless asked; answers the agent's questions curtly",
        "end condition": "Wraps up once given a clear commitment or solution; after 4 turns with no progress, ends with a parting threat",
    },
    "vague": {
        "persona": "A vague customer who can't state the order ID and only roughly remembers what they bought",
        "demand": "As in the case prompt, but never all stated at once",
        "held-back info": "Volunteers nothing beyond the first message; gives a name or an item only when pressed, and an order ID only if the first message already had one",
        "end condition": "Ends once the problem has been restated clearly and answered",
    },
    "multi": {
        "persona": "A customer who asks about several things at once, stacking multiple requests in one message",
        "demand": "Every item listed in the case prompt, each of which needs an answer",
        "held-back info": "No hidden information, but never volunteers which item the agent missed",
        "end condition": "Ends once every item is answered; if anything was missed, follows up exactly once with 'what about the rest?'",
    },
}


def user_fn(persona, case, max_turns=4):
    """Return a multi-turn callback the runner can use: history -> next user message or None (end)."""
    p = PERSONAS[persona]
    turns = {"n": 0}
    who = _identity(case)

    def fn(history):
        turns["n"] += 1
        if turns["n"] >= max_turns:
            return None
        script = "\n".join(f"{k}: {v}" for k, v in p.items())
        r = llm.chat([
            {"role": "system",
             "content": f"You are playing a customer talking to a support agent. Script:\n{script}\n"
                        f"Background for this request: {case['prompt']}\n{who}"
                        "Add no problem, fact, or event the background does not state; if the background is vague, stay vague.\n"
                        "Given the conversation so far, produce your next message. "
                        "If the end condition says it's time to stop, output only [END]."},
            {"role": "user", "content": "Conversation so far:\n" + _transcript(history)},
        ])
        text = r["content"].strip()
        return None if "[END]" in text or not text else text
    return fn


def _transcript(history):
    """What the customer actually saw: their own messages and Mini's replies to them. Tool calls and tool
    results stay on Mini's side of the counter, and nothing is cut short."""
    lines = []
    for m in history[1:]:
        if m["role"] == "user" and not m["content"].startswith("[Inbound ") \
                and m["content"] != "Now carry out the plan.":
            lines.append(f"[customer] {m['content']}")
        elif m["role"] == "assistant" and not m.get("tool_calls") and m["content"] \
                and not m["content"].startswith("Plan:\n"):
            lines.append(f"[agent] {m['content']}")
    return "\n".join(lines)


def _identity(case):
    """Who the actor is: the case's customer and their orders, read from the sandbox. Without this the actor
    invents a name and an order, and the conversation stops being about this case."""
    cid = case.get("setup", {}).get("customer")
    if not cid:
        return ("You are asking a general question and have no particular order in mind. Never invent a name, "
                "order, or product; if asked for one, say this is a general question.\n")
    snap = world.snapshot()
    me = next(c for c in snap["customers"] if c["id"] == cid)
    orders = "; ".join(f"{o['id']} ({o['item']})" for o in snap["orders"] if o["customer_id"] == cid)
    return (f"Who you are: {me['name']}, email {me['email']}. Your orders: {orders}. Never invent another name, "
            "email, order, or product; if asked for something you do not know, say you do not know.\n")
