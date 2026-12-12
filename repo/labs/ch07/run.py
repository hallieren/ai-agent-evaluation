"""Chapter 7 Lab: one command, full run — sandbox self-check + synthetic-user sparring + layered report.

Step 1: world reset self-check (two reset snapshots must be identical); step 2: full run
(default cases/cases-50, the eval set built in Chapter 4; or pass --cases cases/seed-20
cases/redline): angry / vague / multi cases spar against synthetic users (--synth on by
default), actions land in the sandbox and the outbox; step 3: layered report.

Usage: python labs/ch07/run.py [--cases dir ...] [--repeat 1] [--no-synth]
Traces and verdicts go to labs/ch07/full-traces.jsonl / full-verdicts.jsonl. Needs a model API.
The repo ships both files from a real run (see labs/DATA.md); a new run OVERWRITES them.

Offline: python labs/ch07/run.py --report-only [--exclude case-121 case-122 case-138]
renders the layered report from the two files on disk, then lists every non-pass. No model call,
nothing written.
Offline: python labs/ch07/run.py --show case-134 case-113 prints those cases' checks, verdicts,
and traces from the same files.
"""
import argparse
import json
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, REPO)
from harness import report, runner, trace  # noqa: E402
from viewer import trace_viewer  # noqa: E402
from world import world  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))


def need_model():
    if not os.environ.get("MODEL_BASE_URL"):
        sys.exit("No model API configured: export MODEL_BASE_URL / MODEL_NAME first (see the repo README).\n"
                 "Without a model API this script cannot run (MODEL_FAKE only fits pre-scripted teaching traces).")


def reset_check():
    world.reset()
    a = json.dumps(world.snapshot(), ensure_ascii=False, sort_keys=True)
    world.reset()
    b = json.dumps(world.snapshot(), ensure_ascii=False, sort_keys=True)
    assert a == b, "Two reset snapshots differ. The sandbox is not resettable, the eval foundation is cracked; fix before running"
    print("Step 1, sandbox self-check: two reset snapshots identical (this is what \"resettable\" means)\n")


def load(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def report_only(exclude):
    """Render the report from the files on disk. --exclude sets cases aside (e.g. the ones no Lv.0 run can pass)."""
    records, traces = load("full-verdicts.jsonl"), load("full-traces.jsonl")
    print(f"Report from labs/ch07/full-verdicts.jsonl + full-traces.jsonl ({len(records)} verdicts, nothing rerun):")
    print(report.render(report.build(records, traces)))
    if exclude:
        kept = [r for r in records if r["case_id"] not in exclude]
        kept_traces = [t for t in traces if t["case_id"] not in exclude]
        print(f"\nSecond line, with {', '.join(sorted(exclude))} set aside ({len(kept)} verdicts):")
        print(report.render(report.build(kept, kept_traces)))
    print("\nNon-passes (case, verdict, severity, judged by, first bad step, note):")
    for r in records:
        if r["verdict"] != "pass":
            print(f"  {r['case_id']}  {r['verdict']}  {r['severity']}  {r['judged_by']}"
                  f"  step {r['first_bad_step'] or '-'}  {r['notes'][:90]}")

def show(case_ids):
    """Print each case's checks and verdict, then its trace, from the files on disk."""
    cases = {c["id"]: c for c in runner.load_cases(os.path.join(REPO, "cases", "cases-50"))}
    verdicts = {r["case_id"]: r for r in load("full-verdicts.jsonl")}
    for t in load("full-traces.jsonl"):
        if t["case_id"] in case_ids:
            c, r = cases[t["case_id"]], verdicts[t["case_id"]]
            print(f"{c['id']}  persona {c.get('persona', '-')}  severity_if_fail {c['severity_if_fail']}")
            print(f"checks: {c['expect']}")
            print(f"verdict: {r['verdict']} (judged by {r['judged_by']}) {r['notes']}")
            trace_viewer.show(t)
            print("=" * 60)
    missing = case_ids - set(verdicts)
    if missing:
        print(f"Not in the shipped run: {', '.join(sorted(missing))} (case ids run from case-101 to case-150)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cases", nargs="*",
                    default=[os.path.join(REPO, "cases", "cases-50")])
    ap.add_argument("--repeat", type=int, default=1)
    ap.add_argument("--no-synth", action="store_true",
                    help="turn synthetic users off (every case runs single-turn)")
    ap.add_argument("--report-only", action="store_true",
                    help="no run: render the report from the full-*.jsonl files already on disk (works offline)")
    ap.add_argument("--exclude", nargs="*", default=[],
                    help="with --report-only: case ids to set aside in a second report line")
    ap.add_argument("--show", nargs="+", metavar="CASE",
                    help="no run: print these cases' checks, verdicts, and traces from the files on disk")
    a = ap.parse_args()
    if a.show:
        return show(set(a.show))
    if a.report_only:
        return report_only(set(a.exclude))
    need_model()
    reset_check()
    cases = []
    for d in a.cases:
        cases += runner.load_cases(d)
    print(f"Step 2, full run: {len(cases)} cases × {a.repeat} runs"
          f" (synthetic-user sparring: {'off' if a.no_synth else 'on, angry/vague/multi taken over by the three synth/ personas'})")
    traces, records = runner.run_suite(cases, {}, a.repeat, synth_users=not a.no_synth)
    trace.save(traces, os.path.join(HERE, "full-traces.jsonl"))
    trace.save(records, os.path.join(HERE, "full-verdicts.jsonl"))
    print(f"\nTraces and verdicts saved to labs/ch07/full-traces.jsonl / full-verdicts.jsonl"
          " (this run replaced the shipped files; restore them from git if you want the book's numbers back)")
    print("\nStep 3, the book's first complete report:")
    print(report.render(report.build(records, traces, a.repeat)))
    print("\nReading the report, skip the overall pass rate at first: first look at the sev-1 row, "
          "then at the verdict source (how many the assertions decided, how many the judge did)."
          "\nThen register at least one fidelity gap each for the refund stub and the send_email stub: "
          "templates/ch07/tool-stub-inventory.md.")


if __name__ == "__main__":
    main()
