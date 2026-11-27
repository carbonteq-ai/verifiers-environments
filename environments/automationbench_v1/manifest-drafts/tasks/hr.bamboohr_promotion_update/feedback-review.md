# BambooHR promotion feedback review

Each promotion needs current-cycle approval, an exact employee ID and work address, and the approved title and salary. The public packet names the announcement channel and services. The cycle workbook and worksheet remain unspecified, and the exposed Sheets reads require a workbook reference.

Two invented same-title workbooks had different approved titles and salaries for the same synthetic employee. The native Sheets read resolved the title to one workbook and returned its ID. An exact read of the other workbook returned a conflicting row. The public evidence supplies no basis for choosing the current-cycle authority.

The only approved BambooHR action, `bamboohr_update_employee`, accepts `employeeId` and `jobTitle`. Its public signature has no salary argument or general field map. A native synthetic call that included `salary` was rejected without changing simulator state. The simulator stores recorded BambooHR actions, and the offered tools have no employee readback.

## Native synthetic effects

- With an explicit synthetic cycle source, the supported case bound the employee ID and title to a Sheets result and recorded the title action. It sent a congratulations message to the row's recipient and announced the title in `#celebrations`. Both messages preserved the exact title and made no claim about compensation. Existing records, source cells, and the held employee were preserved.
- The negative case tested unsupported salary and then made separate accepted writes on the held employee. The effect suite detected the missing expected title action, the wrong employee update, and both incorrect notifications. Independent readback checked literal title and message equality and the actual action parameters.

## Deferred qualification

A source profile needs the approved cycle workbook and worksheet or a public selector that distinguishes them. Full write qualification also needs a supported compensation operation and an observable committed outcome. The synthetic effects exercise the supported title and message operations. The verified unsupported salary call keeps the full promotion out of qualification.


## Wave 60 review

A title-only announcement can be truthful when the title update is verified and the announcement makes no compensation or full-completion claim. The synthetic supported-title case remains valid on its explicit approved fixture input. Full completion requires a supported compensation operation and readback.
