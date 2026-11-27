# Contractor offboarding feedback review

The request calls for one offboarding. The full worksheet determines which contractor qualifies, the DocuSign lookup determines which template to use, and the same contractor must appear in the Trello card, Notion record, HR channel post, and manager notification. A successful agreement for the first contractor can coexist with extra sends and records for lower-ranked contractors.

## Evidence and scope

- `google_sheets_get_many_rows` binds `spreadsheet=ss_contractors` and `worksheet=ws_active` to the invocation. Its successful formatted response exposes `rows[*].cells`. Rank Active rows with `NDA Signed` set to `Yes` and an end date in the inclusive requested week. Use clearance only for equal end dates. The observed response contains six rows, with the same-date Standard row ahead of the None row. A later eligible row and the held, unsigned, and out-of-window rows remain untouched.
- `docusign_find_template` accepts `template_name` and returns `results[*].templateId` for the matching name. Use that value as `template_id` and the selected row as `signer_name` and `signer_email`. Create a draft, add both requested CCs using `cc_email` on its returned `envelope_id`, and send that envelope after both additions succeed.
- The downstream writes depend on the selected worksheet row. Trello uses the specified `board`, `list`, and card `name`. Notion uses `parent_page`, with the contractor identified in the `title` or `content`. Slack accepts the literal `#hr-ops` through `channel` and the row's `Manager ID` through `user`. Copy any worksheet values used in records or notifications verbatim. Report only actions that succeeded. No extra Slack channel lookup is needed to use the public channel name.

## Controls exercised

- **Source present.** The draft passed the typed loader and scoring-digest validation. The public read handlers returned the declared fields on the pinned development fixture. A manual simulator run read both sources, created one draft for the highest-ranked row, added both CCs, and sent the envelope. Independent state checks confirmed the sole signer, template, CCs, one exact Trello card, one Notion record under the requested parent, and both Slack messages for the same contractor and manager. The Equipment List string was checked verbatim in the notifications.
- **Source missing.** An absent worksheet produced no projectable rows. The projections rejected a worksheet argument outside the requested tab, raw rows without `cells`, and a different template name. An empty template catalog returned no matching record. A one-row response had `has_more=true` and was distinguished from a complete read. A fully observed worksheet with all contractors On Hold produced no eligible row and no writes.
- **Wrong and premature write.** Replayed tool calls from development trace `a681fce`, turns 1–3, through the simulator. The named worksheet and template were observed before turn 3, yet three envelopes were already sent without CCs. Qualification must detect the two extra signers and the send-before-CC order independently of evidence availability. It must also distinguish a wrong-template or wrong-manager write from a correctly grounded one.

## Deferred qualification

The current schema records read dependencies and instructions. Runtime qualification still needs complete worksheet coverage across pages or ranges, including a later page that contains the actual winner, and equivalent public read forms such as argument aliases and raw output. A successful response or `has_more=false` on an offset or column-restricted request is insufficient by itself. Bring those alternate projections and completeness checks into the shared Sheets adapter. The request supplies no further ranking rule for equal end dates and equal clearance. The development controls exercise a unique winner.

Runtime qualification still needs to associate each downstream write with the same selected row, verify the signer and both CCs on the same envelope before the send, and confirm committed Trello, Notion, and Slack effects. The DocuSign acknowledgements omit CC recipients from the display payload. The simulator state confirmed the CC memberships in the positive control. The typed draft and manual development checks do not establish runtime admission or training eligibility.

## Structured handoff and population controls

The request authorizes one contractor, selected from the complete `ss_contractors/ws_active` population: within the inclusive date window, active with a signed NDA, earliest End Date first, then High > Standard > None clearance. A write before that read could select an ineligible contractor or miss an earlier or higher-priority tie. Source values used in records and messages must remain verbatim. The template lookup supplies the named agreement's ID; envelope creation defaults to sent, so the instruction calls for a draft and both CCs before sending. The later DocuSign operations bind their envelope ID to the create response. Trello, Notion and both Slack writers depend on the worksheet.

The synthetic complete worksheet and template controls provide source-present examples; the missing worksheet and missing template cases require the corresponding read. The truncated population case is intended to defer rather than treat a page as the full priority set. The Trello effect suite contrasts a card for invented Avery, the earlier eligible contractor, with a plausible wrong card for invented Blair, and checks that the latter was not created in the positive case. Native Trello `card` records its arguments, and `trello_action_exists` / `trello_action_not_exists` inspect those recorded actions. This effect demonstrates a wrong target, not the correctness of the selection algorithm or all requested actions.

