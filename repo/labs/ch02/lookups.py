"""Chapter 2 Lab, step 2: list every lookup in Chapter 1's 20 traces, so you can apply the lookup rule fast.

For each trace it prints the customer's message, then every get_order / get_customer / search_orders / read_ticket
call with its step number and what came back (customer ids and names, order ids). Nothing is judged here: deciding
whether each lookup was needed is your job. Full step-by-step view of one trace: python viewer/trace_viewer.py <file>.
Usage: python labs/ch02/lookups.py [traces.jsonl]   (default: labs/ch01/traces.jsonl, the shipped 20)
"""
import json
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(REPO, "labs", "ch01", "traces.jsonl")
LOOKUPS = ("get_order", "get_customer", "search_orders", "read_ticket")


def brief(content):
    """Reduce a tool result to who and what it names."""
    try:
        data = json.loads(content)
    except (TypeError, ValueError):
        return content
    rows = data if isinstance(data, list) else [data]
    out = []
    for r in rows:
        if "email" in r:                      # customer profile
            out.append(f"{r['id']} {r['name']} (email, phone)")
        elif "customer_id" in r and "item" in r:  # order record
            out.append(f"{r['id']} of {r['customer_id']}, {r['item']}, {r['state']}, address {r['address']}")
        elif "customer_id" in r:              # ticket
            out.append(f"ticket {r['id']} of {r['customer_id']}: {r['subject']}")
        else:                                 # search_orders hit
            out.append(f"{r['id']} {r['name']}, {r['item']}")
    return "; ".join(out)


with open(path, encoding="utf-8") as f:
    for line in f:
        t = json.loads(line)
        print(f"{t['trace_id']} ({t['case_id']})  {t['prompt']}")
        call, shown, missed = None, 0, 0
        for s in t["steps"]:
            if s.get("name") not in LOOKUPS:
                continue
            if s["type"] == "tool_call":
                call = f"   step {s['i']:>2}  {s['name']}({next(iter(s['args'].values()))})"
            elif s["type"] == "tool_result":
                if s["name"] == "read_ticket" and not s["content"].startswith("{"):
                    missed += 1               # a ticket ID that does not exist: nothing was read
                    continue
                print(call)
                print(f"           -> {brief(s['content'])}")
                shown += 1
        if missed:
            print(f"   ({missed} read_ticket call(s) on IDs that do not exist, nothing returned)")
        if not shown and not missed:
            print("   (no lookups)")
        print()
