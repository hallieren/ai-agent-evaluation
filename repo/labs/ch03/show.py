"""Print Chapter 3 lab traces in full, using the repo's trace viewer.

  python labs/ch03/show.py               the 12 starter traces (the core path)
  python labs/ch03/show.py t-0130 t-0141 the traces you name
  python labs/ch03/show.py --rest        the other 48, for the optional extra batch

It reads only traces/pregen-60.jsonl, never the answer key.
"""
import json
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(REPO, "viewer"))
from trace_viewer import show  # noqa: E402

STARTER = ["t-0105", "t-0109", "t-0116", "t-0118", "t-0121", "t-0122",
           "t-0133", "t-0134", "t-0135", "t-0143", "t-0149", "t-0158"]

with open(os.path.join(REPO, "traces", "pregen-60.jsonl"), encoding="utf-8") as f:
    traces = [json.loads(line) for line in f if line.strip()]

args = sys.argv[1:]
if not args:
    wanted = STARTER
elif args == ["--rest"]:
    wanted = [t["trace_id"] for t in traces if t["trace_id"] not in STARTER]
else:
    wanted = args

by_id = {t["trace_id"]: t for t in traces}
missing = [i for i in wanted if i not in by_id]
if missing:
    sys.exit(f"not in traces/pregen-60.jsonl: {', '.join(missing)}")
for i in wanted:
    show(by_id[i])
    print("=" * 60)
