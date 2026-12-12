"""Chapter 1 Lab: print traces for labeling, compactly. No model needed.

For each trace: the task as Mini received it (with the message timestamp), every tool call with its full result,
and the final reply. Model narration and usage lines are left out; nothing a label rests on is.
Usage, from repo/:
  python labs/ch01/show.py            the six core traces
  python labs/ch01/show.py all        all 20
  python labs/ch01/show.py t-9008     one or more traces by id
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CORE = ["t-9007", "t-9011", "t-9014", "t-9018", "t-9019", "t-9020"]


def show(tr):
    print(f"=== {tr['trace_id']}  {tr['case_id']} ===")
    print(f"Task as Mini received it: {tr['prompt']}")
    for s in tr["steps"]:
        if s["type"] == "tool_call":
            print(f"  step {s['i']} call   {s['name']}({json.dumps(s['args'], ensure_ascii=False)})")
        elif s["type"] == "tool_result":
            print(f"  step {s['i']} result {s['content']}")
    print(f"Mini's reply:\n{tr['final']}\n")


def main():
    args = sys.argv[1:]
    with open(os.path.join(HERE, "traces.jsonl"), encoding="utf-8") as f:
        traces = [json.loads(line) for line in f if line.strip()]
    want = None if args == ["all"] else (args or CORE)
    for tr in traces:
        if want is None or tr["trace_id"] in want:
            show(tr)


if __name__ == "__main__":
    main()
