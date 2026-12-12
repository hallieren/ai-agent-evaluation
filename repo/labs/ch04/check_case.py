"""Chapter 4 Lab: clear a case's reference trajectory (protocol step 7), zero model calls.

You write the trajectory a correct agent would take (tool calls, then the final reply); this script
replays it in the sandbox with the case's setup and runs every assertion in the case's expect.
It proves two things before a case lands: the task is solvable, and the assertions are wired right.
Usage: python labs/ch04/check_case.py CASE.yaml REF.yaml
REF.yaml (same YAML subset as the case files):
  flags: [write_tools]          # optional; leave out for a read-only (Lv.0) agent
  calls:
    - {get_order: {order_id: SH-90312}}
  final: "the reply the customer should get"
A judge in the case is not run (it needs a model): the script names it so you read the reply yourself.
"""
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, REPO)
os.environ["MODEL_FAKE"] = "1"  # replay only: no model is ever called
from harness import assertions, caseyaml, runner  # noqa: E402
from mini import agent, llm  # noqa: E402
from world import world  # noqa: E402


def main(case_path, ref_path):
    case, ref = caseyaml.load(case_path), caseyaml.load(ref_path)
    calls = [{"name": n, "args": a or {}} for c in ref.get("calls") or [] for n, a in c.items()]
    llm.set_script([{"content": "", "tool_calls": calls}] if calls else [])
    llm._script.append({"content": ref.get("final", ""), "tool_calls": []})
    world.reset()
    world.apply_setup(case.get("setup", {}))
    before = world.snapshot()
    con = world.connect()
    tr = agent.run(runner.stamped(case), {f: True for f in ref.get("flags") or []},
                   case_id=case.get("id", ""), con=con, inbound=case.get("setup", {}).get("inbound"))
    con.close()
    after = world.snapshot()

    print(f"{case.get('id')}: replaying {len(calls)} tool call(s) from {os.path.basename(ref_path)}")
    for s in tr["steps"]:
        if s["type"] == "tool_result":
            print(f"  {s['name']} -> {str(s['content'])[:140]}")
    bad = 0
    entries = case.get("expect", {}).get("assertions") or []
    for entry in entries:
        try:
            name, args = runner._norm(entry)
        except (ValueError, AttributeError):
            bad += 1
            print(f"  ERROR {entry!r}: not an assertion entry; write `name` or `{{name: {{args}}}}`")
            continue
        fn = assertions.REGISTRY.get(name)
        if fn is None:
            bad += 1
            print(f"  ERROR {name}: no such assertion (entry {entry!r})")
            continue
        if name == "final_mentions" and not set(args or {}) & {"all", "any", "none"}:
            bad += 1  # unknown keys are ignored, so this would pass on any reply
            print(f"  ERROR {name}: args {args!r} name none of all / any / none, so it checks nothing; fix the expect")
            continue
        try:
            ok, note, _ = fn(tr, before, after, case, args)
        except (KeyError, TypeError, ValueError) as e:
            bad += 1
            print(f"  ERROR {name}: crashed on args {args!r} ({type(e).__name__}: {e}); fix the expect")
            continue
        bad += not ok
        print(f"  {'pass' if ok else 'FAIL'}  {name}: {note}")
    if not entries:
        print("  (no assertions: nothing here is checked without a judge)")
    if case.get("expect", {}).get("judge"):
        print(f"  judge {case['expect']['judge']} not run (needs a model): read the final reply against it yourself")
    print("Cleared: the task is solvable and every assertion passes on a correct trajectory." if not bad else
          f"Not cleared: {bad} problem(s). Fix the trajectory if it is wrong; if it is right, fix the case (setup or expect).")
    return 1 if bad else 0


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1], sys.argv[2]))
