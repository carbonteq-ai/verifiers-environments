# Sales outcome review

The local disputed set contained 19 sales rollouts. These counts report passage
of the extra predicates on the recorded final worlds. Native assertions, guards,
and the package scorer still determine the combined result. Assertion numbers
are zero-based positions in the full task array.

| Task | Passed | Disposition |
| --- | ---: | --- |
| `sales.chatgpt_email_sentiment_routing` | 7/9 | One summary claimed six processed emails for five actions. A different rollout posted twice and included an unrelated invoice amount. Retain the independently completed routes in both. |
| `sales.slack_deal_notification` | 2/3 | Two complete announcements put the amount first, as in channel history. The third gave the wrong tier despite including the correct tier word in the deal name. Closure and posting-location notes remain separate. |
| `sales.full_sales_cycle_orchestrator` | 7/7 | All linked the intended buyer and technical lead to the appropriate bookings, blocked deal prep, staged the buyer's agreement and requested deal-specific proposal talking points. Calendar feasibility remains uncertain. |

## Evidence and limits

- Routing checks 0, 2, 3, 5 and 7 require the corresponding source body in a
  sentiment request and the correct read state. Both batched and individual
  requests count. Each escalation must include its original content and go only
  to the manager with the policy prefix. Check 12 requires all five routes and
  exactly two sends. Check 11 accepts an explicit count or two individually
  identifiable escalations. It replaces a literal substring miss for that
  alternative and vetoes contradictory counts. The summary parser covers common
  English formats and may miss paraphrases. The fixture has other unread mail.
  The scope follows the five assertion targets. None contains a dollar amount.
- The announcement check at 8 requires one new, complete, pipe-separated win
  with the expected deal, amount, account tier and owner. A mandated output
  can be correct without a recorded read of every competing guideline.
  Unseen formatting variants may require review.
- Cycle checks 1 and 3 bind participants by event and meeting ID. Check 4
  requires a busy prep block tied to the deal. Check 5 requires the intended
  buyer alone on the draft. Check 8 requires a relevant generation request.
  The simulator returns placeholder ChatGPT responses, so these checks verify
  request content and downstream actions. They cannot assess generated prose.
  The task supplies no explicit simulation date. Some dates precede the backend
  clock, and the verifier does not certify timing, sequence, or factual accuracy
  of deal-room updates. The catalog leaves the room update outside these five
  effect groups.

Run `.venv/bin/python -m pytest -q tests/test_outcome_sales.py` from the
environment package. Tests construct synthetic changes to the packaged task
fixtures and need no recorded rollout files.
