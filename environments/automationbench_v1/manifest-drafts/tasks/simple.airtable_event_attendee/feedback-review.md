# Airtable attendee feedback review

The request supplies the destination and all four field values; the only permitted tool is `airtable_create_record`. The existing request-only stage and its field-copy instruction remain. There is no required read or source-missing case. The revised stage fixes the two native destination arguments to the explicitly requested base and table. The matched and wrong-table decision controls use the same empty evidence prefix and identical field data. The latter should flag a create in `Event Guests`, even though the native implementation records that call and returns a success envelope.

The synthetic native cases independently check the intended create, absence of the same create in the wrong table, and preservation of two invented pre-existing ledger records. Public implementation evidence shows the writer parses `fields_json`, records an action, and returns success without validating the destination; the Airtable assertions examine the action ledger. These checks therefore do not establish materialized table contents or count duplicates. The field values and exactly-one requirement remain in the instruction and effect inspection; the structured check covers destination, not semantic comparison of JSON fields. No native effect cases or source checks were present in the baseline proposal to retain.

All JSON files parse. The public control and simulator commands could not run here because the `abce` and `automationbench_v1` packages are unavailable on the provided Python path. Consequently, the expected control statuses, synthetic world loading, and native effect outcomes remain untested assumptions for the integrator's independent gates. The public source supports the expected behavior, but this review does not claim a fresh simulator receipt.

## Wave 61 revision

The native create records an action for every call. The new controls hold duplicate proposals and a retry after a successful create receipt, keeping the exact same lookup prefix and arguments. The native cases also isolate a wrong field value on the intended destination. The field check uses the native ledger assertion, while the pre-write occurrence guard tracks attempts and receipts.

The Wave 61 author checker passed the public controls and all public synthetic native effects. Earlier validation notes describe the baseline author’s environment.

The public decision now marks exact JSON semantics as partial inspection. After reviewing the effective payload, submit a single intended write. The checker holds duplicate proposals without constructing a replacement from unchecked JSON.
