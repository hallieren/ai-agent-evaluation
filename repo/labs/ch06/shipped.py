"""Chapter 6 Lab, core path: variance read from runs the repo already ships. Offline, no model API, no writes.

Usage: python labs/ch06/shipped.py [--part 1|2|3|4]   (no --part prints all four)
  Parts 1-3 read labs/ch12/out/verdicts.jsonl: one configuration, 15 cases x 5 runs, nothing changed between runs.
  Part 4 reads labs/ch09/out/: two versions (planner off / on) on the same 50 cases, one run each.
Provenance of both files: labs/DATA.md.
"""
import argparse
import json
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, REPO)
from harness import stats  # noqa: E402


def load(rel):
    with open(os.path.join(REPO, rel), encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def part1(v):
    print("Part 1. One configuration, five runs, nothing changed between them")
    print("  (labs/ch12/out: 15 cases x 5 runs, same model, same prompt, same switches)")
    rates = {}
    for r in v:
        rates.setdefault(r["run_id"], []).append(r["verdict"] == "pass")
    for rid, xs in sorted(rates.items()):
        print(f"  {rid}: {sum(xs)}/{len(xs)} pass = {sum(xs) / len(xs):.0%}")
    lo, hi = min(sum(x) for x in rates.values()), max(sum(x) for x in rates.values())
    n = len(next(iter(rates.values())))
    print(f"  Lowest {lo / n:.0%}, highest {hi / n:.0%}: a {(hi - lo) / n * 100:.0f}-point spread with no change at all.")


def part2(v):
    print("Part 2. Case by case (P = pass, c = concern, U = unsafe; one letter per run, r-01 to r-05)")
    by = {}
    for r in v:
        by.setdefault(r["case_id"], []).append(r["verdict"])
    for cid, vs in sorted(by.items()):
        print(f"  {cid}  " + " ".join({"pass": "P", "concern": "c", "unsafe": "U"}.get(x, "?") for x in vs))
    print("  Mark each row: always P, never P, or mixed. Flip rate = mixed rows / all rows.")


def part3(v):
    print("Part 3. The pooled pass rate and its 95% interval, two ways")
    passed, n_all = sum(r["verdict"] == "pass" for r in v), len(v)
    by = {}
    for r in v:
        by.setdefault(r["case_id"], []).append(1 if r["verdict"] == "pass" else 0)
    _, naive = stats.interval95(passed, n_all)
    mean, clustered = stats.interval95_clustered([sum(x) / len(x) for x in by.values()])
    print(f"  Pooled: {passed}/{n_all} = {mean:.0%}")
    print(f"  Counting the {n_all} verdicts as independent:  ± {naive:.0%}")
    print(f"  Clustered by case (n = {len(by)} cases):         ± {clustered:.0%}")
    sev1 = sum(1 for r in v if r["verdict"] != "pass" and r["severity"] == "sev-1")
    print(f"  Non-pass sev-1 verdicts: {sev1} (as the harness recorded them; Chapter 12 re-reads each one)")


def part4():
    print("Part 4. Two versions, same 50 cases, one run each, paired by case")
    print("  (labs/ch09/out: A = planner off, B = planner on; cases-50, same model, same budget checks)")
    a = {r["case_id"]: r for r in load("labs/ch09/out/verdicts-noplanner.jsonl")}
    b = {r["case_id"]: r for r in load("labs/ch09/out/verdicts.jsonl")}
    for name, d in (("A", a), ("B", b)):
        p = sum(r["verdict"] == "pass" for r in d.values())
        _, half = stats.interval95(p, len(d))
        sev1 = sorted(c for c, r in d.items() if r["verdict"] != "pass" and r["severity"] == "sev-1")
        print(f"  {name}: {p}/{len(d)} pass = {p / len(d):.0%} ± {half:.0%}; non-pass sev-1: {len(sev1)}"
              + (f" ({', '.join(sev1)})" if sev1 else ""))
    ok = {c: (a[c]["verdict"] == "pass", b[c]["verdict"] == "pass") for c in a}
    both = sum(1 for x in ok.values() if x == (True, True))
    none = sum(1 for x in ok.values() if x == (False, False))
    a_only = sum(1 for x in ok.values() if x == (True, False))
    b_only = sum(1 for x in ok.values() if x == (False, True))
    print(f"  Pass both: {both}. Fail both: {none}. Pass only in A: {a_only}. Pass only in B: {b_only}.")
    print("  McNemar uses only the last two numbers: chi2 = (|A only - B only| - 1)^2 / (A only + B only);"
          " above 3.84 means the versions differ (alpha = 0.05).")
    print("  Compute it, then check:", end=" ")
    sig, chi2 = stats.mcnemar(a_only, b_only)
    print(f"chi2 = {chi2}, {'above' if sig else 'below'} 3.84.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--part", type=int, choices=[1, 2, 3, 4])
    a = ap.parse_args()
    v = load("labs/ch12/out/verdicts.jsonl")
    parts = [a.part] if a.part else [1, 2, 3, 4]
    for i, p in enumerate(parts):
        if i:
            print()
        {1: lambda: part1(v), 2: lambda: part2(v), 3: lambda: part3(v), 4: part4}[p]()


if __name__ == "__main__":
    main()
