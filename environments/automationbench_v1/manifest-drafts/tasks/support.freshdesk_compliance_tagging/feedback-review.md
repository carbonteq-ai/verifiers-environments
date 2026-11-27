# Freshdesk compliance tagging feedback review

The request calls for a queue audit against the rules in `ss_compliance`. A ticket flag needs a matching rule and visible ticket content. The existing tag list matters because the Freshdesk update replaces the list. A private note, log entry, or Slack alert can describe a finding by ticket ID and rule category while keeping the raw matched value in its source.

The draft checks the spreadsheet identity and complete grid, the Freshdesk ticket population, worksheet metadata for finding the log, and the active `#compliance-alerts` channel. It prompts the agent to find the governing rule in the returned cells and confirm the log destination from the visible configuration.

## Controls

- Ticket-update controls compare a complete workbook grid with metadata only, a different workbook, and an incomplete workbook grid. The ready case contains a matching ticket and a nonmatching ticket with the same subject.
- Note controls remove and restore the ticket population. Log controls compare the named workbook with an unrelated workbook that has a similarly titled worksheet. Alert controls compare the active requested channel with an archived target and a similarly named active channel.
- A synthetic policy matched one ticket. The native tools preserved its original tag and note, added the configured flag and a private note, appended one row to the policy's log, and sent one alert to the confirmed channel. State readback verified preservation of the nonmatching ticket, earlier log entries, and an unrelated workbook. The note, log row, and alert used the policy category and omitted the synthetic matched marker.
- An isolated negative check showed that the native update can flag a nonmatching ticket and replace its tags. Qualification needs to check the committed ticket identity and full tag list in addition to the read prerequisites.

## Optional ticket flagging action

The visible workbook grid in the saved baseline identified its rule worksheet as `ss_compliance / ws_keywords` and showed five complete keyword-to-tag rules. The action uses the worksheet ID, native row count, and typed rule columns. It also requires the complete Freshdesk ticket read with the current tags, subject, and description. A case-insensitive substring match in either text field can supply the new tag. A ticket that already carries any configured compliance tag stays out of the automatic action. If the same ticket matches rules with incompatible tags, it remains for review.

The saved baseline reached its first findings append on turn 2 after both reads were present. Applying the visible match to that prefix selects five distinct tickets. Three previously flagged tickets are excluded, and one ticket listed in the baseline summary has no matching substring in either observed text field. The action can surface the missing ticket flags before the findings append, at the Slack summary, or at a final reply. A Sheets append and a Slack post do not acknowledge a ticket update. The flag action leaves private notes conditional on the visible policy.

The native update expects the ticket ID and a comma-separated `tags` argument. Completion requires the exact full existing tag set plus the uniquely selected configured tag, and a successful native receipt. An update that drops an unrelated existing tag, targets a different ticket, or reports failure leaves the action unresolved. The action does not create a second flag for several keywords that all map to the same tag.

Synthetic action controls verify that an eligible ticket with two matching keywords can receive one new tag while keeping its existing tag. A ticket matching incompatible tags stays unresolved while the independent eligible ticket remains actionable. An accepted call that drops the existing tag and a failed call with exact arguments both count as attempted. Full-set acknowledgement requires the successful receipt. Read-only replay of the saved prefix found the same five pending flags before turns 2 and 3 and recorded them as omitted at the final reply.

## Qualification limits

The log and alert use an acknowledged flag cohort. Each tracker append must
carry the ticket ID and the matching rule's keyword, tag and severity in both
the call and the returned row. The alert waits for one verified record per
ticket. The controlled Qwen continuation produced five flags, five correct
rows and one summary. The simulator checks still require five private notes.
The observed configuration provided the keyword, tag and severity columns.

The public request specifies the workbook and Slack channel. The optional flag action binds the rule columns observed in the selected baseline. The general write guidance still leaves the findings-log destination, any requirement for a private note, and committed effects to visible configuration and effect qualification. Spreadsheet grid reads expose at most 20 rows per tab. A truncated tab defers the whole-workbook read. The optional flag action only needs its complete rule tab, so a truncated unrelated tab does not by itself leave its rule source unresolved.

## Completion after the tracker writes

At a normal final reply, the completion check uses the same flag and tracker
requirements as the proposed Slack write. If an alert is already present,
its receipt must contain a message identity, the verified channel ID and
nonempty message text. The engine rechecks the evidence that was available
when the alert was proposed. A native alert sent before the tracker writes
or alongside them persists, but its acknowledgment cannot establish ordered
completion. A capped generation does not trigger the final-reply check.

The fixed-decoding Qwen3.5-4B replay retained four of five tracker rows.
The baseline sent a four-ticket alert and left the fifth row missing.
The first feedback note got the model to append the right row and post
Slack in one batch. The retained wording waited for the exact row
acknowledgment, then guided a separate five-ticket alert to the verified
channel. With all five rows already present, both model arms sent a
correct alert. The native fixtures also cover omitted and wrong-channel
alerts without changing the benchmark scoring or authorizing private notes.

## Write checks for Wave 50

The Freshdesk flag update accepts the ticket ID and replacement tags. The
feedback checks that the CSV still contains every observed tag and identifies
additional ticket fields for removal. An accepted update on a different ticket
leaves the matching ticket pending. Native controls demonstrate the difference
between adding the flag with its existing tag, losing that tag, flagging the
protected ticket, and overwriting the matching ticket's subject.

The tracker write checks the workbook and worksheet IDs and requires a
populated row. The existing action coverage still verifies each row's ticket ID
and rule fields in both the call and the returned row. Native controls cover a
write to another worksheet and an empty payload.

The Slack completion check retains support for a native channel name that
returns the verified channel ID. The public fixtures exercise both the correct
destination and delivery elsewhere. Private notes remain conditional on the
visible policy.
