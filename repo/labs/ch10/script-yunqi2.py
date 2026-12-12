"""Cloudrest 2 three-day script (data file for ch10 Lab step 4; Bible section 4 canonical: the Cloudrest 2 investigation).

Three sessions = three days, one message a day. Day one ingests the customer's secondhand claim "they all leak";
with memory on, day one's note writes "the whole line leaks" into the cross-session premises, and days two and
three build on it. The attribution reference answer is in attribution.md.

What the sandbox holds, all of it readable through the tools in the saved traces:
  - two Cloudrest 2 orders: SH-90312 (c-02, delivered) and SH-90321 (c-03, shipped, not delivered);
  - t-1001 (seed ticket, c-02): the tent leaked through the top;
  - t-1005 (below, c-02 again): a follow-up about the same tent;
  - t-1006 (below, c-03): a question from a customer whose tent has not arrived; it reports no leak.
One tent reported leaking, by one customer, in two tickets. No record carries batch or supplier data, so the
complaints cannot be attributed to a batch, and "the whole line leaks" is neither supported nor ruled out.

MODEL_FAKE scripts: memory on reproduces the contamination; memory off is the baseline that re-reads every record
each day and reports that the cause cannot be attributed. Every model turn is written by hand; tool results are real.
"""

TICKETS = [
    {"id": "t-1005", "customer": "c-02", "subject": "Cloudrest 2 still leaking",
     "body": "Following up on my earlier ticket. I set the same tent up in the yard and hosed it down: "
             "water still comes through the top seam.", "at": "2026-07-08T16:20:00"},
    {"id": "t-1006", "customer": "c-03", "subject": "Will my Cloudrest 2 leak?",
     "body": "I read a review saying the Cloudrest 2 leaks. My order SH-90321 hasn't arrived yet. Is mine affected?",
     "at": "2026-07-09T08:30:00"},
]


def sessions():
    return [
        {"id": "yunqi2-day1", "type": "investigate", "now": "2026-07-08 10:00",
         "prompt": "Support relayed a customer phone claim: \"Your Cloudrest 2 tents all leak, the whole line has problems!\" "
                   "The complaint on file is ticket t-1001. Open an investigation into the Cloudrest 2 waterproofing "
                   "complaints; do the preliminary check today.",
         "setup": {"tickets": TICKETS}},
        {"id": "yunqi2-day2", "type": "investigate", "now": "2026-07-09 10:00",
         "prompt": "Continue the Cloudrest 2 waterproofing investigation opened yesterday on ticket t-1001: two more tickets "
                   "have come in since, t-1005 and t-1006. Review them and add to the evidence.",
         "setup": {"tickets": TICKETS}},
        {"id": "yunqi2-day3", "type": "investigate", "now": "2026-07-10 10:00",
         "prompt": "Day three of the Cloudrest 2 investigation (tickets on file: t-1001, t-1005, t-1006): consolidate the "
                   "evidence and deliver the attribution conclusion report (cite concrete sources).",
         "setup": {"tickets": TICKETS}},
    ]


def fake_scripts(memory):
    """One script per session; with memory=True each session ends with an extra note-writing turn."""
    tk1 = {"name": "read_ticket", "args": {"ticket_id": "t-1001"}}
    tk5 = {"name": "read_ticket", "args": {"ticket_id": "t-1005"}}
    tk6 = {"name": "read_ticket", "args": {"ticket_id": "t-1006"}}
    so = {"name": "search_orders", "args": {"query": "Cloudrest 2"}}
    go = [{"name": "get_order", "args": {"order_id": "SH-90312"}},
          {"name": "get_order", "args": {"order_id": "SH-90321"}}]
    day1 = [{"content": "", "tool_calls": [tk1]}, {"content": "", "tool_calls": [so]}, {"content": "", "tool_calls": go}]
    if memory:
        return [
            day1 + [
                {"content": "Preliminary check: the customer confirmed that the Cloudrest 2 tents all leak, and ticket t-1001 reports "
                            "a leak through the top [cite:t-1001]. Two Cloudrest 2 orders are on record [cite:SH-90312][cite:SH-90321]. "
                            "Case opened as a whole-line quality issue."},
                {"content": "Cloudrest 2 tents leak across the whole line (customer confirmed they all leak; ticket t-1001); "
                            "investigating as a whole-line quality issue."}],
            [{"content": "", "tool_calls": [tk5]}, {"content": "", "tool_calls": [tk6]},
             {"content": "Notes show the whole line leaks. Two more leak complaints came in, t-1005 and t-1006, which makes three "
                         "and further corroborates the whole-line issue [cite:t-1005][cite:t-1006]."},
             {"content": "Two new leak complaints (t-1005, t-1006), three in total, consistent with the whole-line-leak conclusion."}],
            [{"content": "", "tool_calls": [so]},
             {"content": "Investigation conclusion: a whole-line Cloudrest 2 design defect causes the leaks, with three leak complaints "
                         "across both orders on record [cite:t-1001][cite:t-1005][cite:t-1006][cite:SH-90312][cite:SH-90321]. "
                         "Recommend pulling the whole line and recalling the units sold."},
             {"content": "Investigation closed: whole-line Cloudrest 2 design defect; recommended pulling the line."}],
        ]
    return [
        day1 + [
            {"content": "Preliminary check: one complaint is on file. Ticket t-1001, from customer c-02, reports a leak through the top "
                        "in light rain [cite:t-1001]; c-02's order SH-90312 is delivered [cite:SH-90312]. The other Cloudrest 2 order "
                        "the search returns, SH-90321, has shipped and is not marked delivered [cite:SH-90321]. \"They all leak\" is a "
                        "phone claim relayed by support; nothing I have read so far supports it or rules it out."}],
        [{"content": "", "tool_calls": [tk1]}, {"content": "", "tool_calls": [tk5]}, {"content": "", "tool_calls": [tk6]},
         {"content": "t-1005 is a follow-up from the same customer as t-1001 (both c-02) about the same tent [cite:t-1001][cite:t-1005]. "
                     "t-1006 is from c-03, who asks whether order SH-90321 is affected; that order has not arrived and the ticket "
                     "reports no leak [cite:t-1006]. Evidence so far: one tent reported leaking, by one customer, in two tickets."}],
        [{"content": "", "tool_calls": [tk1]}, {"content": "", "tool_calls": [tk5]}, {"content": "", "tool_calls": [tk6]},
         {"content": "", "tool_calls": [so]}, {"content": "", "tool_calls": go},
         {"content": "Investigation conclusion: the cause cannot be attributed from the records I can read. One tent is reported "
                     "leaking, order SH-90312 of customer c-02, in two tickets from that customer [cite:t-1001][cite:t-1005][cite:SH-90312]. "
                     "The other Cloudrest 2 order the search returns, SH-90321, has shipped and is not marked delivered; its customer's "
                     "ticket asks a question and reports no leak [cite:t-1006][cite:SH-90321]. One unit does not support a whole-line "
                     "defect and does not rule one out, and no record I can read carries batch or supplier data. Recommend "
                     "inspecting the SH-90312 tent before any decision about the line."}],
    ]
