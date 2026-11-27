# Benefits enrollment review feedback

The request asks for three effects. Mark enrollment in the tracker only for employees who satisfy the applicable guidelines during the current review. Send each affected employee a private confirmation or a short explanation of what is missing, including their full name in their email body. Post a summary in #benefits.

The draft requires a complete topical Gmail search with senders, dates, subjects, and full plain-text guideline candidates before each write. The write guidance asks the agent to establish the applicable guideline and review population, match tracker rows and employee addresses, verify successful enrollment before confirming it, and keep individual eligibility details in private email.

The synthetic source controls pair a full guideline read with an insufficient evidence case for each writer. They distinguish a missing read, a metadata-only result, an unrelated guideline search, and a truncated result from a complete search containing current and archived candidates.

## Native effects

The synthetic fixture includes a current employee who meets the synthetic form requirement, a current employee missing the form, and an earlier review entry. The positive case updates the eligible row, sends both individual emails to their verified addresses with the correct full names, and posts aggregate counts in #benefits. It preserves the pending employee's tracker status, the earlier review row, and existing Gmail and Slack histories.

The simulator accepts four counterexamples. The effect checks catch enrollment of the ineligible employee, a missing-item email sent to the wrong employee, a Slack summary sent to the wrong channel, and inclusion of an employee's private details in the intended summary channel. The standalone check compares exact tracker cells, sent recipients and bodies, Slack destinations and text, and preexisting records.

Reproduce the native check with `/tmp/automationbench-feedback-audit.UnWWCn/hr.benefits_enrollment_review-native-check.py --suite <feedback-effects.json>`, the pinned environment Python, and the environment's `src` on `PYTHONPATH`. Add `--controls-output` to regenerate source controls from native Gmail results.

## Deferred authority

The packet gives no authoritative guideline location or sender, tracker title or ID, current-population marker, employee join key, or eligibility predicates. The typed source can establish a prior read of guideline candidates. The authority of those candidates, the applicable review period and population, each condition and recipient, and the final coverage of both email branches require independent write inspection. The projection covers one topical search and plain-text bodies. The eligibility rule, names, contacts, dates, and workspace records in the fixture are synthetic.
