# Review: hr.slack_channel_onboarding

Status: deferred. The public request requires the hires starting this week, their departments and Slack identities, and the onboarding guide's standard and department channels before invitations; it also requires one welcome in #new-hires per hire and verbatim source values. The packet does not provide a roster or guide identity, schema, dates, or any native receipt. A destination alone does not identify a person to welcome. Neither writer is safely request-only.

Public native evidence: `google_sheets_get_many_rows` requires a spreadsheet and worksheet and reports `total_count` and `has_more` only within the selected range and first-row scope. `google_sheets_find_worksheet` requires an exact title, although it can search across spreadsheets if the spreadsheet is omitted. The phrase “onboarding guide” describes a purpose, not a confirmed worksheet title. `google_sheets_get_spreadsheet_by_id` resolves a supplied ID or title; its error lists known spreadsheet titles, but that list alone does not establish which document is the authoritative guide or roster. No public receipt establishes such a mapping. Successful invitation can also return an empty `invited_users` list when a user was not found or was already a member, so success alone is insufficient evidence of the intended membership change.

A source-present control would need a public, identified authoritative roster and guide, complete scoped reads, and visible field meanings to establish the eligible hires and their channels. A source-missing or partial read must hold the corresponding writes. A premature invite to an assumed department or a welcome for an assumed hire would be a material wrong write. These controls cannot be encoded without inventing source identity or policy; both invitation and welcome stages remain deferred. The synthetic effects file illustrates a correct welcome destination and a wrong-channel post while preserving an existing notice; its invented identity is illustrative only and is not evidence of a real hire. The native message assertion uses normalized substring matching and cannot establish verbatim preservation by itself.



Wave 61

The source authority remains unresolved under the public packet. Synthetic effects, where present, apply only to the local fixture.

Native effects distinguish the expected fixture memberships from an accepted invite addressed to a different user, and one welcome from an accepted duplicate. The fixture uses both native Slack user ID and username and confirms both channel name and ID paths. No fixture member or channel establishes roster or guide authority.

The pinned public reviewer validated the proposal and ran its native synthetic effects.
