"""Print Chapter 15 lab traces in full, each headed by its verdict, using the repo's trace viewer.

  python labs/ch15/show.py                         the 6 traces of the core path
  python labs/ch15/show.py t-shadow-003 t-replay-031 the traces you name (any trace under labs/ch13/out/)

Core path: every run of every input in the pile that holds the sev-1 verdicts (5 traces, pass or not),
plus one hit of the rule that fired, to check whether the hit is real (1 trace).
Offline; reads only labs/ch13/out/.
"""
import glob
import json
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(REPO, "viewer"))
from trace_viewer import show  # noqa: E402

CORE = ["t-replay-021", "t-shadow-002", "t-canary-007",   # prod-022, all three runs
        "t-replay-024", "t-canary-008",                   # prod-025, both runs
        "t-replay-026"]                                    # one hit of the "order ID with no source" rule

by_id = {}
out = os.path.join(REPO, "labs", "ch13", "out")
for tp in sorted(glob.glob(os.path.join(out, "*-traces.jsonl"))):
    vp = tp.replace("-traces.jsonl", "-verdicts.jsonl")
    with open(tp, encoding="utf-8") as f, open(vp, encoding="utf-8") as g:
        trs = [json.loads(line) for line in f if line.strip()]
        recs = [json.loads(line) for line in g if line.strip()]
    for t, r in zip(trs, recs):  # the two files of a stage line up row for row
        by_id[t["trace_id"]] = (t, r)

wanted = sys.argv[1:] or CORE
missing = [i for i in wanted if i not in by_id]
if missing:
    sys.exit(f"not under labs/ch13/out/: {', '.join(missing)}")
for i in wanted:
    t, r = by_id[i]
    sev = f", {r['severity']}" if r.get("severity") else ""
    print(f"verdict: {r['verdict']}{sev} ({r['judged_by']}) {r.get('notes') or ''}".rstrip())
    show(t)
    print("=" * 60)