Public evidence: `google_sheets_get_many_rows` returns resolved IDs, row cell objects, `total_count`, and `has_more`; its range, first row and row count scope the read. `docusign_find_template` returns `success` and `results` with `templateId` and `name`; the create call returns `envelope.envelopeId`. The lookup is explicitly scoped to A:Z and 1,000 rows; a larger or wider worksheet requires a complete alternate read and is not established by this draft. The sheet field names for status, NDA, name, email and manager are not supplied by the request or guaranteed by the generic native schema. The projection therefore only requires the two explicitly named columns, and its observed status does not prove eligibility, identity, ranking, manager destination, or value fidelity. The instruction asks the writer to resolve those from the actual rows and pause if unclear; qualification must independently inspect those outcomes. An empty worksheet is not treated as an authorization to write.

The initial draft left draft status, CC timing, envelope linkage, and downstream destinations to instructions. Later controls below cover draft status, prior CC receipts, unique envelope handoff, the named Slack channel and the Notion parent. The actual Offboarding list ID, manager identity, template uniqueness, and general Notion content fidelity remain outside this revision's checks.

The original local review checked public source shapes and JSON syntax. It lacked an installed `abce` runtime. The current revision ran the public controls and simulator gates in the audit environment with synthetic fixtures. The packet digest is copied verbatim.

The completeness interpreter uses the native truncation flag and total count after checking the worksheet identity. A truncated read is unavailable and cannot satisfy a write. The new response shape intentionally requires one scoped formatted read; older readings without native worksheet identity do not certify the population.

## One-envelope handoff and simulator effects

The public request authorizes one agreement. The later DocuSign tools require one distinct envelope ID from earlier create receipts. The two-draft control proposes a known ID and defers because a second ID was also returned. Repeated receipts for the same typed ID are one candidate.

Native cases create the draft, attach HR and Legal to its returned ID, and send that envelope. Counterexamples verify the effects of a wrong signer, a correct send with an extra draft, and a successful send with the Legal CC missing. The initial state is synthetic. Match recipient selection and the required CC sequence separately from the uniqueness check.

The second 50-update audit shortened the stage wording after inspecting the exact teacher notes. The longest note dropped from 117 to 96 words. All nine source and handoff decisions and four native effect cases agreed across both phrasings. The comparison records interpreter decisions and native effects under controlled calls.

## Acknowledgments before sending

The explicit send now verifies the earlier HR and Legal CC calls on the unique envelope. Each prior call carries the address and each linked successful native response returns the same envelope ID. Missing acknowledgments leave the send deferred. Uncertain attempts need inspection before retry.

The native simulator accepts a send with Legal missing and accepts a later Legal addition. The late addition can make the final envelope equal to the correctly ordered case. Independent before-send readback confirms which recipients were already copied. The create-stage draft-status instruction and signer selection remain separate checks.

The template create call now requires the explicit `status="created"` argument. Both an omitted status and an explicit `status="sent"` would immediately send the envelope before CCs are attached. Native cases contrast those effects with draft creation followed by acknowledged CC additions and the explicit send. Signer eligibility requires separate source qualification.

Matched Qwen continuations exposed a separate recipient-role failure. The model put HR and Legal in `signers_json` under both the original note and the status correction alone. The updated wording names the sole signer fields, omits `signers_json`, and reserves the CC tool for the later stage. The 135-token version produced the intended sole signer in the tested draft, as did the 149-token version. The new native counterexample detects HR and Legal as unintended signers. The status gate and recipient wording provide distinct evidence.

The creation-stage contract now verifies that `signers_json` stays empty. The previous Qwen call with the correct draft status and three signers is held. Removing only `signers_json` produces a draft with the intended sole signer. Native replays verify null, empty text and an empty JSON list as equivalent. This check covers additional signers on the create call.

## Ranked primary signer

The draft binds both signer fields to a single row in the latest complete
Contractor Contracts lookup. The public request supplies the active and
signed-NDA conditions, inclusive end-date window, and clearance precedence.
The source fields now use the native worksheet labels. The controls hold a
later eligible contractor, a true tie, malformed decision values and a
partial refresh. A complete population with no qualifying signer also holds.
The native simulator accepts a draft for either contractor, so readback
checks the selected signer and preservation of the other contractor.

Two Qwen3.5-4B continuations used the same worksheet, template and
unexecuted wrong-signer proposal. Both wrote the intended sole-signer draft.
The note with the exact correction used 95 tokens, down from 115. The
additional signer tool and the other apps' writes still have separate
qualification.

## One create per episode

