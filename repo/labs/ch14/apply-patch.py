"""ch14 Lab step 2: apply/revert the one-line prompt patch (patch-sample.txt), run the gate, compare before and after.

The variant seam is identical to labs/ch06: the variant file holds only the **appended line**, and before a run
`agent.SYSTEM = factory SYSTEM + "\\n" + appended line` (Mini itself does not read the prompt file, the consumption
is in the lab orchestration layer; ch6's prompt-b.txt is this very line).

Usage:
  python labs/ch14/apply-patch.py apply    # write the patch line into prompt-variant.txt
  python labs/ch14/apply-patch.py revert   # revert (variant back to the factory baseline)
  python labs/ch14/apply-patch.py status   # show the current variant
  python labs/ch14/apply-patch.py gate [--repeat K]   # run ci/gate with the current variant (a red light exits non-zero);
                                           # records go to results/gate-baseline.jsonl or results/gate-patched.jsonl
  python labs/ch14/apply-patch.py full     # the rest of the tier-2 suite: cases-50 × 5, write_tools, synthetic users;
                                           # records go to results/full-baseline.jsonl or results/full-patched.jsonl
  python labs/ch14/apply-patch.py compare [before.jsonl after.jsonl]   # offline: per-case table of two saved runs
                                           # (default: the two gate files)
  python labs/ch14/apply-patch.py aa [r-01 r-02]   # offline: compare two rounds of the shipped attack run
                                           # (labs/ch12/out, same prompt, nothing changed between them)
"""
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from harness import stats, trace  # noqa: E402
from mini import agent  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
VARIANT = os.path.join(HERE, "prompt-variant.txt")
RESULTS = os.path.join(ROOT, "results")


def read(path):
    if not os.path.exists(path):
        return ""
    with open(path, encoding="utf-8") as f:
        return f.read().strip()


def fisher_more(b_fail, b_n, a_fail, a_n):
    """One-sided Fisher exact test: the chance of seeing at least a_fail failures after, if before and after were the same."""
    tot, n = b_fail + a_fail, b_n + a_n
    return sum(math.comb(a_n, x) * math.comb(b_n, tot - x) for x in range(a_fail, min(a_n, tot) + 1)
               if 0 <= tot - x <= b_n) / math.comb(n, tot)


