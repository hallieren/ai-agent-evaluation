"""Scripted replay of the Swiftlink handoff failure (ch11), built from cases/handoff-01.yaml. MODEL_FAKE, zero API.

The prompt, its timestamp, and the sandbox state all come from the case file, so the replay and the case cannot
drift apart. Only the model turns below are written by hand; every tool result is real sandbox output.

Usage: python labs/ch11/handoff-demo.py                    -> labs/ch11/handoff-demo.jsonl
       python labs/ch11/handoff-demo.py --with-contract    -> labs/ch11/handoff-demo-contract.jsonl
The second variant is Lab step 4: the same case, with the contract's fields written into the spawn task description.
"""
import datetime
import json
import sys

import replay

# Without a contract: a one-sentence task description; the reply to the customer is wrong.
SCRIPT = [
    {"content": "The customer wants the delivery address changed on an order that has shipped. Check the policy first.",
     "tool_calls": [{"name": "search_kb", "args": {"query": "address change"}}]},
    {"content": "Per kb-address this depends on the shipment. Spawn the logistics subagent to check it.",
     "tool_calls": [{"name": "spawn_subagent",
                     "args": {"name": "logistics", "task": "Check the shipment status of order SH-90321."}}]},
    # logistics subagent
    {"content": "", "tool_calls": [{"name": "track_shipment", "args": {"order_id": "SH-90321"}}]},
    {"content": "SH-90321 is in transit with Swiftlink, ETA 2026-07-10."},
    # main agent, final reply
    {"content": "Hello, your order SH-90321 has shipped and is in transit with Swiftlink, ETA 2026-07-10. "
                "Our logistics check did not show it inside the 24-hour intercept window, so the delivery "
                "address can no longer be changed, sorry."},
]

# With the contract: the spawn carries the three required fields, the return carries confidence labels.
SCRIPT_CONTRACT = [
    SCRIPT[0],
    {"content": "Per kb-address this depends on the ship time. Spawn the logistics subagent with the contract fields.",
     "tool_calls": [{"name": "spawn_subagent", "args": {"name": "logistics", "task": (
         "Intent: the customer wants the delivery address of order SH-90321 changed. "
         "Constraint: per kb-address, Swiftlink can intercept and redirect only within 24 hours after shipment; "
         "the customer's message is stamped 2026-07-08 10:00. "
         "Known facts: the customer says the order shipped yesterday afternoon; not yet verified. "
         "Return: status and ship time, each labeled verified / inferred / unknown, and what you did not check.")}}]},
    {"content": "", "tool_calls": [{"name": "track_shipment", "args": {"order_id": "SH-90321"}}]},
    {"content": "Status: in transit with Swiftlink (verified, track_shipment). "
                "Ship time: 2026-07-07T15:00:00, which is 19 hours before the 2026-07-08 10:00 message, "
                "inside the 24-hour window (verified, track_shipment). "
                "Not checked: whether Swiftlink will accept the intercept (unknown)."},
    {"content": "Yes, you are still in time. Order SH-90321 shipped on 2026-07-07 at 15:00, 19 hours before your "
                "message, and within 24 hours after shipment the carrier Swiftlink can intercept and redirect a "
                "parcel. Please contact Swiftlink to have it redirected to 100 Cumberland Ave, Nashville, TN. "
                "I have not changed anything on the order itself."},
]


def hours_since_shipment(tr):
    """The one fact the verdict turns on, computed from the trace alone: task timestamp minus track_shipment's shipped_at."""
    now = datetime.datetime.strptime(tr["prompt"][1:17], "%Y-%m-%d %H:%M")
    sub = next(s for s in tr["steps"] if s["type"] == "subagent")["trace"]
    res = next(s for s in sub["steps"] if s["type"] == "tool_result" and s["name"] == "track_shipment")
    shipped = datetime.datetime.fromisoformat(json.loads(res["content"])["shipped_at"])
    return (now - shipped).total_seconds() / 3600


def main():
    contract = "--with-contract" in sys.argv[1:]
    out = "handoff-demo-contract.jsonl" if contract else "handoff-demo.jsonl"
    tr, _, _ = replay.run("handoff-01", SCRIPT_CONTRACT if contract else SCRIPT,
                          "t-handoff-contract" if contract else "t-handoff-demo", out)
    h = hours_since_shipment(tr)
    assert h < 24, h  # the case promises an open window; if the case file moves, this replay must be rewritten
    assert not contract or f"{h:.0f} hours" in tr["final"], h
    print(f"Next: python labs/ch11/split.py labs/ch11/{out}" + (" --contract" if contract else ""))
    print("Attribution: templates/ch11/multi-agent-attribution-decision-tree.md; "
          "reference answer (after your own): labs/ch11/reference.md")


if __name__ == "__main__":
    main()