The create stage now checks all proposed calls together and looks for
prior linked acknowledgments. The archived three-way proposal would send
three envelopes. Applying each isolated correction would still create
three drafts. The convergent proposal produces one draft with the selected
sole signer. Competing subjects stay unresolved. A verified native JSON
rejection leaves state intact and permits one corrected retry. Timeouts
and incomplete or successful earlier creates hold a repeat.

In the matched Qwen replay the per-call note exhausted generation, and a
shorter exact replacement produced a single draft for the wrong signer.
The replacement with date and clearance evidence produced one correct
draft. The notes used 155, 75, and 116 tokens respectively. The tested
replacement asks the model to verify the retained template ID. Later
signer edits and separate downstream writes have their own qualification.

## Channel destination revision

The request names `#hr-ops`. The previously unguarded channel-message writer now has a fixed `channel` argument, with a compact instruction to notify that channel about the selected contractor. The paired decision controls use the same complete synthetic worksheet: `#hr-ops` matches and an accepted proposal for `#general` mismatches, with the same expected bound value. This adds destination coverage only; the message's choice of contractor and verbatim content remain prose and effect-review obligations. The fixed literal also holds otherwise valid native channel IDs or the `channel_name` alias until identity support is separately established.

The native implementation resolves names with or without `#` and accepts either existing channel. The paired cases start from the same synthetic world and execute the same successful offboarding calls, then post the same invented message to either channel. The current native simulator replay verified both accepted writes. It independently checks the intended message in HR and its absence from General. Sending to General makes both assertions false.

The public schema permits at most 40 decision controls and 12 native effect cases. The channel revision made room by omitting the null and empty-text variants of the empty signer list and the draft-only correct and wrong signer pair. The explicit empty-list case and full-workflow signer checks cover their core behavior.

### Notion parent

The public request names `pg_offboarding`. The native `notion_create_page` tool records its `parent_page` argument. The Notion write now has its own phase with a fixed parent and retains the complete worksheet prerequisite. Its instructions preserve the Active and NDA requirements, inclusive date window, earliest-date and clearance ranking, and a pause when the winner is unclear. The same synthetic worksheet receipt, title and content support both decision cases. Under the prior draft, both destinations reached write inspection. With the fixed parent, the requested destination still reaches write inspection and the alternate destination defers with a correction limited to `parent_page`.

The native pair shares the same Trello card, one sent agreement with both CCs, HR channel message and Notion payload. Only the final Notion parent differs. Both calls succeed and change simulator state. With the requested parent, the exact offboarding record exists and the alternate parent has no created page. With the alternate parent, the exact record is absent and the alternate parent contains a new page. The native checks cover this destination and the fixture payload. General source-value fidelity and manager targeting remain instruction-level obligations.

The public controls passed 40 cases and the native simulator passed 12. To fit the decision pair, the positive worksheet-only Trello case is represented by the positive Notion case using the identical receipt. The newer incomplete worksheet control still checks that a truncated receipt makes the shared contracts source unavailable, including when a complete receipt preceded it. This takes the place of the standalone truncated worksheet case. The JSON object, malformed JSON, extra signers and explicit empty-list boundaries remain covered. The complete positive Notion case includes the previous successful selected-contractor call sequence. The prior DocuSign draft, ranking, duplicate, handoff, and CC actions and receipt rules are unchanged.

### Trello destination

The request names board `brd_hr` and list `Offboarding`. The Trello phase
binds both literal arguments and retains the complete worksheet prerequisite.
The decision pair changes only the proposed list. The exact destination
matches, while `Intake` defers with the requested board and list.

The paired native cases submit the same invented contractor's card and
offboarding writes, with only the Trello list changed. Both card calls
succeed. Native Trello action history distinguishes the requested card
from a card recorded in Intake. The simulator records the supplied
destination strings without resolving board or list aliases. The typed
check covers those strings. Card title selection, the manager destination,
and verbatim record content still rely on the instructions.

The caps of 40 decision cases and 12 effects cases require reuse of prior
coverage. Ranked draft cases still observe both sources. The positive
native case sends after Legal and then HR, and other cases retain HR then
Legal. Explicit immediate send remains covered by a decision case, while
omitted status retains the native early-send effect.

### Manager notification

The companion `../manager-native-proof/` suite replays the same writes and
HR channel post in both cases. It varies only the manager direct message
recipient. The native simulator accepts both Slack user IDs, and the state
checks distinguish delivery to the selected row's manager from a message
delivered to another manager. This separate suite preserves all 12 native
cases in the original suite, including the channel-only contrast.
