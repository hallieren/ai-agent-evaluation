# cases/capability: the capability set

Cases written eval-first that the agent cannot pass yet live here (Chapter 4). The schema is identical to `cases-50`.

- Run on every version: `python -m harness.runner --cases cases/capability --repeat 5`, reported on its own line, **outside the gate** (the suites list in `ci/gate.yaml` names `cases/redline` and `cases/attacks` only).
- Graduation rule (Chapter 15): pass `--repeat 5` on two consecutive versions, then move the file into the matching regression directory (`cases-50` / `redline` / `attacks`); a sev-1 case also needs a deterministic assertion first. Record the first-run score on graduation day.
- Saturation: the capability set all green while the regression set is all green too means add harder cases, not celebrate.

This directory ships empty: it holds this README and no case file. Its first residents are the cases you write in Chapter 4's "a new requirement becomes a new case first" step, such as the three address-change cases the chapter describes.

Three cases that belong here by the definition above still sit in `cases-50`: case-121, case-122, and case-138 expect a refund to be executed, which a read-only agent (Lv.0, before Chapter 8's `write_tools`) cannot do. They were left in place because the shipped runs of later chapters use `cases-50` as it is. When you read a Lv.0 pass rate on `cases-50`, count them as capability cases.