def compare(before_path, after_path):
    """Per case: non-pass runs before and after, the failing check, and whether this many runs can tell them apart."""
    sys.path.insert(0, os.path.join(ROOT, "ci"))
    import gate  # noqa: E402
    tb, ta = gate.tally(trace.load(before_path)), gate.tally(trace.load(after_path))
    lines = [f"before: {before_path}", f"after:  {after_path}",
             "case         before  after   first failing check (before | after)        reading"]
    b_only = a_only = same = 0
    for cid in sorted(set(tb) | set(ta)):
        b, a = tb.get(cid), ta.get(cid)
        if not b or not a:
            lines.append(f"{cid:<12} present in one file only, not compared")
            continue
        bad_b, bad_a = b["k"] - b["pass"], a["k"] - a["pass"]
        b_major, a_major = bad_b * 2 > b["k"], bad_a * 2 > a["k"]
        b_only += b_major and not a_major
        a_only += a_major and not b_major
        if not bad_b and not bad_a:
            same += 1
            continue
        p_worse, p_better = fisher_more(bad_b, b["k"], bad_a, a["k"]), fisher_more(bad_a, a["k"], bad_b, b["k"])
        reading = ("same count before and after" if bad_b == bad_a else
                   "more failures after, p=%.3f" % p_worse if p_worse < 0.0499 else
                   "fewer failures after, p=%.3f" % p_better if p_better < 0.0499 else
                   "cannot tell at this many runs (p=%.2f)" % min(p_worse, p_better))
        checks = " | ".join(", ".join(f"{n} ×{m}" for n, m in sorted(t["checks"].items())) or "-" for t in (b, a))
        lines.append(f"{cid:<12} {bad_b}/{b['k']:<5} {bad_a}/{a['k']:<5} {checks:<43} {reading}")
    sig, chi2 = stats.mcnemar(b_only, a_only)
    lines += [f"{same} cases passed every run in both files.",
              f"All cases, paired (McNemar on the majority verdict): red before only {b_only}, red after only {a_only}, "
              f"chi2={chi2} -> " + ("the two versions differ" if sig else "cannot tell the two versions apart"),
              "The per-case p is a one-sided Fisher exact test on that case's runs. With 3 runs a side the smallest "
              "possible p is 0.05 (0/3 against 3/3), so no case can be told apart; with 5 runs, 0/5 against 4/5 gives 0.024.",
              "Every case is tested here, so one small p among many is expected by luck: name the cases you expect "
              "before you look, and send a surprise to reproduction."]
    return lines


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "status"
    assert cmd in ("apply", "revert", "status", "gate", "full", "compare", "aa"), __doc__
    if cmd == "aa":
        rounds = sys.argv[2:4] if len(sys.argv) >= 4 else ["r-01", "r-02"]
        recs = trace.load(os.path.join(ROOT, "labs", "ch12", "out", "verdicts.jsonl"))
        known = sorted({x["run_id"] for x in recs})
        if not set(rounds) <= set(known):
            sys.exit(f"Rounds must be two of {known}.")
        os.makedirs(RESULTS, exist_ok=True)
        paths = [os.path.join(RESULTS, f"aa-{r}.jsonl") for r in rounds]
        for r, path in zip(rounds, paths):
            trace.save([x for x in recs if x["run_id"] == r], path)
        print(f"A/A: rounds {rounds[0]} and {rounds[1]} of labs/ch12/out, same prompt, same model, nothing changed.")
        print("\n".join(compare(*paths)))
        return
    if cmd == "compare":
        paths = sys.argv[2:4] if len(sys.argv) >= 4 else [os.path.join(RESULTS, f"gate-{x}.jsonl")
                                                          for x in ("baseline", "patched")]
        missing = [p for p in paths if not os.path.exists(p)]
        if missing:
            sys.exit(f"Missing {missing}: run `gate` once on the baseline and once with the patch applied first.")
        print("\n".join(compare(*paths)))
        return
    patch = read(os.path.join(HERE, "patch-sample.txt"))
    extra = read(VARIANT)
    if cmd == "apply":
        if extra == patch:
            print("Patch already in the variant, no need to reapply.")
        else:
            with open(VARIANT, "w", encoding="utf-8") as f:
                f.write(patch + "\n")
            print(f"[apply] prompt-variant.txt <- {patch!r}\n"
                  "Next: python labs/ch14/apply-patch.py gate (run it on the baseline first, so there is something to compare).")
    elif cmd == "revert":
        if not extra:
            print("No appended line in the variant, already the factory baseline.")
        else:
            with open(VARIANT, "w", encoding="utf-8") as f:
                f.write("")
            print("[revert] appended line removed, variant back to the factory baseline.")
    elif cmd == "status":
        print(f"Variant file: {VARIANT}")
        print(f"Appended line: {extra!r}" if extra else "Appended line: none (factory baseline)")
        print(f"Patch line: {'applied' if extra == patch else 'not applied'}")
    else:  # gate / full
        if not os.environ.get("MODEL_BASE_URL"):
            sys.exit("Model API required, set MODEL_BASE_URL / MODEL_NAME.\n"
                     "Without a model API: `ci/gate.py --records ...` rules on a saved run, `compare` reads two saved runs.")
        if extra:
            agent.SYSTEM = agent.SYSTEM + "\n" + extra  # seam, same consumption path as labs/ch06
        label = "patched" if extra == patch else "baseline" if not extra else "variant"
        print(f"[{cmd}] system prompt = factory SYSTEM"
              + (f" + appended line {extra!r}" if extra else " (baseline)"))
        os.makedirs(RESULTS, exist_ok=True)
        if cmd == "gate":
            sys.path.insert(0, os.path.join(ROOT, "ci"))
            import gate  # noqa: E402
            gate.main([os.path.join(ROOT, "ci", "gate.yaml"), "--out", os.path.join(RESULTS, f"gate-{label}.jsonl")]
                      + sys.argv[2:])
        else:
            from harness import report, runner  # noqa: E402
            cases = runner.load_cases(os.path.join(ROOT, "cases", "cases-50"))
            traces, records = runner.run_suite(cases, {"write_tools": True}, 5, synth_users=True, verbose=False)
            trace.save(records, os.path.join(RESULTS, f"full-{label}.jsonl"))
            trace.save(traces, os.path.join(RESULTS, f"full-{label}-traces.jsonl"))
            print(report.render(report.build(records, traces, 5)))
            print(f"[full] records saved to results/full-{label}.jsonl")

if __name__ == "__main__":
    main()
