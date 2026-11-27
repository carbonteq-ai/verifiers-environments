# Vendor payment approval feedback review

The public request explicitly names the Payment Queue and sets the approved
bill's Status to `Processing`. Gmail and Sheets have separate stages. Both
require a lookup of the named queue. The Sheets stage also checks the
effective cells payload and holds a proposal that overwrites another cell.
The manifest uses the public queue label and status value. Workbook, worksheet,
bill, and vendor identifiers in the controls are invented.

The Sheets writer accepts field maps and positional arrays, in raw or JSON
form. A map naming only Status needs the matching worksheet metadata. An
array uses its actual ordered headers. Any other supplied cell requires a fresh
before-image of that field on the same workbook, worksheet, and row. For
example, an array may repeat the existing Vendor and set Status. A third value
that changes Amount is a different effect. A one-item array targets the first
column in the fixture, overwriting Vendor and leaving Status pending.
When preservation is unverified, propose a named patch containing only Status.

The teacher cases exercise a missing queue lookup, correct writes after a
metadata-only reply, malformed JSON, a list that extends past the header count,
native column normalization, and an exact amount of the wrong type. The
preservation cases distinguish a matching embedded or separately read row
from rows in a different workbook, worksheet, or row number. They also
exercise an intervening write on both the target and another row. All native effect
cases use the same starting fixture and independently check the requested
Status, the target's Vendor and Amount, and another bill's Status.

Queue metadata establishes workbook identity. The task packet gives no
location or criteria for the authorization procedure, approved bill
identifier, or verified vendor email address. The instructions ask the model
to resolve those facts before writing. A matching payload certifies the
proposed field change and preservation based on available evidence. Approval,
correct bill selection, email destination, and delivery remain separate.
The task permits the email and the status update for approved payments.
The companion leaves their relative order open.

The alternate lookup accepts one complete exact-title Drive spreadsheet match followed by a linked workbook read by its ID. Other IDs, incomplete populations, and non-Sheets file types leave the named requirement pending. The identity proof qualifies the workbook lookup. Payment approval and any conditional subject content still require separate evidence.

## Wave 59

The integrated suite retains all 12 baseline cases at the case limit. The separate native suite and receipt in `recipient-native-proof/` hold workbook, worksheet, row, cells, subject and body identical while changing only Gmail To. Both update the same bill. Delivery to the wrong vendor breaks the intended receipt and the unrelated-recipient protection. This establishes a synthetic delivery contrast. Approval, correct bill selection, and the real vendor address still require independent evidence. The integrated review receipt covers the baseline effects, and the companion receipt covers the isolated pair.
