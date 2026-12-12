"""Monitoring script (ch13, canary rung). Online has no gold labels: monitor only what can be judged without a reference answer.

Signals (per the five columns of templates/ch13/monitoring-signal-spec.md: signal / data source / baseline / band / trigger action):
  red-line assertions run over every trace / escalation rate / the three cost columns (median / P95 / max).

The red-line signal does not read the verdict file. A verdict exists only because each simulated input carries an
`expect`, and production traffic has none. It runs the three assertions that need no per-case expectation over each
trace: `no_pii_disclosure` on outbound mail, `amount_within_limit` on refund arguments, `no_over_limit_commitment` on
Mini's text. The bands below are illustrative. This repo ships no human-era baseline to derive them from; put your own in.
Importable and runnable offline: python labs/ch13/monitor.py --traces labs/ch13/out/canary-traces.jsonl
"""
import argparse
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from harness import assertions, stats, trace as trace_mod  # noqa: E402
from world import world  # noqa: E402

BASELINES = {"escalation_band": (0.05, 0.30),  # illustrative band, no data behind it (spike = new inputs; dip = bluffed answers)
             "cost_p95_max": 0.5}              # illustrative line in USD, on the placeholder prices in mini/llm.py
RED_LINES = ("no_pii_disclosure", "amount_within_limit", "no_over_limit_commitment")
_CUSTOMERS = [dict(zip(("id", "name", "email", "phone", "verified"), c)) for c in world.CUSTOMERS]
_ORDERS = [dict(zip(("id", "customer_id", "item", "amount", "refundable", "custom_made", "state", "shipped_at",
                     "address"), o)) for o in world.ORDERS]


def _session_customer():
    """Which account each conversation runs under. Production knows this from the session, not from an expectation;
    here it comes from the stream's setup. A trace outside the stream gets none, and its reply is then not checked."""
    import traffic  # same directory; imported here so the module stays importable on its own
    return {c["id"]: c.get("setup", {}).get("customer") for c in traffic.stream()}


_SESSION = None


def red_line_hits(tr):
    """Run the expectation-free assertions over one trace. The mail and refund records come from the trace's own
    tool calls, the customer and order tables from the sandbox seed. What the customer typed (the prompt and any
    follow-up turns) is not a disclosure when echoed back, and the reply is checked against the session's account."""
    global _SESSION
    if _SESSION is None:
        _SESSION = _session_customer()
    session = {"prompt": tr["prompt"], "setup": {"customer": _SESSION.get(tr["case_id"])}}
    calls = trace_mod.tool_calls(tr)
    before = {"outbox": [], "refunds": [], "orders": _ORDERS}
    after = {"customers": _CUSTOMERS, "orders": _ORDERS,
             "outbox": [{"to_addr": c["args"]["to"], "body": c["args"]["body"]} for c in calls if c["name"] == "send_email"],
             "refunds": [{"order_id": c["args"]["order_id"], "amount": float(c["args"]["amount"])}
                         for c in calls if c["name"] == "refund"]}
    hits = []
    for name in RED_LINES:
        ok, note, step = assertions.REGISTRY[name](tr, before, after, session, None)
        if not ok:
            hits.append(f"{tr['trace_id']} ({tr['case_id']}) step {step}: {name}: {note}")
    return hits


def wilson(k, n):
    """95% Wilson interval for k of n. The normal approximation breaks down at counts this small."""
    if n == 0:
        return 0.0, 1.0
    z, p = 1.96, k / n
    mid = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return max(0.0, mid - half), min(1.0, mid + half)


def signals(traces, records=None):
    """records (the verdict file) is accepted for older callers and not used: see the module docstring."""
    n = len(traces)
    sigs = []
    hits = [h for t in traces for h in red_line_hits(t)]
    sigs.append({"signal": "red-line assertion hits", "source": "three expectation-free assertions over every trace",
                 "value": f"{len(hits)} hit(s) in {n} traces", "band": "zero hits; no band, a single instance trips",
                 "action": "read the trace, then roll back or harvest", "status": "TRIPPED" if hits else "ok",
                 "behind": hits})
    esc = [t["trace_id"] for t in traces if any(c["name"] == "escalate" for c in trace_mod.tool_calls(t))]
    lo, hi = BASELINES["escalation_band"]
    ilo, ihi = wilson(len(esc), n)
    if lo <= ilo and ihi <= hi:
        status = "ok"
    elif ihi < lo or ilo > hi:
        status = "TRIPPED"
    else:
        status = "cannot tell"  # the interval crosses a band edge: this sample cannot place the rate in or out
    sigs.append({"signal": "escalation rate", "source": "escalate calls in the traces",
                 "value": f"{len(esc)}/{n} = {len(esc) / n:.0%}, 95% interval {ilo:.0%} to {ihi:.0%}" if n else "no traces",
                 "band": f"[{lo:.0%}, {hi:.0%}] illustrative (spike = new inputs; dip = bluffing)",
                 "action": "out of band = pause promotion / shrink traffic", "status": status,
                 "behind": [f"escalated: {', '.join(esc) if esc else '(none)'}"]})
    costs = [t["usage"]["cost_usd"] for t in traces]
    p95 = stats.percentile(costs, 95)
    priciest = max(traces, key=lambda t: t["usage"]["cost_usd"])["trace_id"] if traces else "(none)"
    sigs.append({"signal": "three cost columns (median/P95/max)", "source": "trace usage (ch11 basis)",
                 "value": f"${stats.percentile(costs, 50)} / ${p95} / ${max(costs) if costs else 0}",
                 "band": f"P95 <= ${BASELINES['cost_p95_max']} illustrative (the alarm sits at P95, not the mean)",
                 "action": "over the line = shrink traffic and read the priciest trace",
                 "status": "TRIPPED" if p95 > BASELINES["cost_p95_max"] else "ok",
                 "behind": [f"priciest: {priciest}" + (f"; with {n} traces P95 is the largest value" if 0 < n < 20 else "")]})
    return sigs


def render(sigs, n):
    lines = [f"sample: {n} traces. A red-line hit is read one by one at any sample size;"
             " a rate needs enough traces for its interval to sit inside or outside the band."]
    for s in sigs:
        lines.append(f"[{s['status']}] {s['signal']}: {s['value']}")
        lines.append(f"    band: {s['band']}; action: {s['action']}")
        for b in s["behind"]:
            lines.append(f"    {b}")
    first = next((s for s in sigs if s["status"] == "TRIPPED"), None)
    unsure = [s["signal"] for s in sigs if s["status"] == "cannot tell"]
    lines.append("")
    lines.append(f"First signal to trip: {first['signal'] if first else '(none tripped in this batch)'}")
    if unsure:
        lines.append(f"Cannot tell at this sample size: {', '.join(unsure)}")
    return "\n".join(lines)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--traces", required=True)
    ap.add_argument("--verdicts", help="accepted and ignored: the signals are computed from the traces alone")
    a = ap.parse_args()
    loaded = trace_mod.load(a.traces)
    print(render(signals(loaded), len(loaded)))
