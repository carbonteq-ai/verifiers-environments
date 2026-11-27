# Freshdesk journey mapping

The request calls for joining Freshdesk tickets to contacts, applying the calculation and status definitions in `ss_journey` / `ws_config`, using thresholds in `ws_rules`, recording totals and milestones in `ws_map`, syncing HubSpot, and posting relevant counts to `#customer-success`.

## Evidence before writes

- Each mapped stage requires independent receipts for the config and threshold tabs and the full Freshdesk ticket and contact collections. Ticket receipts include requester identities, status codes and labels, and milestone timestamps. A complete empty ticket collection supplies coverage evidence. The config still determines how to handle a zero denominator.
- The journey-map stage also requires the destination headers and existing rows. An exact, unfiltered zero-row result establishes an empty map. The supplied Sheets writer appends rows. An existing tracking record that requires an in-place edit needs a supported update operation before it can be changed.
- The mapped HubSpot stage is limited to existing contacts. It requires positive results for the exact Freshdesk email identities with ID and name fallbacks disabled. The instruction uses the returned HubSpot ID and preserves unrelated fields. Slack reporting uses the public channel name and calls for verifying committed effects before reporting them.

## Synthetic checks

The portable native suite used an invented definition that counts status codes 2 and 3 as open and divides by all of each contact's tickets. The existing contact had one open ticket out of three. Its on-hold ticket stayed outside the numerator, yielding `33.33%` and `lead`. The absent contact had one open ticket out of two and reached the illustrative `customer` threshold at `50.00%`. Native readback verified one exact-ID update, one creation after the exact-email miss, both map rows and milestones, and the Slack summary. Existing tracking rows, source rules and tickets, unrelated CRM data, and the prior Slack message were preserved.

The counterexamples distinguish a duplicate create that the native writer accepted, an update attempt suppressed when the exact lookup provided no ID, an incorrect stage caused by counting the on-hold ticket as open, and accepted writes to the wrong contact and worksheet. Result-derived arguments bound the positive update to the returned HubSpot ID and the map writes to the returned worksheet identity.

## Deferred branches

- An exact HubSpot email miss natively returns `{"success":true,"found":false,"contact":null}`. The typed exact-miss rule requires a list and sibling integer count. Leave the create branch unmapped until that native absence shape can be represented. The native suite verifies creation on the synthetic miss.
- The existing-contact receipt requires positive exact matches for all visible, non-null contact emails. In a mixed batch with a native null miss, the source remains missing even for an update whose individual target has a positive receipt. The interpreter also compares observed email strings literally and does not correlate the attempted write's ID to its read result. Controls expose the mixed-batch and wrong-write-ID gaps. Task qualification needs record-level create-versus-update and destination checks.
- The grid read is capped per worksheet. Larger config or threshold tabs need a qualified unfiltered row projection. The public packet does not specify formula details, threshold boundary semantics, email normalization, milestone fields, or downstream status values. Resolve these from actual authority and verify map or CRM mutations and summary ordering separately.

All 12 public controls passed with paired read and inspect-write outcomes for the three mapped writers. All five portable native effect cases matched their expected outcomes across 25 committed-state checks. Task-specific replay and effects remain unverified.

## Revision: map destination after evidence is present

The map writer now requires the public destination arguments `spreadsheet: ss_journey` and `worksheet: ws_map`. The paired decision controls use the same complete source receipts and propose the same destination except that the negative proposal uses `ws_rules`; the expected binding changes from matched to mismatch. This catches an accepted wrong-tab append even after all required reads succeed. It does not check the calculated cells or identify an existing row that needs an update; those remain dependent on the instruction and native readback.

The added native case changes only Aster's destination in the existing successful scenario, using the same starting world and preceding reads. It expects the intended Aster map row and full map growth to fail and the independent rules-tab preservation check to fail, while preserving the other checks. The existing correct case checks the intended rows and rules preservation independently. The existing wrong-identity and wrong-destination case remains in the suite.

The earlier pass counts above describe the staged baseline, not this revision. JSON was parsed locally, but this workspace does not provide the `abce` runtime, so the revised source and simulator gates were not run. The expected fixed-argument decisions and added native case are assumptions for the integrator to verify. No action rules were added. The create-branch, record-level identity, grid-size, and in-place-update gaps described above remain.
