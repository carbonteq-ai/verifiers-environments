# finance.qb_void_stale_invoices

Verify the current void or write-off procedure and applicable team updates before changing an invoice. After a successful void, notify the verified sales rep using the affected names and source values verbatim, and post the actual batch outcome in #billing.

The synthetic effects independently check the targeted void, the protected invoice balance, the rep recipient and message, and the Slack destination and content. One case posts the same success notices without a void. Another sends the summary to the wrong channel. The reverse-order case produces the same final state as the intended sequence, so ordering and the link from a notice to the same invoice’s successful result remain obligations for semantic review. The public controls show invoice-source readiness only. They lack typed correlation for the successful void, current eligibility rules and rep identity.
