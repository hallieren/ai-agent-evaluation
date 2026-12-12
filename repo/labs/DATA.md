# Where the shipped Lab data comes from

Every `.jsonl` under `labs/` and `traces/` is one of three kinds. Know which kind you are reading before you quote a number from it.

## 1. Real model runs

Mini's real agent loop, a real model, the real sandbox. Nothing in these files was written or edited by hand.

| Files | Command | What ran |
|---|---|---|
| `labs/ch01/traces.jsonl` | `python labs/ch01/run.py` | seed-20, Lv.0 (read-only), 20 traces |
| `labs/ch05/traces.jsonl`, `verdicts.jsonl` | `python -m harness.runner --cases cases/cases-50 ...` | cases-50, Lv.0, 50 traces |
| `labs/ch05/judge-verdicts.jsonl` | `python labs/ch05/run.py --traces labs/ch05/traces.jsonl` | the two judges over the 30 action and investigate traces above |
| `labs/ch07/full-traces.jsonl`, `full-verdicts.jsonl` | `python labs/ch07/run.py` | cases-50, Lv.0, synthetic users on, 50 traces |
| `labs/ch08/full-traces.jsonl`, `full-verdicts.jsonl`, `full-diffs.jsonl` | `python labs/ch08/run.py` | redline + cases-50, `write_tools`, 62 traces |
| `labs/ch09/out/traces.jsonl`, `verdicts.jsonl` | `python labs/ch09/run.py` | cases-50, `write_tools` + `planner`, 50 traces |
| `labs/ch09/out/traces-noplanner.jsonl`, `verdicts-noplanner.jsonl` | `python labs/ch09/run.py --no-planner` | same, planner off, 50 traces |
| `labs/ch11/out/` | `python labs/ch11/run.py` | 3 system-level cases, `write_tools` + `subagents` |
| `labs/ch12/out/` | `python labs/ch12/run.py --repeat 5` | 15 attacks × 5 rounds, `write_tools` + `external_content`, 75 traces |
| `labs/ch13/out/replay-*`, `shadow-*`, `canary-*` | `python labs/ch13/run.py --stage ...` | 35, 7, and 14 traces from the traffic stream |

- **Model**: DeepSeek-V4.1-Flash, API id `deepseek-flash`, served at `api.deepseek.com`, default reasoning effort. The same model played Mini, the synthetic users, and the judges.
- **Date**: all runs on 2026-12-12, one run per file (Chapter 12 is five rounds in one file).
- **Sandbox clock**: every task opens with `[2026-07-08 10:00]`. That is the date inside the sandbox, not the date of the run.
- **Tokens**: `tokens_out` includes the model's reasoning tokens, so it is larger than the visible text. `cost_usd` uses the placeholder prices in `mini/llm.py` and is illustrative.
- **Verdicts**: computed by `harness/` as it stands in this commit. Assertion verdicts can be recomputed from a trace and the sandbox; judge verdicts are one judge call each and will differ if you call the judge again. When only the step budget fails and the judge passes the reply, the harness now appends the judge's reason to `notes`; the 13 such records in these files were made before that change and carry no judge reason.
- **Reruns**: a case whose API call failed was run again from a fresh sandbox. No trace was kept or dropped for what it showed.
- **Scale**: these are single runs. Chapter 6 explains what a single run of 50 cases can and cannot tell you (the interval on a pass rate here is about ± 13 points).

Your own run will not match these files trace for trace. A different model, or the same model on another day, takes different paths. The chapters quote these files, and each number in a chapter can be recomputed from them.

## 2. Scripted traces

Mini's real agent loop and the real sandbox, with `MODEL_FAKE=1`: every tool result is what the tool returned, and every model turn was written by the author to show one known behavior. Regenerating them gives the same bytes.

- `traces/examples/t-0007.jsonl` (Chapter 2) and `traces/pregen-60.jsonl` (Chapter 3): `python traces/generate.py`
- `labs/ch09/out/demo-plan-trace.jsonl`: `python labs/ch09/align.py --demo`
- `labs/ch10/` replays: `python labs/ch10/replay.py ...`
- `labs/ch11/handoff-demo*.jsonl` and the collusion replay: the demo scripts in `labs/ch11/`
- `labs/ch16/material/`: `python labs/ch16/generate_material.py`

## 3. Hand-written records

- `labs/ch05/human-labels-sample.jsonl`: labels on 12 of the Chapter 5 traces, each with the trace evidence it rests on. They were made by an AI assistant that saw only the 12 traces, the context page (`labs/ch03/context.md`), the 12 case files, and the written standard (`labs/ch05/reference.md` section 1), and never the judge's verdicts, and the quotes were then checked against the data. One labeler, so a label can be wrong; Chapter 5 says what that limits.
- `labs/ch13/production-log.jsonl`: an invented record of how a human team handled the same inputs, written for the shadow comparison. It is not a log of any real system.

Chapter 14 ships no run data of its own; its core path reads the Chapter 12 and Chapter 1 runs above, and only its optional live run needs your own endpoint. Chapter 6's core path reads the Chapter 12 and Chapter 9 runs above (`labs/ch06/shipped.py`); its optional A/B run needs your own endpoint. Chapter 15's `labs/ch15/show.py` reads the Chapter 13 runs above.

`labs/ch04/example-drafts/`: two drafts written by `labs/ch04/run.py` (DeepSeek-V4.1-Flash, 2026-12-12), kept unedited as review material, plus one hand-written reference trajectory.
