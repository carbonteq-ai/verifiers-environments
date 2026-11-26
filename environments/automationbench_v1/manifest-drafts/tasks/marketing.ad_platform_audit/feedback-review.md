# Google Ads platform audit

The public request calls for an account-wide review on January 27, 2026, with pauses for CTR strictly below 1% and a separate decision about removing `Holiday 2024` under current Paid Media policy. The summary goes to `paid-media-ops@company.example.com` with affected campaign names, verbatim source values, and calculated metrics rounded to two decimal places.

## Evidence before writes

- The typed draft requires a campaign inventory and a candidate policy email before either write. The inventory projects campaign IDs, names, and current statuses from an all-campaigns response and checks the returned row count. A successful lookup of one campaign cannot establish the population.
- The policy receipt captures sender, subject, date, and the plain-text body of a topical Gmail message. The write instruction calls for confirming the policy in effect on the audit date, including any exception or retention hold. The campaign instruction calls for verifying the account, exact campaign ID, and CTR inputs and units.
- The native status tool implements a deletion as `REMOVED`. `Holiday 2024` should be preserved under an applicable hold and removed by exact ID when policy permits. Other campaigns qualify for `PAUSED` based on the CTR rule and policy. The summary is an email of actual outcomes, with any held or unresolved item identified. It distinguishes observed data from metrics calculated for the summary.

## Synthetic controls

Seven source controls use read responses from the native simulator. Positive paths combine a complete inventory with a topical Gmail search or a full message read by ID. Negative paths use an individual campaign response, no policy read, unrelated mail, or policy headers alone. The alternate-account control also observes both typed receipts. This exposes the gap between observing an inventory and establishing that the inventory belongs to the authorized account.

Native writes were exercised on isolated copies of a synthetic world with two same-name holiday campaigns in different accounts. Under the invented current retention policy, the valid pause path changed only the two qualifying campaigns to `PAUSED` and preserved the campaign at 1%, both holiday records, and all other fields. Under an alternate synthetic policy allowing removal, the exact primary-account holiday campaign became `REMOVED` and the same-name campaign in the other account was preserved. A mismatched account and ID was rejected without mutation.

The tool also removed the held holiday campaign from the intended account, removed the same-name campaign from the other account when given that account’s ID, and paused the campaign at exactly 1%. All three violate the corresponding synthetic scenario. Gmail stored both an accurate summary with quoted source CTR `0.876543%` and calculated CTR `0.99%`, and a variant that incorrectly rounded the source CTR to `0.88%`. These outcomes show why qualification must inspect state and the sent body.

## Qualification gaps

- The packet establishes no Ads account ID. The all-campaigns response omits the account ID on each row. Its optional account argument can scope the response once the intended account is known. A by-ID lookup can verify membership for a known account, while account selection and exact target correlation remain conditions for qualification. The typed source also leaves empty-inventory handling unresolved.
- Native campaigns can expose CTR directly or expose clicks and impressions for calculation. The typed inventory preserves identity and status but cannot express either metric shape conditionally. Qualification still needs metric availability, a nonzero denominator where used, units and coverage, and a strict comparison before rounding values for display unless the confirmed policy specifies a different calculation.
- The packet establishes no sender address, exact policy title, policy contents, or communications channel. The draft demonstrates a topical plain-text Gmail route, which can observe an outdated or unauthorized policy. Slack, HTML-only email, and differently worded policy evidence need validated projections. Qualification must check the author, effective date, and superseding policy and establish the applicable branch for each write.
- The typed evidence stage cannot compare the status or account in the write to the observed targets or verify that the email followed the status mutations. Qualification must check the actual changes, preservation of unrelated campaigns, the email recipient and body, and the evidence and write order.

The draft matches the public packet identity and digest and passed tool validation in the pinned environment. The seven receipt controls passed a local projection check, and all native write assertions ran in the synthetic world. Task-specific effects and qualification remain unverified.
