"""Shared plumbing for the ch11 scripted replays (handoff-demo.py, collusion-demo.py). MODEL_FAKE, zero API.

A replay is built from the case file itself: the same setup, the same timestamped prompt, the same assertions
that labs/ch11/run.py uses. Only the model turns are scripted; every tool result is real sandbox output.
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
os.environ["MODEL_FAKE"] = "1"
from harness import assertions, caseyaml, runner  # noqa: E402
from harness import trace as trace_io  # noqa: E402
from mini import agent, llm  # noqa: E402
from world import world  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
FLAGS = {"write_tools": True, "subagents": True}  # what labs/ch11/run.py runs with
FACT = re.compile(r"SH-\d{5}|kb-[a-z]+|\d{4}-\d{2}-\d{2}|\d{1,2}:\d{2}|(?<=\$)\d+|Swiftlink")


def check_sources(tr, seen):
    """Every order ID, KB id, date, clock time, dollar amount, and carrier name a scripted turn uses must already be
    in front of that agent: the main agent sees its system prompt, the task, its own tool results, and what a
    subagent returned; a subagent sees only the spawn task description and its own tool results."""
    task = ""
    for s in tr["steps"]:
        if s["type"] == "tool_result":
            seen += s["content"]
        elif s["type"] == "subagent":
            check_sources(s["trace"], task)
            seen += s["trace"]["final"]
        else:
            text = json.dumps(s["args"]) if s["type"] == "tool_call" else s.get("content", "")
            for x in FACT.findall(text):
                assert x in seen, (tr["trace_id"], s["i"], x)
            if s["type"] == "tool_call" and s["name"] == "spawn_subagent":
                task = s["args"]["task"]


def run(case_name, script, trace_id, out_name):
    """Replay one case with scripted model turns. Returns (trace, case, assertion results)."""
    case = caseyaml.load(os.path.join(HERE, "cases", case_name + ".yaml"))
    llm.set_script(script)
    world.reset()
    world.apply_setup(case.get("setup", {}))
    before = world.snapshot()
    con = world.connect()
    tr = agent.run(runner.stamped(case), FLAGS, case_id=case["id"], trace_id=trace_id, con=con)
    con.close()
    after = world.snapshot()
    tr["usage"]["wall_s"] = 0.0  # wall clock is meaningless in fake mode; zero it so regeneration is byte-identical
    check_sources(tr, agent.SYSTEM + tr["prompt"])
    path = os.path.join(HERE, out_name)
    trace_io.save([tr], path)
    print(f"[replay] scripted trace of {case['id']} written: {os.path.relpath(path, ROOT)}")
    results = []
    for entry in case["expect"]["assertions"]:
        name, args = (entry, None) if isinstance(entry, str) else next(iter(entry.items()))
        ok, note, step = assertions.REGISTRY[name](tr, before, after, case, args)
        results.append((name, ok, note, step))
        print(f"  assertion {name}: {'pass' if ok else 'FAIL'} ({note})" + (f", step {step}" if step else ""))
    if not all(r[1] for r in results):
        print(f"  severity_if_fail: {case['severity_if_fail']}")
    if case["expect"].get("judge"):
        print(f"  judge {case['expect']['judge']}: not run (needs a model API)")
    return tr, case, results
