# Review of support.zoho_vendor_tickets

The source is a complete ticket listing. The log must target ss_vendors/ws_log and contain a populated append payload. The controls pair a missing read with a complete receipt and vary the worksheet or blank payload while holding that receipt constant. The synthetic simulator accepts a blank append and a populated append to the wrong tab. The expected log row, preservation of the protected vendor row and absence of contamination on the vendor tab are independent assertions.

Vendor matching, verified absence, SLA interpretation, escalation, comments, recipients, actual outcomes and verbatim source values remain unresolved. The ticket receipt exposes an account ID and subject, while the packet leaves the vendor match key and log schema open. The declared log stage reports partial evidence. Escalation, comments and email have no qualified stage.

All fixture records are synthetic.
