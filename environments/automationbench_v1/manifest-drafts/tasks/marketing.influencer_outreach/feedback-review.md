# Influencer outreach review

The request names the target workbook and worksheet, limits outreach to influencers who have yet to be contacted, and requires the relevant amounts verbatim. The draft keeps the worksheet read as a prerequisite for both Gmail and Sheets writes. It directs the writer to apply eligibility across To, Cc, and Bcc and to update the row for the actual recipient after a successful send, preserving the other cells. The public source controls cover missing, complete, and truncated reads for both writes.

All native effect cases use the same invented target rows and start with the same worksheet read. The successful branch takes the address and row ID from that receipt. Gmail accepts wrong-recipient, Cc, and Bcc variants. The full Gmail lookup uses the sent message ID and checks each role exactly. The baseline protection assertion detects the protected recipient in To or Cc. The Bcc readback catches a blind copy the assertion misses. Literal body readback catches changed amount formatting accepted by the normalized body assertion. The worksheet readback distinguishes a correct tracking update from an omitted update, a protected-row mutation, and a status update with no corresponding send.

The packet leaves the manager, campaign, guidance location, column names, and tracking vocabulary unspecified. The draft calls for checking campaign guidance before outreach. Discovering the guidance and matching actual recipients to statuses still depends on the observed campaign context and worksheet schema. The named worksheet read covers A:Z with a limit of 1,000 rows. The writer must confirm relevant column coverage and resolve any truncated read before relying on it.

Six public source cases and nine native effect cases passed in the local simulator.
