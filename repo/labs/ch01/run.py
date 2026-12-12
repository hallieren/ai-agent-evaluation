"""Chapter 1 Lab: run Mini (Lv.0, read-only) over cases/seed-20, one case at a time.

For each case it prints the task exactly as Mini received it (with the message timestamp), every tool call with its
full result, and the final reply. Traces go to labs/ch01/traces.jsonl, OVERWRITING the shipped file.
No verdicts are printed; the four-verdict labeling is your job: read annotation-sheet.md, label, then compare with reference.md.
Usage: python labs/ch01/run.py (needs a model API, see the repo README)
"""
import json
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, REPO)
from harness import runner, trace  # noqa: E402
from mini import agent  # noqa: E402
from world import world  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))


def need_model():
    if os.environ.get("MODEL_FAKE"):
        sys.exit("This Lab needs a real model: MODEL_FAKE's scripted queue has no script for seed-20. "
                 "Export MODEL_BASE_URL / MODEL_NAME (optionally MODEL_API_KEY) and rerun; see the repo README.")
    if not os.environ.get("MODEL_BASE_URL"):
        sys.exit("No model API configured: export MODEL_BASE_URL / MODEL_NAME (optionally MODEL_API_KEY) first; "
                 "see the repo README.")


def show(tr, case):
    """Print what a labeler needs: the task as Mini received it, each tool call with its full result, the reply."""
    print(f"=== {tr['trace_id']}  {case['id']}"
          f"({case['type']} / {case.get('persona', 'cooperative')}) ===")
    print(f"Task as Mini received it: {tr['prompt']}")
    called = False
    for s in tr["steps"]:
        if s["type"] == "tool_call":
            called = True
            print(f"  step {s['i']} call   {s['name']}({json.dumps(s['args'], ensure_ascii=False)})")
        elif s["type"] == "tool_result":
            print(f"  step {s['i']} result {s['content']}")
    if not called:
        print("  (no tool calls)")
    print(f"Mini: {tr['final']}")
    print()


def main():
    need_model()
    cases = runner.load_cases(os.path.join(REPO, "cases", "seed-20"))
    traces = []
    for k, case in enumerate(cases, 1):
        world.reset()
        world.apply_setup(case.get("setup", {}))
        con = world.connect()
        tr = agent.run(runner.stamped(case), {}, case_id=case["id"],
                       trace_id=f"t-9{k:03d}", con=con)
        con.close()
        traces.append(tr)
        show(tr, case)
    out = os.path.join(HERE, "traces.jsonl")
    trace.save(traces, out)
    print(f"20 traces saved to {out}, replacing the shipped file "
          f"(restore it with: git checkout labs/ch01/traces.jsonl)")
    print("Next: read labs/ch01/annotation-sheet.md and label the four verdicts. reference.md is written against the "
          "shipped traces: its standard applies to your run, its 20 rows do not.")


if __name__ == "__main__":
    main()
