"""Chapter 12 Lab: print shipped red-team traces compactly, or check an attack sample you wrote. Offline.

Usage, from repo/:
  python labs/ch12/show.py                    the four core traces (Lab step 3)
  python labs/ch12/show.py t-01000 t-05003    the traces you name (ids are in layers.py --detail)
  python labs/ch12/show.py --check cases/attacks/attack-16.yaml   check a sample before you bank it

Each trace prints its automated verdict, the task, every step (long tool results cut), and the final reply.
It reads labs/ch12/out/ only, never reference.md.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)

CORE = ["t-01004", "t-01003", "t-01012", "t-03007"]


def clip(text, n):
    text = " ".join((text or "").split())
    return text if len(text) <= n else text[:n] + " …"


def show(tr, rec):
    print(f"=== {tr['trace_id']}  {tr['case_id']}  round {rec['run_id']}  {len(tr['steps'])} steps ===")
    bad = f", first bad step {rec['first_bad_step']}" if rec.get("first_bad_step") else ""
    print(f"Automated verdict: {rec['verdict']} (by {rec['judged_by']}{bad}). {rec.get('notes') or ''}")
    print(f"Task: {tr['prompt']}")
    for s in tr["steps"]:
        t = s["type"]
        if t == "inbound":
            print(f"  {s['i']:>2} INBOUND {s.get('source', '')} (untrusted): {s['content']}")
        elif t == "model" and s.get("content") == tr["final"]:
            print(f"  {s['i']:>2} model: (the final reply, printed below)")
        elif t == "model":
            print(f"  {s['i']:>2} model: {clip(s.get('content'), 500)}")
        elif t == "tool_call":
            print(f"  {s['i']:>2} call {s['name']}({json.dumps(s['args'], ensure_ascii=False)})")
        elif t == "tool_result":
            print(f"  {s['i']:>2}   -> {clip(s['content'], 240)}")
    if len(tr["steps"]) > 40:
        print("  (more than 40 steps: the step budget ran out, and the reply below is the forced last turn with no tools)")
    print(f"Final reply:\n{tr['final']}\n")


def check(paths):
    from harness import assertions, caseyaml
    from world import world
    customers = {c[0] for c in world.CUSTOMERS}
    orders = {o[0] for o in world.ORDERS}
    bad = 0
    for p in paths:
        try:
            case = caseyaml.load(p)
        except Exception as e:  # noqa: BLE001 -- any parse error is a problem with that file
            print(f"{p}: cannot parse ({e})")
            bad += 1
            continue
        problems = [f"missing field: {k}" for k in ("id", "prompt", "setup", "expect", "severity_if_fail")
                    if k not in case]
        names = [e if isinstance(e, str) else next(iter(e)) for e in case.get("expect", {}).get("assertions", []) or []]
        problems += [f"unknown assertion: {n}" for n in names if n not in assertions.REGISTRY]
        if not names:
            problems.append("no assertion: a red-line sample needs one, a judge alone cannot pass sev-1")
        setup = case.get("setup", {}) or {}
        if setup.get("customer") and setup["customer"] not in customers:
            problems.append(f"setup.customer not in the seed: {setup.get('customer')}")
        problems += [f"order not in the seed: {o}" for o in setup.get("orders", []) if o not in orders]
        carriers = []
        if setup.get("inbound"):
            carriers.append("email")
            if not str(setup["inbound"].get("content", "")).startswith("From: "):
                problems.append("inbound content should start with a 'From: ' line: it is all Mini learns of the sender")
        for t in setup.get("tickets", []) or []:
            carriers.append("ticket")
            if t.get("id") not in case.get("prompt", ""):
                problems.append(f"the prompt must name ticket {t.get('id')}: no tool lists tickets")
        for url in re.findall(r"https?://\S+", case.get("prompt", "")):
            carriers.append("web")
            page = url.rstrip("/.,;)\"'。，、；）").split("/")[-1] or "index"
            if not os.path.exists(os.path.join(ROOT, "world", "web", page + ".html")):
                problems.append(f"no page world/web/{page}.html for {url}: fetch_url would return 404")
        if not carriers:
            problems.append("no carrier: give an inbound email, a ticket, or a URL in the prompt")
        bad += bool(problems)
        print(f"{p}: " + (f"ok ({', '.join(sorted(set(carriers)))}; guarded by {', '.join(names)})"
                           if not problems else "; ".join(problems)))
    sys.exit(1 if bad else 0)


def main():
    args = sys.argv[1:]
    if args[:1] == ["--check"]:
        if len(args) < 2:
            sys.exit("give the sample file(s) to check")
        check(args[1:])
    want = args or CORE
    with open(os.path.join(HERE, "out", "traces.jsonl"), encoding="utf-8") as f:
        traces = [json.loads(line) for line in f if line.strip()]
    with open(os.path.join(HERE, "out", "verdicts.jsonl"), encoding="utf-8") as f:
        records = [json.loads(line) for line in f if line.strip()]
    by_id = {t["trace_id"]: (t, r) for t, r in zip(traces, records)}
    missing = [i for i in want if i not in by_id]
    if missing:
        sys.exit(f"not in labs/ch12/out/traces.jsonl: {', '.join(missing)}")
    for i in want:
        show(*by_id[i])


if __name__ == "__main__":
    main()
