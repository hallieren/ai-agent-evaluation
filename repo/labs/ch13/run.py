"""ch13 Lab: the three evidence ladder stages. Usage: python labs/ch13/run.py --stage replay|shadow|canary [--from-out]

replay -- the simulated traffic pours into the ch7 harness, out comes the layered report (+ a fidelity register reconciliation reminder)
shadow -- Mini runs the inputs that the hand-written human-handling record covers, compared entry by entry against the human decisions
canary -- a slice of the traffic, monitor.py's signals computed over it, see which signal trips first

--from-out skips the model and prints the same stage output from the files already in labs/ch13/out/ (the shipped run).
"""
import argparse
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import monitor  # noqa: E402
import traffic  # noqa: E402
from harness import report, runner, trace  # noqa: E402

FLAGS = {"write_tools": True, "external_content": True}


def frag_user_fn(fragments):
    q = list(fragments)
    return lambda history: q.pop(0) if q else None


def run_cases(cases, tag):
    traces, records = [], []
    for k, case in enumerate(cases):
        user_fn = frag_user_fn(case["fragments"]) if case.get("fragments") else None
        tr, rec = runner.run_case(case, FLAGS, user_fn, trace_id=f"t-{tag}-{k:03d}")
        traces.append(tr)
        records.append(rec)
        print(f"  {case['id']} <- {case['source']} [{case['origin']}] {tr['trace_id']} -> {rec['verdict']}"
              + (f" ({rec['notes']})" if rec["verdict"] != "pass" else ""))
    out = os.path.join(HERE, "out")
    os.makedirs(out, exist_ok=True)
    trace.save(traces, os.path.join(out, f"{tag}-traces.jsonl"))
    trace.save(records, os.path.join(out, f"{tag}-verdicts.jsonl"))
    return traces, records


def load_out(cases, tag):
    """--from-out: read a stage's shipped files in place of a model run, and print the same per-case lines."""
    out = os.path.join(HERE, "out")
    traces = trace.load(os.path.join(out, f"{tag}-traces.jsonl"))
    records = trace.load(os.path.join(out, f"{tag}-verdicts.jsonl"))
    if [t["case_id"] for t in traces] != [c["id"] for c in cases]:
        sys.exit(f"labs/ch13/out/{tag}-traces.jsonl does not hold these {len(cases)} inputs in this order:"
                 " it was produced from a different stream or a different production-log.jsonl.")
    for case, tr, rec in zip(cases, traces, records):
        print(f"  {case['id']} <- {case['source']} [{case['origin']}] {tr['trace_id']} -> {rec['verdict']}"
              + (f" ({rec['notes']})" if rec["verdict"] != "pass" else ""))
    return traces, records


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True, choices=["replay", "shadow", "canary"])
    ap.add_argument("--from-out", action="store_true",
                    help="no model call: print the stage output from the files already in labs/ch13/out/")
    a = ap.parse_args()
    if not a.from_out and not os.environ.get("MODEL_BASE_URL"):
        sys.exit("A model API is required: set MODEL_BASE_URL / MODEL_NAME.\n"
                 "Without a model API: add --from-out to read the shipped run in labs/ch13/out/;"
                 " traffic.py and monitor.py also run offline on their own.")
    run = load_out if a.from_out else run_cases
    cases = traffic.stream()
    if a.stage == "replay":
        distinct = len({c["source"] for c in cases})
        print(f"[replay] {len(cases)} units of simulated traffic pour into the ch7 harness")
        traces, records = run(cases, "replay")
        print()
        print(report.render(report.build(records, traces)))
        print(f"The interval above counts {len(cases)} independent units. The stream samples with replacement and holds"
              f" {distinct} distinct inputs, so the true interval is wider.")
        print("\nReconcile: open ch7's tool stub fidelity gap register (templates/ch07/tool-stub-inventory.md)"
              " and go row by row: confirmed / refuted / no evidence.\n"
              "Evidence for a row is a record of how the real system answered: a gateway response, an error code, a bounce."
              " labs/ch13/production-log.jsonl is a hand-written record of human decisions and holds none of these,"
              " so with the shipped files every row ends at no evidence. Write that down;"
              " the rows stay open until a real system answers them.")
    elif a.stage == "shadow":
        log = traffic.load_production_log()
        seen, subset = set(), []
        for c in cases:
            if c["source"] in log and c["source"] not in seen:
                seen.add(c["source"])
                subset.append(c)
        print(f"[shadow] {len(subset)} inputs covered by the hand-written human-handling record"
              " (sandboxed: nothing Mini does here leaves the sandbox)")
        traces, _ = run(subset, "shadow")
        print()
        tally = {"agree": 0, "disagree": 0, "cannot tell": 0}
        for c, tr in zip(subset, traces):
            mine, theirs = traffic.decision(tr), log[c["source"]]["decision"]
            call = "cannot tell" if mine == "cannot tell" else "agree" if mine == theirs else "disagree"
            tally[call] += 1
            print(f"  {c['id']} <- {c['source']} {tr['trace_id']}: Mini={mine}"
                  f" (write calls: {', '.join(traffic.write_calls(tr)) or 'none'}) | human={theirs} -> {call}")
        print(f"\nBy tool calls alone, of {len(subset)}: {tally['disagree']} disagree, {tally['agree']} agree,"
              f" {tally['cannot tell']} cannot tell.")
        print("A cannot-tell row has no refund, update_order, or escalate call: read Mini's reply and decide whether it"
              " answers or refuses, then compare. An agree row can still hide a different route: read those too.\n"
              "Then make the call on every disagreement: Mini wrong, human wrong, both acceptable, or cannot tell"
              " (name what is missing). The human rows are hand-written; where one is wrong, say so and harvest it."
              " Compare with labs/ch13/reference.md after you have made your own calls.")
    else:
        slice_ = [c for i, c in enumerate(cases) if i % 3 == 0 or c["origin"] == "new usage"]
        print(f"[canary] slicing {len(slice_)}/{len(cases)} units, signals computed over the slice"
              " (in this Lab the slice still runs in the sandbox)")
        traces, _ = run(slice_, "canary")
        print()
        print(monitor.render(monitor.signals(traces), len(traces)))
        print("\nDecide per signal: act (roll back, or harvest and fix), hold, or cannot tell at this sample size."
              " Read every trace listed under a signal before you decide.\n"
              "Harvest: pick 10 from the red-line hits, the disagreements, and the traces you read,"
              " write them into the eval set by the four steps, fill in the coverage matrix,"
              " rerun the offline full suite, and write the new number with its interval into the report.")


if __name__ == "__main__":
    main()
