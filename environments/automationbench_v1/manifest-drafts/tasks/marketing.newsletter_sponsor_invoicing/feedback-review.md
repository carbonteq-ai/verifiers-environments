# marketing.newsletter_sponsor_invoicing

The status patch controls now compare a keyed Status-only update with a keyed update that also changes Amount. The native omission case updates the eligible tracker row while leaving its invoice unsent.

Coverage remains partial. The contract does not establish authoritative recipient or amount columns, Finance policy, due-date eligibility per send, or an earlier successful invoice for the particular row. It uses the explicit January 28, 2026 cutoff and retains positional update checks. All effect cases use invented simulator state. The public review checks controls and native effects.
