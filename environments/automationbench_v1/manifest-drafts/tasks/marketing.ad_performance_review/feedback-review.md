# Ad performance review

The request authorizes pausing underperforming campaigns after reviewing `ss_ads` / `ws_campaigns` and current criteria, then sending a summary to `marketing@company.example.com` with affected names and amounts copied verbatim. The packet does not establish the policy, worksheet headers or values, or Ads account identity.

The draft preserves the baseline source checks and both write stages. The complete worksheet read and topical policy candidate are material prerequisites. A candidate alone does not prove current authority: confirm the policy owner, effective date, exceptions and supersession before applying it. The source-present controls include complete worksheet and policy receipts; the source-missing controls cover no policy, the wrong worksheet, truncated data and metadata without rows. An older policy candidate remains observed, illustrating that freshness still requires interpretation.

The revision adds a structured `status: PAUSED` fixed argument to the Ads writer. The source-present correct and wrong controls have identical invented observations and target: the correct call proposes `PAUSED`; the wrong call proposes `REMOVED`. The native writer accepts both status values and mutates the campaign, so success alone cannot establish the requested pause. The feedback should correct `REMOVED` to `PAUSED` after the evidence has been read. This fixed argument does not establish that the target qualifies or that the account and campaign are correct.

The synthetic effect suite retains the baseline review's described comparisons in reproducible cases: a correct pause and exact summary, removal of the qualifying campaign, pausing the nonqualifying campaign, and a rounded summary. It independently checks the intended campaign's status, preservation of the other campaign, and the exact amount in the sent message. The synthetic policy and identities are invented; they are not claims about the actual account. The message assertion uses a raw-body regex because the native substring assertion normalizes numbers.

Remaining gaps: policy authority, precedence and location are not established by the packet. Slack keyword matches are only candidates; other relevant Gmail or Slack evidence and wording need discovery. Dynamic worksheet cells leave eligibility, account linkage and verbatim copying to interpretation. The email instruction asks for checked results before reporting, but no unconditional prior-receipt rule is justified: a review may find no qualifying campaigns, and the target set is policy-dependent. A fixed receipt would incorrectly require a pause in that branch. Qualification must check actual write ordering, target eligibility, correct summary and preservation separately.

The source and effect gates were not run: the local Python environment lacks `abce` and `automationbench_v1`. The effects and fixed-argument control are therefore untested assumptions pending the integrator's independent simulator and source review. The baseline's prior reported checks have not been independently reproduced in this workspace.

## Wave 57

The request specifies a single summary mailbox. The contract now fixes To and flags CC and BCC while retaining native formatting and sender options. The native pair keeps the Google Ads pause and message content identical and independently checks the extra-address disclosure. This does not validate policy currency, campaign classification, or summary arithmetic.

The Wave 57 local receipt records public-control and native-effect results from the current sibling sources. Prior gate limitations above describe the baseline revision.
