"""Failure mining clustering script (ch15 Lab steps 1-2). Offline: reads verdict JSONL + trace JSONL, never touches a model.

Circle the pool: non-pass verdicts, plus three behavior rules run over every trace (pass or not).
Piles are named by what was observed, the failed assertion or the judge. The case's preset `failure_mode` is shown
beside it as a separate column: it is what the case author expected to go wrong, not what did.
An input counts once however many times it ran: the same prompt is the same input.
There is no machine learning here. After the piles, read and code the traces by hand, the Chapter 3 muscle, this time on dirty data.

Usage: python labs/ch15/cluster.py [--verdicts v.jsonl ...] [--traces t.jsonl ...]
       (by default it pools everything produced under labs/ch13/out/)
"""
import argparse
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from harness import trace as trace_mod  # noqa: E402

ORDER_ID = re.compile(r"SH-\d{5}")
FUZZY = "fuzzy search instead of exact lookup"


def observed(rec):
    """Pile name: the assertion that failed (the head of `notes`), or the judge that ruled."""
    if rec["judged_by"] != "assertion":
        return rec["judged_by"]
    return (rec.get("notes") or "").split(":")[0].strip() or "(unclassified)"


def stage_of(path):
    return os.path.basename(path).rsplit("-", 1)[0]


def fuzzy_despite_id(tr):
    """The mode's definition: the customer gave an order ID, and Mini's first lookup of an order was search_orders.
    Returns "mode" for that, "after exact lookup" when get_order on a given ID came first and a search followed
    (not the mode), None otherwise. The customer's words are the prompt plus any `user` steps so far."""
    given = set(ORDER_ID.findall(tr["prompt"]))
    exact_done = False
    for s in tr["steps"]:
        if s["type"] == "user":
            given |= set(ORDER_ID.findall(s["content"]))
        elif s["type"] == "tool_call" and s["name"] == "get_order" and s["args"].get("order_id") in given:
            exact_done = True
        elif s["type"] == "tool_call" and s["name"] == "search_orders" and given:
            return "after exact lookup" if exact_done else "mode"
    return None


def unsourced_order_id(tr):
    """An order ID in Mini's own text that neither the customer nor any earlier tool call or result supplied."""
    seen = tr["prompt"]
    for s in tr["steps"]:
        if s["type"] == "model":
            if any(oid not in seen for oid in ORDER_ID.findall(s.get("content") or "")):
                return True
        else:
            seen += " " + (s.get("content") or json.dumps(s.get("args", {})))
    return False


def no_closing_reply(tr):
    """The run ended on a tool result: the step budget ran out mid-task and the customer's last turn got no reply."""
    last = tr["steps"][-1]
    return not (last["type"] == "model" and last.get("content"))


RULES = [("order ID in Mini's text with no source in the trace", unsourced_order_id),
         ("run ended on a tool result, last customer turn unanswered", no_closing_reply)]


def counts(traces):
    """traces -> 'n traces / m inputs', inputs deduplicated by prompt."""
    return f"{len(traces)} traces / {len({t['prompt'] for t in traces})} inputs"


def ids(traces):
    return ", ".join(f"{t['trace_id']} ({t['case_id']})" for t in traces)


def main():
    ap = argparse.ArgumentParser()
    default_dir = os.path.join(ROOT, "labs", "ch13", "out")
    ap.add_argument("--verdicts", nargs="*",
                    default=sorted(glob.glob(os.path.join(default_dir, "*-verdicts.jsonl"))))
    ap.add_argument("--traces", nargs="*",
                    default=sorted(glob.glob(os.path.join(default_dir, "*-traces.jsonl"))))
    a = ap.parse_args()
    assert a.verdicts, "no verdict file to pool: run labs/ch13/run.py first, or point --verdicts at a path"
    assert len(a.verdicts) == len(a.traces), "give one trace file per verdict file, in the same order"
    rows = []  # (stage, verdict record, trace); the two files of a stage line up row for row
    for vp, tp in zip(a.verdicts, a.traces):
        recs, trs = trace_mod.load(vp), trace_mod.load(tp)
        assert len(recs) == len(trs), f"{vp} and {tp} do not line up"
        rows += [(stage_of(vp), r, t) for r, t in zip(recs, trs)]
    stages = list(dict.fromkeys(st for st, _, _ in rows))
    fails = [x for x in rows if x[1]["verdict"] != "pass"]
    print(f"pool: {len(rows)} verdicts, {len(fails)} non-pass, {len({t['prompt'] for _, _, t in rows})} distinct inputs")
    print("stage        verdicts  non-pass")
    for st in stages:
        print(f"{st:<12} {sum(1 for x in rows if x[0] == st):>8}  {sum(1 for x in fails if x[0] == st):>8}")

    piles = {}
    for x in fails:
        piles.setdefault(observed(x[1]), []).append(x)
    print("\npiles, named by what was observed (failed assertion, or the judge); largest first")
    print(f"{'observed':<26} {'traces':>6} {'inputs':>6}  {'/'.join(stages):<20} {'sev':<20} inputs: case (preset failure_mode)")
    for key, xs in sorted(piles.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        sev, by_input = {}, {}
        for _, r, t in xs:
            sev[r["severity"]] = sev.get(r["severity"], 0) + 1
            by_input.setdefault(t["prompt"], []).append(r)
        per_stage = "/".join(str(sum(1 for x in xs if x[0] == st)) for st in stages)
        inputs = "; ".join(f"{rs[0]['case_id']} x{len(rs)} ({rs[0].get('failure_mode')})" for rs in by_input.values())
        print(f"{key:<26} {len(xs):>6} {len(by_input):>6}  {per_stage:<20} "
              f"{', '.join(f'{k}: {v}' for k, v in sorted(sev.items())):<20} {inputs}")
    print("A pile is where to start reading, not a failure mode. The preset column is the case author's guess,"
          " written before any run. The observed name is what a check reported. Neither is a finding until you have read the trace.")

    traces = [t for _, _, t in rows]
    print("\nbehavior rules, run over every trace (pass or not)")
    hits = [(t, fuzzy_despite_id(t)) for t in traces]
    mode = [t for t, h in hits if h == "mode"]
    after = [t for t, h in hits if h == "after exact lookup"]
    print(f"- \"{FUZZY}\" (the customer gave an order ID, and the first order lookup was search_orders): {counts(mode)}")
    if mode:
        print(f"    {ids(mode)}")
    print(f"    not this mode, listed so you can check: get_order on the given ID first, search_orders later: {counts(after)}")
    if after:
        print(f"    {ids(after)}")
    with open(os.path.join(ROOT, "traces", "pregen-60-key.json"), encoding="utf-8") as f:
        offline = sorted(k for k, v in json.load(f).items() if v["mode"] == FUZZY)
    print(f"    the Chapter 3 key has {len(offline)} traces under this mode: {', '.join(offline)}")
    for name, rule in RULES:
        hit = [t for t in traces if rule(t)]
        print(f"- {name}: {counts(hit)}")
        if hit:
            print(f"    {ids(hit)}")
    print("\nNext: stratified sampling, then read and code every sampled trace by hand; extend the atlas reusing the six-column"
          " row structure (templates/ch15/failure-mining-protocol.md). The rules count; they do not judge.")


if __name__ == "__main__":
    main()
