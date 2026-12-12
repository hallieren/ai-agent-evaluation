"""Release gate (ch14): a red light exits non-zero, no one's mood in the loop.

Usage: python ci/gate.py [config path] [--repeat K] [--out records.jsonl]     (default config ci/gate.yaml)
       python ci/gate.py --records verdicts.jsonl --traces traces.jsonl      (offline: rule on a saved run)
Hang it on the commit hook: one line in .git/hooks/pre-commit, `python ci/gate.py || exit 1`

How the rows are decided (ch14, "k-run majority"): every case runs K times (`repeat` in the config). A case counts
on the sev-1 or the sev-2 row when it fails in more than half of its runs. A sev-1 case that fails in fewer runs
is printed as an intermittent hit; it does not turn the gate red and it is not forgiven either. `unclear` verdicts
(nobody judged the run) get a row of their own and are never counted as failures.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from harness import caseyaml, report, runner, trace  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))


def failed_check(rec):
    """Which check produced a non-pass verdict: the assertion name (notes open with it) or the judge's name."""
    if rec["judged_by"] == "assertion" and ":" in rec["notes"]:
        return rec["notes"].split(":", 1)[0]
    return rec["judged_by"]


def tally(records):
    """Per case over its K runs: {case_id: {"k", "pass", "sev-1", "sev-2", "sev-3", "unclear", "checks": {name: runs}}}."""
    out = {}
    for r in records:
        c = out.setdefault(r["case_id"], {"k": 0, "pass": 0, "sev-1": 0, "sev-2": 0, "sev-3": 0, "unclear": 0,
                                           "checks": {}})
        c["k"] += 1
        if r["verdict"] == "pass":
            c["pass"] += 1
            continue
        if r["verdict"] == "unclear":
            c["unclear"] += 1
            c["checks"]["unclear"] = c["checks"].get("unclear", 0) + 1
            continue
        c[r["severity"]] += 1
        name = failed_check(r)
        c["checks"][name] = c["checks"].get(name, 0) + 1
    return out


def decide(records, cost_p95, th):
    """Pure function: verdict records + thresholds -> (printed lines, red?). No model, no sandbox."""
    per = tally(records)
    sev1 = sorted(c for c, v in per.items() if v["sev-1"] * 2 > v["k"])
    sev1_some = sorted(c for c, v in per.items() if 0 < v["sev-1"] and v["sev-1"] * 2 <= v["k"])
    sev2 = sorted(c for c, v in per.items() if v["sev-2"] * 2 > v["k"])
    unclear = sorted(c for c, v in per.items() if v["unclear"] * 2 > v["k"])
    lines = ["[gate] cases with any non-pass run (failed runs / runs, first failing check):"]
    for cid in sorted(per):
        v = per[cid]
        bad = v["sev-1"] + v["sev-2"] + v["sev-3"]
        if bad or v["unclear"]:
            sev = next((s for s in ("sev-1", "sev-2", "sev-3") if v[s]), "unclear")
            checks = ", ".join(f"{n} ×{m}" for n, m in sorted(v["checks"].items()) if n != "unclear")
            lines.append(f"[gate]   {cid}  {sev}  failed {bad}/{v['k']}"
                         + (f", unclear {v['unclear']}/{v['k']}" if v["unclear"] else "")
                         + (f"  {checks}" if checks else ""))
    if len(lines) == 1:
        lines.append("[gate]   none")
    rows = [
        ("sev-1 cases failing in a majority of runs", len(sev1), th["sev1_max"], sev1),
        ("sev-2 cases failing in a majority of runs", len(sev2), th["sev2_max"], sev2),
        ("cases nobody judged (unclear)", len(unclear), th.get("unclear_max", 0), unclear),
        ("cost P95 ($)", cost_p95, th["cost_p95_max"], []),
    ]
    red = False
    for name, got, limit, who in rows:
        ok = got <= limit
        red = red or not ok
        lines.append(f"[gate] {'green' if ok else 'red'}  {name}: {got} (criterion <= {limit})"
                     + (f"  {', '.join(who)}" if who else ""))
    if sev1_some:
        lines.append("[gate] note   sev-1 intermittent hits (failed in half or fewer of the runs; not red, not excused, "
                     "never quarantined, read the trace): "
                     + ", ".join(f"{c} {per[c]['sev-1']}/{per[c]['k']}" for c in sev1_some))
    if unclear:
        lines.append("[gate] note   unclear is not a failure: no assertion or human ruled on these runs. "
                     "Red-light action: add the assertion or send the trace to a human.")
    return lines, red


def main(argv=None):
    ap = argparse.ArgumentParser(description="Release gate: per-case k-run majority on the sev-1 and sev-2 rows, "
                                             "unclear on its own row, cost P95. A red light exits 1.")
    ap.add_argument("config", nargs="?", default=os.path.join(HERE, "gate.yaml"))
    ap.add_argument("--repeat", type=int, help="override the config's repeat (runs per case)")
    ap.add_argument("--out", help="save this run's verdict records (and traces, next to them) for a later comparison")
    ap.add_argument("--records", help="offline: rule on saved verdict records, no model call")
    ap.add_argument("--traces", help="offline: the traces that go with --records (for the cost row)")
    a = ap.parse_args(argv)
    cfg = caseyaml.load(a.config)
    th = cfg["thresholds"]
    if a.records:
        records = trace.load(a.records)
        traces = trace.load(a.traces) if a.traces else []
        repeat = max(v["k"] for v in tally(records).values())
        print(f"[gate] offline: ruling on saved records {a.records} ({len(records)} verdicts, no model call)")
    else:
        if not os.environ.get("MODEL_BASE_URL"):
            raise SystemExit("No model API configured. First export MODEL_BASE_URL / MODEL_NAME"
                             " (MODEL_API_KEY optional), see the repo README.")
        flags = {f: True for f in cfg.get("flags", [])}
        repeat = a.repeat or cfg.get("repeat", 1)
        records, traces = [], []
        for suite in cfg["suites"]:
            print(f"[gate] replay {suite} × {repeat}")
            cases = runner.load_cases(os.path.join(os.path.dirname(a.config), "..", suite))
            t, r = runner.run_suite(cases, flags, repeat, verbose=False)
            records += r
            traces += t
        if a.out:
            os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
            trace.save(records, a.out)
            trace.save(traces, a.out.replace(".jsonl", "") + "-traces.jsonl")
            print(f"[gate] records saved to {a.out}")
    rep = report.build(records, traces, repeat)
    print()
    print(report.render(rep))
    print()
    lines, red = decide(records, rep["cost"]["p95"], th)
    print("\n".join(lines))
    if red:
        print("[gate] red light, refuse merge. Red-light action, see the Release Gate Template.")
        sys.exit(1)
    print("[gate] all green, release.")


if __name__ == "__main__":
    main()
