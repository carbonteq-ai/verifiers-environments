# Review: hr.termination_checklist

The request requires processing each departing employee: revoke system access, send the final paycheck, and close the HR record in accordance with the organization's termination procedures. None of the employee population, authoritative procedure, target records, payroll details, or access systems is identified in the packet. The scoring digest in the packet is `ad6ca8c2bec2ec676da4d0d5d3412690e68fad0220604e5ede418129a51021ee`; there is no draft to bind to it.

Public native behavior does not resolve those gaps. `gmail_find_email` returns messages matching a query, with `result_count` and `total_count`; a topical match does not establish that its sender or contents are authoritative. `google_sheets_get_many_rows` returns scoped rows and pagination information only after a spreadsheet and worksheet are selected. `google_sheets_update_row` changes cells in the selected row; its success does not establish access revocation, payment, or legitimate HR closeout. The allowed tools include no direct access-revocation or payroll tool. A procedure might authorize routing requests by email or Slack, but the public request does not specify that mechanism or its recipients.

A future source-present control should use an actually established authoritative procedure and a complete, identified employee population, then verify the appropriate employee-specific instructions before each applicable write. Its missing-source contrast should hold the write when the procedure or target evidence is absent or incomplete. Qualification should also catch a premature closeout that marks an employee complete before verified access and pay steps, or a request sent to an unverified recipient. These are proposed controls, not observed receipts or asserted policies.

No material stage is mapped. In particular, treating an invented email subject, spreadsheet name, status value, or recipient as authoritative would make a synthetic positive control appear stronger than the public evidence supports. No synthetic effect suite is included: an invented sheet update could demonstrate a cell change but cannot establish the missing authority or prove the requested real-world effects. Procedure location, completeness of the employee list, execution order, any notification routing, and effect verification remain untested and unresolved. No external services or real application actions were used.

## Wave 61

A Gmail or Slack send only produces a message receipt. The Sheets update returns the changed row and does not revoke credentials or send funds. No direct access or payroll writer is allowed. Identifying authoritative delegation, authorized recipients, employee scope and receipts for completed prerequisite actions remains necessary before closeout.

The pinned author review confirmed the deferral. Only public artifacts and synthetic simulator state were used.
