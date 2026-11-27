The request directly identifies opportunity 006004 and the desired close date. The allowed writer accepts `id` and `close_date`, and also accepts unrelated update fields. Its implementation returns `success` and the displayed opportunity after an update, or an error when the ID is missing; it does not require a read. The request-only stage therefore fixes both requested arguments and directs preservation of other fields. There is no source-present/missing pair because no read tool is allowed or needed to supply these values.

The positive decision control proposes the requested ID and date. With the same empty evidence history, the negative controls propose an accepted wrong date or another opportunity ID; the fixed-argument decision should catch both before the write. Synthetic effects independently check the target date, target stage and amount, and another record's date. The extra-stage counterexample shows that the native tool accepts a correct date accompanied by an unauthorized field change; preservation of fields beyond the fixed arguments remains dependent on the instruction and effect inspection, not a structured argument constraint.

The native implementation also permits `opportunity_id` as a fallback alias. The structured rule requires the canonical `id` argument, so an otherwise equivalent alias-only call is held for correction. The packet contains no initial state or read tool, so the synthetic records and their prior values are invented; the actual record's existence, name and prior date cannot be verified from public evidence. No claim is made about private scoring outcomes.

## Wave 61

A separate amount-only mutation reaches the requested date while losing the previous amount. The argument allowlist now catches that mutation, including zero. The simulator also exercises the fallback opportunity ID. The fixed-argument contract still needs the canonical ID for verification, as in the baseline.

The pinned public control gate passed. The synthetic native effects passed. Only public artifacts and synthetic simulator state were used.
