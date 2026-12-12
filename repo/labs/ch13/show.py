"""Print Chapter 13 lab traces in full, from the shipped run in labs/ch13/out/. No model call.

  python labs/ch13/show.py replay           the two replay traces on the core path
  python labs/ch13/show.py shadow           the one shadow disagreement, with the human row beside it
  python labs/ch13/show.py canary           the trace behind the canary's red-line hit
  python labs/ch13/show.py t-shadow-003 ... any traces you name, from any stage

A shadow trace is followed by the hand-written human row for the same input. It never opens reference.md.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "viewer"))
from trace_viewer import show  # noqa: E402

CORE = {"replay": ["t-replay-021", "t-replay-026"],
        "shadow": ["t-shadow-000"],
        "canary": ["t-canary-007"]}


def load(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


traces = {}
for stage in CORE:
    for t in load(os.path.join(HERE, "out", f"{stage}-traces.jsonl")):
        traces[t["trace_id"]] = t
human = {r["source"]: r for r in load(os.path.join(HERE, "production-log.jsonl"))}

args = sys.argv[1:]
if not args:
    sys.exit(__doc__)
wanted = CORE.get(args[0], args) if len(args) == 1 else args
missing = [i for i in wanted if i not in traces]
if missing:
    sys.exit(f"not in labs/ch13/out/: {', '.join(missing)}")
sys.path.insert(0, HERE)
import traffic  # noqa: E402
source = {c["id"]: c["source"] for c in traffic.stream()}
for i in wanted:
    tr = traces[i]
    print(f"input: {source[tr['case_id']]}")
    show(tr)
    row = human.get(source[tr["case_id"]])
    if i.startswith("t-shadow") and row:
        print(f"human row (hand-written, not a real log): decision = {row['decision']}")
        print(f"  {row['summary']}")
    print("=" * 60)
