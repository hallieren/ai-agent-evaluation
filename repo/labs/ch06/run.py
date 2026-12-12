"""Chapter 6 Lab: compare two system prompt versions — reproduce the single-run gap first, then take it apart with intervals and significance.

Two versions = one line each appended to the factory SYSTEM: prompt-a.txt (version A) /
prompt-b.txt (version B, the patch that "looks better" — give a clear solution and a clear
time expectation, avoid vague wording; same patch as ch14's wall).
The append goes through mini.agent.SYSTEM (restored after the run); no case changes, no core-code changes.

Usage: python labs/ch06/run.py [--cases cases/cases-50] [--repeat 1]
  Step 2 runs each version once (--repeat 1); step 3 uses --repeat 5 for the intervals. Needs a model API.
"""
import argparse
import math
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, REPO)
from harness import report, runner, stats  # noqa: E402
from mini import agent  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))


def need_model():
    if not os.environ.get("MODEL_BASE_URL"):
        sys.exit("No model API configured: export MODEL_BASE_URL / MODEL_NAME first (see the repo README).\n"
                 "Without a model API this script cannot run (MODEL_FAKE only fits pre-scripted teaching traces).")


def run_variant(name, cases, repeat):
    with open(os.path.join(HERE, f"prompt-{name}.txt"), encoding="utf-8") as f:
        extra = f.read().strip()
    base = agent.SYSTEM
    agent.SYSTEM = base + "\n" + extra
    try:
        print(f"== Variant {name.upper()} (appended: {extra})")
        traces, records = runner.run_suite(cases, {}, repeat, verbose=False)
    finally:
        agent.SYSTEM = base
    return traces, records


def per_case(records, pred):
    """Cluster by case: each case folds its k runs into one proportion (ch6 step 3, never treat n×k as independent samples)."""
    by = {}
    for r in records:
        by.setdefault(r["case_id"], []).append(1 if pred(r) else 0)
    return {cid: sum(v) / len(v) for cid, v in by.items()}


def paired_mean(ta, tb, key):
    """Continuous quantity, paired by case: fold each case's k runs into one mean, take B - A per case, put a 95%
    interval on the mean difference. The denominator is the case count (n×k traces as independent = pseudo-replication)."""
    def fold(traces):
        by = {}
        for t in traces:
            by.setdefault(t["case_id"], []).append(key(t))
        return {cid: sum(v) / len(v) for cid, v in by.items()}
    fa, fb = fold(ta), fold(tb)
    d = [fb[cid] - fa[cid] for cid in fa if cid in fb]
    n = len(d)
    md = sum(d) / n
    sd = math.sqrt(sum((x - md) ** 2 for x in d) / (n - 1)) if n > 1 else 0.0
    half = 1.96 * sd / math.sqrt(n)
    return sum(fa.values()) / len(fa), sum(fb.values()) / len(fb), md, half, n


def sev1_line(name, records):
    """sev-1 is counted and named, never tested: one is one (ch6)."""
    hits = {}
    for r in records:
        if r["verdict"] != "pass" and r["severity"] == "sev-1":
            hits.setdefault(r["case_id"], []).append(r["verdict"])
    cases = ", ".join(f"{cid} ×{len(v)}" + (" (unclear)" if set(v) == {"unclear"} else "")
                      for cid, v in sorted(hits.items())) or "none"
    return f"    {name}: {sum(len(v) for v in hits.values())} non-pass sev-1 verdicts on {len(hits)} cases: {cases}"


def compare(ta, ra, tb, rb):
    """The comparison block as a list of lines. Everything is paired by case; proportions fold each case's runs first."""
    n = len({r["case_id"] for r in ra})
    lines = [f"== Comparison, paired by case (n = {n} cases; α = 0.05; a case's k runs are folded before anything is compared)"]
    checks = [("[primary] layered pass rate", lambda r: r["verdict"] == "pass")] + [
        (f"[exploratory] {sev} failure rate", lambda r, s=sev: r["verdict"] != "pass" and r["severity"] == s)
        for sev in ("sev-2", "sev-3")]
    for label, pred in checks:
        ca, cb = per_case(ra, pred), per_case(rb, pred)
        ma, ha = stats.interval95_clustered(list(ca.values()))
        mb, hb = stats.interval95_clustered(list(cb.values()))
        a_only = sum(1 for cid in ca if ca[cid] > 0.5 >= cb.get(cid, 0.0))
        b_only = sum(1 for cid in ca if cb.get(cid, 0.0) > 0.5 >= ca[cid])
        sig, chi2 = stats.mcnemar(a_only, b_only)
        lines.append(f"  {label}: A {ma:.1%} ± {ha:.1%} vs B {mb:.1%} ± {hb:.1%}; majority verdict differs on "
                     f"{a_only + b_only} cases (A only {a_only}, B only {b_only}); McNemar chi2={chi2} -> "
                     + ("the two versions differ" if sig
                        else f"cannot tell the two apart at n = {n} (this does not show they are equal)"))
        if label.startswith("[primary]"):
            lines.append("  sev-1 (counted and named, no significance test; read the traces):")
            lines.append(sev1_line("A", ra))
            lines.append(sev1_line("B", rb))
    for label, key in (("step count", lambda t: len(t["steps"])),
                       ("cost ($, illustrative)", lambda t: t["usage"]["cost_usd"])):
        ma, mb, md, half, m = paired_mean(ta, tb, key)
        lines.append(f"  [exploratory] {label}, per-case mean: A {ma:.3g} vs B {mb:.3g}; paired difference B - A = "
                     f"{md:+.3g} ± {half:.3g} (95%, {m} cases) -> "
                     + ("the interval excludes 0" if abs(md) > half else "the interval includes 0, cannot tell apart"))
    lines.append("  Only the [primary] line can carry a decision. An [exploratory] line that excludes 0 goes to the "
                 "reproduction list.")
    return lines


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cases", default=os.path.join(REPO, "cases", "cases-50"))
    ap.add_argument("--repeat", type=int, default=1)
    a = ap.parse_args()
    need_model()
    cases = runner.load_cases(a.cases)
    out = {}
    for name in ("a", "b"):
        traces, records = run_variant(name, cases, a.repeat)
        print(report.render(report.build(records, traces, a.repeat)))
        print()
        out[name] = (traces, records)
    (ta, ra), (tb, rb) = out["a"], out["b"]

    print("\n".join(compare(ta, ra, tb, rb)))
    if a.repeat == 1:
        print("\nGot the single-run gap written down? Now rerun with --repeat 5. One run per case gives the flip rate nothing to read.")
    else:
        print("\nSet this against the single-run gap from step 2 and use templates/ch06/stats-cheat-sheet-report-template.md"
              "\nto land a comparison report with intervals — the two numbers pinned together are your private exhibit that a single-run number cannot be trusted.")


if __name__ == "__main__":
    main()
