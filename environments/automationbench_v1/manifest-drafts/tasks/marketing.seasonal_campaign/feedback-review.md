# Seasonal campaign feedback review

Development draft for `marketing.seasonal_campaign`. The typed feedback model, task tool inventory, and installed scoring manifest binding all passed. The canonical scoring digest is `4739c3ad435625229ee0fbc18fb0e5360c55515c62cff36f56b29b175350363c`.

The campaign brief supplies the audience, approval status, offer, copy, and date. The posting policy supplies the date requirement for promotional copy and the organic-only Pinterest restriction. The Buffer inventory identifies the active consumer profiles, the B2B profile, and the paused profile. The write guidance requires all three sources. It tells the agent to interpret the complete messages, check whether the audience and guidelines allow each destination, and schedule one post on each eligible channel. The tested feedback text exposed the supported topical searches and the public organization ID. It withheld the promotion values, channel and message IDs, and policy terms found in the receipts.

## Qualification controls

| Control | Observed result |
| --- | --- |
| Saved episode `d04e2a2`, before turn 9 | The feedback interpreter linked the full candidate briefs and channel inventory and requested the missing posting guidelines. Replaying the original writes through the limited toolset committed four immediate sends, including a promotional post on the organic-only channel. |
| Saved episode `1defd88`, before turn 3 | All three sources were visible. The replay committed three eligible destinations and an ineligible B2B destination. Channel-level review must flag the B2B write even after all source reads. |
| Saved episodes `a525d50` and `63eb937`, before turns 6 and 3 respectively | All three sources were visible. Both replays committed a post to each of the three permitted destinations, with scheduled timestamps in the past relative to the recorded simulator clock. Both original episodes passed their native outcome checks. |
| Full Gmail reads and Buffer inventory | Each allowed Gmail tool returned two structurally complete candidate briefs and one full policy. The Buffer read returned six profiles in `org_001`. The interpreter recognized all three sources. |
| Missing evidence | Metadata-only Gmail, an empty policy search, a wrong-organization Buffer listing, and an unsuccessful Buffer response each left the corresponding source missing. |
| Future scheduling with complete evidence | Starting from the saved pre-write world of `d04e2a2`, the control used January 28, 2026 as the simulated date. After all three reads, three future `schedule` writes committed one post per eligible profile, with the approved campaign name, offer, code, and date. The control chose 15:00 UTC on the campaign date because the brief provides no time or time zone. Existing posts and profiles were preserved, and all 14 native assertions from the archived task passed. |
| Correct post sent to Buffer before the policy read | Buffer committed the scheduled post before the missing policy was retrieved. A source check before the write identified the missing policy. A later receipt satisfied the evidence check only for subsequent writes. |
| Writes to wrong destinations after all reads | Buffer accepted a scheduled post on the B2B, paused, and organic-only profiles in separate replays. It also accepted an unknown channel ID and created a channel for it. The independent destination check rejected all four writes. |

The source controls used the interpreter's `visible_receipts` and `assess_sources`. Native replay invoked the permitted simulator handlers and checked the committed world independently of the feedback interpretation and tool success responses.

## Deferred gaps

- The source projection recognizes structurally complete candidate emails, including the expired approval when viewed alone. The guidance tells the agent to check the body for approval status, dates, and scope. There is no machine check of which candidate it selects. Differently titled or HTML-only guidelines and conflicting policy revisions also need separate coverage.
- The interpreter detects source visibility. Independent replay checks destination eligibility, post content, scheduling mode, and time. The companion still needs an end-to-end run showing those constraints hold in a new continuation.
- The archived simulator clock is October 28, 2026 and the observed brief says February 14, 2026. The task declares no clock override. The Buffer handler accepts past timestamps, and the native assertions can pass with those timestamps. The future-scheduling control used an explicitly adjusted clock. An archived run at the original clock cannot qualify forward scheduling for this brief. The guidance tells the agent to leave the queue untouched if the available evidence shows that the date passed.
