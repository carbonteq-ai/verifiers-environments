# Campaign enrollment feedback review

The request names the Q1 Product Launch Webinar in Salesforce and asks for contacts at director level and above who meet the campaign's eligibility and compliance requirements. The enrollment tool checks that the campaign and contact exist and rejects duplicate memberships. Eligibility and compliance therefore have to be evaluated before choosing a contact ID.

The draft binds the campaign read to the ID and name in the request and the candidate scan to an unfiltered Salesforce contact read whose returned population matches its total. The public contact response exposes fields such as `Title`, `SeniorityLevel`, and `EmailOptOut` when present. The write instruction tells the agent to determine seniority and verify every applicable rule for each proposed contact. Existing campaign memberships keep their current status.

The packet gives no authoritative workbook identity, tab title, rule columns, or campaign-specific eligibility values. The Drive projections identify topical spreadsheet candidates by title and MIME type. Each workbook preview is bound to a discovered ID through the actual `spreadsheet` argument and the returned workbook's ID. A topical match is a lead. The agent must confirm applicability and inspect the relevant rows, including through `google_sheets_get_many_rows` where the preview is incomplete.

## Source controls

- With the target campaign, full contact population, and an ID-linked preview of the discovered workbook, all four declared sources are observed before the enrollment call.
- Without Drive discovery, campaign and contacts are observed, spreadsheet discovery is missing, and the linked preview is blocked.
- A preview of a different workbook leaves the linked source missing even when its response looks like a valid spreadsheet.
- A first-match contact search leaves the population missing even when all other sources are observed.

These four cases use native response shapes and were checked against the feedback matcher with the visible tool schemas. The positive case establishes source readiness at the draft's declared scope.

## Native effect and preservation controls

The synthetic worksheet used a contact's director-level-or-higher title and an explicit Salesforce email opt-out value of false. This is a synthetic policy for exercising the decision, independent of the evaluation task's policy. In a fresh synthetic world, the native tools returned the rules and existing membership, created one qualifying new membership, and returned it in a subsequent Salesforce campaign-member query. The manager, opted-out VP, and director with unknown opt-out stayed out of the target campaign. The existing member's `Responded` status, the other campaign's membership, and all contact records were preserved. A duplicate enrollment attempt returned an error and preserved membership state.

In a separate copy of the synthetic world, calling the write tool prematurely with the opted-out VP succeeded. Qualification should catch this write even if the campaign and contact IDs are valid.

## Deferred qualification

The typed contract covers discovery and observation. The workbook title and tab preview do not establish the authority of a policy, and the native Sheets row response omits its workbook and worksheet IDs. Typed verification of an applicable rule set needs an authoritative identity plus a projection that binds row reads to the discovered workbook and tab. Enforcement of seniority and rule predicates for the exact contact in the current write, full worksheet coverage, and evaluation-task effects remain deferred. The public packet and synthetic tests establish the scope of this draft.
