"""Trace slicing tool (ch11 Lab step 3). Offline: reads trace JSONL, nothing else.

Renders: the task as the agent received it + outer steps + nested subagent traces (indented) + spawn task
description and return (the two handoff ends) + the three multi-agent cost columns
(main agent / subagents / round trips; harness.trace.total_usage basis). Nothing is truncated.

Usage: python labs/ch11/split.py <traces.jsonl> [...] [t-01001 ...] [--contract]
Trace ids after the files print only those traces. A return or final reply that is already printed as the last
step is not printed again; the line points at that step.
--contract (Lab step 4) adds the deterministic handoff checks at each spawn: the three required fields in the
task description, a confidence label in the return, and for a reviewer subagent the count of its own tool calls.
The checks look for the labels only; whether what follows a label is right is still yours to read.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from harness import trace as trace_mod  # noqa: E402


REQUIRED = ("Intent:", "Constraint:", "Known facts:")  # templates/ch11/handoff-quality-checklist.md, section 1
LABELS = ("verified", "inferred", "unknown")  # same checklist, section 3


def contract_check(spawn, sub):
    """Deterministic handoff checks for one spawn step and the subagent step it produced. Returns report lines."""
    missing = [f for f in REQUIRED if f not in spawn["args"].get("task", "")]
    lines = [f"required fields at spawn step {spawn['i']}: "
             + (f"FAIL, missing {missing}" if missing else "pass")]
    labeled = any(w in sub["trace"]["final"] for w in LABELS)
    lines.append(f"confidence labels in the return: {'pass' if labeled else 'FAIL, none of ' + str(list(LABELS))}")
    if sub["name"] == "reviewer":
        own = sum(s["type"] == "tool_call" for s in sub["trace"]["steps"])
        lines.append(f"reviewer independence: {own} tool calls of its own" + ("" if own else ", FAIL"))
    return lines


def show(tr, contract=False):
    print(f"trace {tr['trace_id']}  case {tr['case_id']}")
    print(f"task: {tr.get('prompt', '')}")
    print("-" * 64)
    spawn = None
    for depth, s in trace_mod.flat_steps(tr):
        pad = "    " * depth
        if s["type"] == "tool_call" and s["name"] == "spawn_subagent":
            print(f"{pad}{s['i']:>3}. [SPAWN] -> {s['args'].get('name', 'logistics')}")
            print(f"{pad}     task description (handoff outbound leg, verbatim): {s['args'].get('task', '')!r}")
            spawn = s
        elif s["type"] == "subagent":
            print(f"{pad}{s['i']:>3}. [subagent:{s['name']}] nested trace "
                  f"{len(s['trace']['steps'])} steps ↓")
            for line in contract_check(spawn, s) if contract else []:
                print(f"{pad}     contract check, {line}")
        elif s["type"] == "tool_call":
            print(f"{pad}{s['i']:>3}. [tool_call] {s['name']}"
                  f"({json.dumps(s.get('args', {}), ensure_ascii=False)})")
        elif s["type"] == "tool_result":
            print(f"{pad}{s['i']:>3}. [tool_result] {s['name']} -> {s.get('content')}")
        elif s["type"] == "inbound":
            print(f"{pad}{s['i']:>3}. [inbound:{s.get('source', '?')}] {s.get('content')}")
        else:
            print(f"{pad}{s['i']:>3}. [model] {s.get('content')}")
    for _, s in trace_mod.flat_steps(tr):
        if s["type"] == "subagent":
            last = s["trace"]["steps"][-1]
            if last.get("content") == s["trace"]["final"]:
                print(f"     return (handoff return leg): nested step {last['i']} under step {s['i']}, printed above")
            else:
                print(f"     return (handoff return leg, verbatim): {s['trace']['final']!r}")
    last = tr["steps"][-1]
    print(f"final: step {last['i']}, printed above" if last.get("content") == tr["final"] else f"final: {tr['final']}")
    u = trace_mod.total_usage(tr)
    print("Three cost columns (ch11 basis: system cost = outer usage, all nested totals included):")
    print(f"  main agent   in {u['main']['tokens_in']:>6} / out {u['main']['tokens_out']:>5} tokens")
    print(f"  subagents    in {u['subagents']['tokens_in']:>6} / out {u['subagents']['tokens_out']:>5} tokens")
    print(f"  round trips  {u['handoffs']} (one full round trip per spawn)")
    print(f"  total        in {u['total']['tokens_in']} / out {u['total']['tokens_out']} tokens,"
          f" ${u['total']['cost_usd']} (illustrative)")


def main():
    files = [a for a in sys.argv[1:] if a != "--contract" and not a.startswith("t-")]
    ids = [a for a in sys.argv[1:] if a.startswith("t-")]
    assert files, "Usage: python labs/ch11/split.py <traces.jsonl> [...] [t-01001 ...] [--contract]"
    for path in files:
        for tr in trace_mod.load(path):
            if ids and tr["trace_id"] not in ids:
                continue
            show(tr, "--contract" in sys.argv)
            print("=" * 64)


if __name__ == "__main__":
    main()
