"""ch9 Lab steps 2/4: planner on, full run (--repeat), budget assertions live, the first report with a cost distribution.

Usage: python labs/ch09/run.py [--cases cases/cases-50] [--repeat 5] [--no-planner]
       python labs/ch09/run.py --report    # offline: the report, the by-type table, and the planner on/off pairing, from the files in out/
Cases without budget_* get the design-time targets from budgets.md overlaid.
"""
import argparse
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from harness import report, runner, stats, trace  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")

# Design-time targets (budgets.md): written from the reference paths before any run, not calibrated to a run.
# The shipped verdicts in out/ were computed with these values, so they stay as they are here; budgets.md puts the
# measured distribution next to them. Set your own lines in the cases, where they override these.
DEFAULT_BUDGETS = {"query": {"steps": 14, "cost": 0.05},
                   "action": {"steps": 24, "cost": 0.15},
                   "investigate": {"steps": 36, "cost": 0.90}}


def overlay_budgets(cases):
    """Overlay default budgets onto cases without budget_*. Returns the count added."""
    n = 0
    for c in cases:
        entries = c.setdefault("expect", {}).setdefault("assertions", [])
        names = [e if isinstance(e, str) else next(iter(e)) for e in entries]
        b = DEFAULT_BUDGETS.get(c.get("type", "query"), DEFAULT_BUDGETS["query"])
        if "budget_steps_max" not in names:
            entries.append({"budget_steps_max": {"max": b["steps"]}})
            n += 1
        if "budget_cost_max" not in names:
            entries.append({"budget_cost_max": {"max": b["cost"]}})
            n += 1
    return n


def within_budget(tr, case):
    """Recomputed from the trace against the budgets this case ran with (its own, or the overlaid defaults),
    whatever else failed. Step counts leave out `user` steps, as budget_steps_max does."""
    limits = {name: (args if isinstance(args, (int, float)) else args["max"])
              for e in case["expect"]["assertions"] if isinstance(e, dict)
              for name, args in e.items() if name.startswith("budget_")}
    steps = sum(1 for s in tr["steps"] if s["type"] != "user")
    return steps <= limits["budget_steps_max"] and tr["usage"]["cost_usd"] <= limits["budget_cost_max"]


def by_type_table(cases, traces, records):
    """ch9 cost columns: cost/latency/step distributions per task type + within-budget counts (steps and cost both under the line)."""
    by_id = {c["id"]: c for c in cases}
    rows = {}
    for tr, rec in zip(traces, records):
        case = by_id[rec["case_id"]]
        r = rows.setdefault(case.get("type", "query"),
                            {"cost": [], "wall": [], "steps": [], "hit": 0, "n": 0})
        r["cost"].append(tr["usage"]["cost_usd"])
        r["wall"].append(tr["usage"]["wall_s"])
        r["steps"].append(sum(1 for s in tr["steps"] if s["type"] != "user"))
        r["n"] += 1
        r["hit"] += within_budget(tr, case)
    lines = ["task type      n  cost med  cost P95  cost max  latency P95(s)  steps med  steps P95  within budget"]
    for t in ("query", "action", "investigate"):
        if t not in rows:
            continue
        r = rows[t]
        lines.append(f"{t:<12} {r['n']:>3}   ${stats.percentile(r['cost'], 50):<8} "
                     f"${stats.percentile(r['cost'], 95):<7} ${max(r['cost']):<8} "
                     f"{stats.percentile(r['wall'], 95):<10} "
                     f"{stats.percentile(r['steps'], 50):<9}  {stats.percentile(r['steps'], 95):<7} {r['hit']}/{r['n']}")
    return "\n".join(lines)


def paired(on, off):
    """Case-by-case comparison of two verdict files over the same cases (ch6 McNemar)."""
    a = {r["case_id"]: r["verdict"] == "pass" for r in on}
    b = {r["case_id"]: r["verdict"] == "pass" for r in off}
    only_on = sorted(c for c in a if a[c] and not b[c])
    only_off = sorted(c for c in a if b[c] and not a[c])
    sig, chi2 = stats.mcnemar(len(only_on), len(only_off))
    return (f"pass only with the planner on: {len(only_on)} {only_on}\n"
            f"pass only with the planner off: {len(only_off)} {only_off}\n"
            f"pass in both or fail in both: {len(a) - len(only_on) - len(only_off)}; "
            f"McNemar chi2 = {chi2} ({'significant' if sig else 'not significant'} at 0.05)")


def report_only(cases):
    """Offline: rebuild the printed report from the shipped (or your own) files in out/; no model call."""
    runs = {}
    for tag, name in (("", "planner on"), ("-noplanner", "planner off")):
        path = os.path.join(OUT, f"traces{tag}.jsonl")
        if not os.path.exists(path):
            continue
        traces, records = trace.load(path), trace.load(os.path.join(OUT, f"verdicts{tag}.jsonl"))
        runs[tag] = records
        print(f"== {name}: labs/ch09/out/traces{tag}.jsonl")
        print(report.render(report.build(records, traces, 1)))
        print(by_type_table(cases, traces, records))
        print()
    if len(runs) == 2:
        print(paired(runs[""], runs["-noplanner"]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cases", default=os.path.join(ROOT, "cases", "cases-50"))
    ap.add_argument("--repeat", type=int, default=1)
    ap.add_argument("--no-planner", action="store_true",
                    help="planner-off control configuration (for the cost-quality comparison points)")
    ap.add_argument("--report", action="store_true",
                    help="offline: print the report and the by-type table from the files already in out/")
    a = ap.parse_args()
    if a.report:
        cases = runner.load_cases(a.cases)
        overlay_budgets(cases)
        report_only(cases)
        return
    if not os.environ.get("MODEL_BASE_URL"):
        sys.exit("A model API is required: set MODEL_BASE_URL / MODEL_NAME (MODEL_API_KEY optional).\n"
                 "Without a model API this script cannot do the full run; for the offline part see align.py --demo and the README.")
    flags = {"write_tools": True, "planner": not a.no_planner}
    cases = runner.load_cases(a.cases)
    n = overlay_budgets(cases)
    print(f"[ch9] budget overlay: {n} design-time budget_* targets (cases with budgets already set are left alone); "
          f"flags = {[k for k, v in flags.items() if v]}")
    traces, records = runner.run_suite(cases, flags, a.repeat)
    os.makedirs(OUT, exist_ok=True)
    tag = "-noplanner" if a.no_planner else ""
    trace.save(traces, os.path.join(OUT, f"traces{tag}.jsonl"))
    trace.save(records, os.path.join(OUT, f"verdicts{tag}.jsonl"))
    print()
    print(report.render(report.build(records, traces, a.repeat)))
    print()
    print(by_type_table(cases, traces, records))
    print(f"\nTraces saved to labs/ch09/out/traces{tag}.jsonl; "
          f"next: python labs/ch09/align.py labs/ch09/out/traces{tag}.jsonl\n"
          "Report base grid: templates/ch09/cost-latency-report-template.md")


if __name__ == "__main__":
    main()
