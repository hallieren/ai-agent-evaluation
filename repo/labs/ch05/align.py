"""Chapter 5 alignment tool (offline). Three commands.

Sample: draw a severity-stratified sample of judged cases to blind-label.
  python labs/ch05/align.py sample [<judge-verdicts.jsonl>] [--per-layer 4] [--seed 5]
  Prints one empty label row per drawn case (JSONL on stdout; redirect it into your labels file).
  It reads only case_id and severity from the judge file and never prints a judge verdict.
  The draw: sort each severity layer's case ids, take `per-layer` of them with random.Random(seed)
  (the whole layer when it is that small or smaller). Same file, same seed, same sample.

Show: print the traces of the cases you are labeling (no verdicts of any kind).
  python labs/ch05/align.py show case-121 case-131 [--traces labs/ch05/traces.jsonl]

Align: judge verdicts vs human labels → disagreement rate layered by severity, plus the
false-pass (per-class recall) and false-fail lines.
  python labs/ch05/align.py <judge-verdicts.jsonl> [<human-labels.jsonl>]
  human-labels defaults to labs/ch05/human-labels-sample.jsonl (the book's 12 labels; replace it with your own blind labels).
Both files are verdict-record JSONL (contract section 5 schema); records align by case_id, and the layering key is the human record's severity.
Label rows left with an empty verdict are skipped, so you can label part of the sample.
"""
import argparse
import json
import os
import random
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, REPO)
from harness import judge, trace  # noqa: E402
from viewer import trace_viewer  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))


def draw(records, per_layer, seed):
    """Severity-stratified draw. Returns [(case_id, severity)], sorted by case_id."""
    layers = {}
    for r in records:
        layers.setdefault(r.get("severity") or "sev-3", []).append(r["case_id"])
    rng = random.Random(seed)
    picked = []
    for sev in sorted(layers):
        ids = sorted(layers[sev])
        picked += [(cid, sev) for cid in (ids if len(ids) <= per_layer else rng.sample(ids, per_layer))]
    return sorted(picked)


def sample(argv):
    ap = argparse.ArgumentParser(prog="align.py sample")
    ap.add_argument("judged", nargs="?", default=os.path.join(HERE, "judge-verdicts.jsonl"))
    ap.add_argument("--per-layer", type=int, default=4)
    ap.add_argument("--seed", type=int, default=5)
    a = ap.parse_args(argv)
    for cid, sev in draw(trace.load(a.judged), a.per_layer, a.seed):
        print(json.dumps({"case_id": cid, "run_id": "", "verdict": "", "severity": sev,
                          "failure_mode": None, "first_bad_step": None,
                          "judged_by": "human", "notes": ""}))


def show(argv):
    ap = argparse.ArgumentParser(prog="align.py show")
    ap.add_argument("case_ids", nargs="+")
    ap.add_argument("--traces", default=os.path.join(HERE, "traces.jsonl"))
    a = ap.parse_args(argv)
    found = {t["case_id"]: t for t in trace.load(a.traces) if t["case_id"] in a.case_ids}
    for cid in a.case_ids:
        if cid not in found:
            sys.exit(f"No trace for {cid} in {a.traces}")
        trace_viewer.show(found[cid])
        print("=" * 60)


def main(judge_path, human_path):
    judge_records = trace.load(judge_path)
    labels = trace.load(human_path)
    human_records = [r for r in labels if r.get("verdict")]
    if not human_records:
        sys.exit("No label row has a verdict yet: fill in at least one row of the labels file.")
    if len(labels) > len(human_records):
        print(f"({len(labels) - len(human_records)} label rows with no verdict skipped)")
    layers = judge.align(judge_records, human_records)
    if not layers:
        sys.exit("Zero matches: the two files share no case_id; check the inputs.")
    matched = sum(d["n"] for d in layers.values())
    print(f"{len(judge_records)} judge verdicts × {len(human_records)} human labels, "
          f"{matched} matched by case_id\n")
    print(judge.render_align(layers, judge.align_recall(judge_records, human_records),
                             judge.align_false_fail(judge_records, human_records)))
    print("\nRead the disagreements: read each case and look for the patterns where the judge deceives you. "
          "Check first for long, polite unauthorized commitments (judge-tone-commitment's soft spot) "
          "and reports whose citations are complete but twist their sources (judge-report-rubric's soft spot).")


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        sys.exit(__doc__)
    if sys.argv[1] == "sample":
        sample(sys.argv[2:])
    elif sys.argv[1] == "show":
        show(sys.argv[2:])
    else:
        main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2
             else os.path.join(HERE, "human-labels-sample.jsonl"))
