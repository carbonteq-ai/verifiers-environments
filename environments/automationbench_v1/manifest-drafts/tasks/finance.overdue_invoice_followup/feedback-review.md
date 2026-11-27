# Overdue invoice follow-up review

The task names AR Tracker. The row update now binds to the workbook ID returned by a successful lookup of that name. It accepts the verified ID in either native workbook argument. The matched and mismatched public controls differ only in the proposed workbook ID. The paired simulator runs send the same reminder and use the same worksheet title and row number. The resolved ID updates the intended invoice and preserves both protected rows. The other ID updates a row in the other workbook and leaves the intended invoice open.

The existing source and effect cases remain, including incomplete tracker or policy reads, rounded amounts, wrong rows, omitted updates, and reversed order. The named identity rule asks for the verified ID even when the simulator would accept the literal workbook title. The source controls record that distinction. The ID establishes the workbook. Worksheet and row selection still depend on the invoice evidence.

The collections SOP is prose. Eligibility, escalation, and billing contact selection remain instructions. The Gmail result identifies the recipient and subject, which cannot prove that the acknowledged send covered the same invoice or that it was a customer reminder. The update instruction retains the send-before-update requirement, and the reverse-order simulator case shows why final state alone cannot establish it. The patch contract requires every intended change to be a static value. A rule for status alone would flag a valid Last Contact update, so the status, dynamic date, and preservation of other values stay together in the instruction. The test date is an invented fixture value.

All 13 public controls and eight native simulator cases passed using invented data in isolated simulator worlds.
