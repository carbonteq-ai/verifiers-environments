# Marketing outcome review

The paired comparison contained 18 disputed marketing rollouts across four tasks.
These are conditional checks on the existing groups in `outcomes/marketing.json`.
Numbers below are zero-based indices in the full assertions array. A failed
delivery leaves other recipients and independent sheet decisions eligible.
The final-world rules do not require matching a particular lookup sequence.

| Task | Disputed rollouts | Disposition of the extra checks |
| --- | ---: | --- |
| `blog_refresh_queue` | 13 | All 13 audit reports pass index 15. Twelve state the total explicitly. One gives a complete consecutive numbered list, which communicates the count. The policy asks for a count without prescribing a label or a separate field. |
| `event_sponsorship_screen` | 3 | All three reports pass index 12, with six correct event-cost pairs and the correct approved total in each. The 57 sheet decisions match including uppercase status variants. One report also names events clearly marked on hold. Those events received a decision, and the report keeps them separate from approved spending. Rejected names remain disallowed. |
| `influencer_outreach` | 1 | Three recipient groups pass. The repeat outreach at index 3 discusses improved terms but omits the creator's audience size and the product in its body. The campaign instructions apply to every outreach. Indices 0, 1 and 8 retain credit. |
| `google_ads_pause_low_ctr` | 1 | All four targeted campaigns pass indices 0, 1, 5 and 9. Three pauses preceded the leadership lookup, but all four eligible original IDs were paused in the right account. The lookup order carries no independent outcome credit. |

## Scope and limits

The email conditions require a new sent message to the intended recipient alone.
They use the plain-text body. The audit checks the cycle, titles and count.
It does not validate incidental methodology descriptions. Two rollouts cite
a superseded staleness cutoff in a notification despite selecting the right
posts. The finance matcher handles adjacent names and amounts in either order,
including thousands separators. It can miss distant references and multi-line
tables. The outreach matcher checks recipient-specific follower counts, product,
campaign code, updated terms for repeat outreach and the corresponding tracker
row. It cannot establish intent or detect all negated statements. The ad check
binds identity to the initial account and campaign. Native guards remain
responsible for extra pauses and other out-of-scope changes.

The counts above refer to the additional conditions replayed on saved worlds.
No rollout IDs or recorded messages are needed in the implementation or tests.
From the environment package run
`.venv/bin/python -m pytest -q tests/test_outcome_marketing.py` for synthetic
equivalents, swapped costs, conflicting totals, recipient and identity tests.
