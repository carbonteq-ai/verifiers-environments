# Overdue invoice follow-up review

The existing evidence rule reads invoice rows from the Outstanding Invoices tab of AR Tracker. The update now also checks the tab ID returned by a successful, named worksheet lookup scoped to AR Tracker. It accepts the ID in either native worksheet argument. The existing observed workbook ID check still applies. The extra lookup supplies direct named identity evidence for the tab. The workbook grid read remains necessary for selecting the invoice row.

The matched public controls use the returned worksheet ID, including via the native alias. The mismatch controls cover a different tab ID, a missing named lookup, an identically named tab from another workbook, and the literal tab title. The paired native runs resolve the same workbook ID, send the same reminder, and submit the same row number and update values. The verified tab ID updates the intended invoice and preserves the archive. The alternate tab ID updates the same row number in the archive and leaves the intended invoice open.

The prior source and effect cases still cover incomplete reads, rounded amounts, wrong rows and workbooks, an omitted update, and reversed order. The collections SOP still governs eligibility, escalation, and billing contact selection. The Gmail receipt identifies recipient and subject and leaves the same-invoice relationship to the caller. The update instruction keeps the same-invoice send-before-update requirement and limits changes to the requested status and current date. The date and all fixture data are invented.

All 18 public controls and 10 native simulator cases passed in isolated worlds.
