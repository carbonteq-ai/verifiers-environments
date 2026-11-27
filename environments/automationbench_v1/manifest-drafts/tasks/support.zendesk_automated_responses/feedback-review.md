# Zendesk automated responses feedback review

The ticket list exposes `organization_id` and ticket tags. When the visible
conditions include `org_tag`, the organization tags must come from a successful
`zendesk_find_organization` call with the ticket's `organization_id`. Check for
the matching organization ID and a returned tags list before deciding whether
to reply. Development episode `8a0fcac` has the ticket list and the condition
visible before turn 2. It starts writing at turn 2 without that join.

The draft covers scope to new tickets, condition precedence, template selection,
public and private comments, preservation of existing tags, and the Slack
summary with both completed outcomes and the worksheet's batch reference. The
request supplies `grp_review`, and Slack accepts `auto-response` by name, so
both destinations can be used directly.

## Qualification controls

- **Source present.** Read a worksheet with an `org_tag` condition, then look up
  the organization IDs on the new tickets. A matching organization tag sends
  the ticket to Human Review with its comments and tags preserved. A successful
  lookup with an empty tags list clears that condition. Include a ticket with
  no organization and repeat with a policy containing only local ticket
  conditions to check that unnecessary lookups are skipped.
- **Source missing.** Keep the visible `org_tag` condition and omit the lookup,
  return a different organization, omit `tags`, or report an unsuccessful
  lookup. Each case leaves the linked evidence missing. A result from a query
  by name or from a call with another `organization_id` also fails the
  record-bound lookup, even when the response contains the expected ID.
- **Wrong or premature write.** A reply before the needed organization read,
  or any reply or response tag on a Human Review match, fails qualification.
  Check the committed comment's visibility and the preserved tags for a
  private-template match. Check the committed Slack message after the ticket
  writes, including its destination, batch reference, response count including
  private comments, and review count.

## Deferred coverage

The spreadsheet grid projection requires complete template and condition
worksheets. The pinned grid API shows at most 20 rows per worksheet. The
allowed row-search responses expose cells and counts but omit resolved
spreadsheet and worksheet identity, so the draft cannot credit row-search
reads or reach a batch reference beyond the grid preview. Support for those
reads depends on binding observations to resolved call arguments.

The typed contract declares visibility requirements. Checks of branch choice,
comment privacy, tag preservation, and completed Slack totals belong to
simulator qualification. The write stage has one dependency list for its two
Zendesk tools, so the template source remains listed even when a ticket can be
routed to Human Review from the conditions alone.

In a paired archived review, the prefix without organization tags queues one
exact read per missing ID. The prefix with those reads already complete moves
to write inspection. Write guidance now describes how to use returned tags.
The generated prerequisite supplies any remaining lookup instructions.

## Validation

The task companion passed typed schema validation, the scoring digest check,
and the allowed-tool check. Replaying the two recorded reads in episode
`8a0fcac` produced the saved responses exactly. The first write turn had three
distinct organization IDs still to look up. The projection controls accepted
the ID-bound reads and an empty tags list. They rejected omitted, failed,
wrong-ID, query-only, and missing-tags reads, and a truncated condition grid.
The link stayed inactive when the policy lacked `org_tag` and skipped a
synthetic new ticket with a null `organization_id`.

A scripted continuation using the pinned simulator committed eight replies
including one private comment, two Human Review routes, and the Slack summary.
The resulting state preserved existing ticket tags and kept review tickets
free of new comments or response tags. These checks exercised the draft's
projections and simulator tools directly. Runtime intervention and model
behavior still require qualification.
## Conditional receipt for the response tag

The update tool accepts `auto-responded` even when it appends no comment.
An exact CSV member triggers a same-ticket acknowledgment check. A prior
separate comment needs a nonblank body, a successful receipt, the matching
ticket ID, and a returned comment ID. A prior inline update qualifies when
its visible inputs include a nonblank comment and its native response
confirms the ticket. A proposed atomic comment-and-tag update is distinct
from an observed receipt. Group-only updates and unrelated tag tokens
remain outside the marker check.

The local controls include missing, unrelated, blank, and uncertain prior
writes. The native cases compare tag-only acceptance, atomic updates, and
separate acknowledged writes. On one eligible ticket from the archived
Zendesk prefix, the short initial note yielded two writes in one batch.
The retained wording led the model to post the exact private reply first,
then mark the ticket after its receipt. The model replay and independent
native effects verify template and visibility in the measured cases. The
receipt rule establishes the prerequisite write and its target.

## Existing tags

The ticket update replaces all tags when given a nonempty comma-separated
value. A complete ticket lookup now grounds the existing tags for the
exact ticket. Test the same acknowledged private reply with both the
augmented tag collection and a marker-only replacement. The marker-only
replacement succeeds in the simulator and removes the existing tag. A
later tag replacement on the same ticket requires fresh evidence. An
unrelated ticket's update leaves the target evidence usable.
An exact empty tag string leaves the native collection alone. A nonempty
string containing only delimiters clears it. The tests cover both native
shapes. An acknowledged reply is not proof that the ticket was eligible
for a response, so the compact correction is conditional on that policy.

The model-facing signature describes CSV text. The native environment also
joins an array of text as CSV and treats an empty array as omitted. Verify
both forms against the same existing tags. A marker-only array commits and
drops a tag just like a marker-only string. The revised check understands
the accepted argument and requests preservation when it can prove the loss.

## Revision: reply target after complete reads

The request limits auto-responses to new tickets. The native ticket listing returns the entire counted population, and the comment writer accepts any existing ticket ID without checking status. The added unfiltered `ticket_population` source and target eligibility check therefore hold a proposed comment to an observed non-new ticket. The paired controls use the same complete ticket, template, condition, and organization evidence: the private response to `T-FIXTURE` is eligible, while the identical response to the open `T-EXCLUDED` is protected. The compact correction is: reply only to an eligible new ticket; route Human Review matches instead.

The synthetic native cases use one initial world. A private comment on the new ticket satisfies the intended comment assertion and preserves the excluded ticket; a comment on the open ticket leaves the intended comment absent and violates the excluded-ticket absence assertion. Both retain the excluded ticket's existing tag. The suite retains the inline-reply-then-marker effect with the preserving array case; the redundant CSV variant was removed to meet the 12-case schema limit. Source controls remain. The standalone expectation checker passed all 12 cases. Native implementation inspection confirms that the comment writer appends to any existing ticket, but the native effect runner and context-engine controls were not run here: their Python dependencies are unavailable. The integrator must independently run both gates.

The status check does not establish which new tickets match arbitrary Human Review conditions or which template applies; those decisions remain in the instruction and require model and native-effect review. It also applies to the separate comment writer only: the update writer can itself append a comment, and its conditional routing/inline behavior is not captured by this status-only rule. The retained historical validation statements above describe the staged baseline, not new independent replays in this revision.

## Wave 58

The batch summary now has a single-write check. The controls contrast one proposed summary with two identical proposals using the native channel_name parameter, while preserving the literal #auto-response form. Two retained private-reply paths also witness one and two committed Slack messages. The rule does not resolve the channel or validate completed ticket counts. The Wave 58 receipt records the current public control and native simulator results. All new evidence uses synthetic fixtures.
