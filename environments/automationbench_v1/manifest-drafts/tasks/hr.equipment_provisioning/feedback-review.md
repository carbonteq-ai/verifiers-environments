# HR equipment provisioning feedback review

This reserved-task draft uses the packet request, advertised tool names, native handler signatures and output shapes. The packet supplies the scoring digest as an opaque binding. The synthetic examples below use invented people, equipment, project, and destination.

The task requires one Jira issue for each person starting next week, including the laptop model and all peripherals the current guidelines require. IT also needs the full equipment list. The draft requires provisioning and onboarding evidence for both writes, plus a unique Jira project result for issue creation. The Gmail searches surface candidates. Confirm the relevant source and any referenced records before applying the guidelines. The `IT` Jira lookup is a starting search based on the request. Verify the returned project against the routing evidence before using it.

## Synthetic controls

- **Source present.** Return full Gmail bodies from the two topical searches. An invented onboarding note confirms Ada Example and Ren Example start next week. An invented current policy supplies each person's equipment and directs the agent to the synthetic setup project and an IT email address. The Jira lookup returns the setup project. Verify that separate persisted issues have the confirmed models and peripherals, and that one delivered email to the confirmed IT address contains both setups. In an alternative control, the policy directs delivery to a Slack channel and one persisted message there contains both setups.
- **Source missing.** Return a policy search hit in metadata format with only a subject and snippet, or return an empty onboarding search. The corresponding candidate source is absent. In a separate control, return an ambiguous Jira search and confirm that ticket evidence is absent even with both Gmail bodies present. The IT delivery stage depends on its own verified destination and complete list.
- **Wrong effect.** After all reads, persist a Jira issue with a different model or an omitted peripheral and deliver a list missing one confirmed starter. Deliver the full list to an unrelated email address or Slack channel in separate controls. Verify the committed issue fields, message body, and destination independently of the successful receipts. Include an unrelated historical provisioning email to exercise the semantic review. A full body can satisfy the projection while leaving the current policy unresolved.
- **Premature write.** Make a conforming issue before the policy or roster is visible, then read the sources. Later reads cannot establish evidence for the earlier write. An early IT message that guesses the destination also fails the semantic control even if its equipment happens to match.

## Deferred

The packet does not identify source records or schemas for the roster, current policy, Jira routing and issue type, or the IT address or Slack channel. The contract therefore projects plain-text email candidates for the two public topical queries. It cannot determine authoritativeness, a message's temporal scope, whether the population is complete, or textual mappings from people to equipment and from routing guidance to a write target. A topical result alone supports discovery only. Gmail lookup by message ID, HTML-only bodies, alternative Gmail queries, and spreadsheet-backed evidence remain outside these projections. Sheets lookups need observed workbook and tab identities and a row schema. A `get_many_rows` result exposes rows and paging but does not echo the workbook and tab. The advertised Slack tool sends messages and the task offers no Slack channel discovery read. The draft leaves the delivery choice to a source-confirmed destination.

Typed schema and advertised-tool validation passed. The synthetic native-handler checks passed for source-present, source-missing, and wrong-effect cases. The ordering control used a synthetic write before the reads. The draft stays in the review queue pending source identity and independent effect qualification.

## Public catalog controls

The existing public draft retains separate guidance and roster reads and verifies the Jira project candidate. The synthetic controls cover missing sources and an ambiguous project. Native effect cases exercise the invented ticket scenario. These examples use the public packet and fictional data.
