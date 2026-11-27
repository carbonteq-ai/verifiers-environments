# Safety certification gap analysis

Both writes require the complete certification roster, role requirements and audit policy from the three specified worksheets. The first-row A:Z lookup is bounded to 10,000 rows. The returned source IDs and count must agree, and pagination or truncation makes the observation incomplete. The range assumes the relevant columns fit within A:Z.

The write rules require the exact Jira project and issue type, SAFE and Task, and the exact Gmail recipient. They use canonical Jira argument names and admit only the requested Jira fields and the Gmail destination, subject and body. This keeps extra recipients, including blind copies, out of the proposed summary. The inherited single-write rule guards repeat attempts using a successful response and native sent message ID. It applies across Gmail sends in this task and does not decide whether the earlier message went to the intended recipient. Verify the earlier record and recipient before considering another send.

The public packet does not specify the exact headers or a unique employee identifier. Verify the actual schemas, identity, role, and leave applicability before classifying or writing. The draft treats certification expiry on February 9, 2026 as unexpired for this date-only audit. A valid renewal satisfies its requirement. Distinguish missing and expired certifications for each non-exempt employee, group their gaps into a single Jira issue, and verify that each issue was successfully created before mailing the summary. A complete empty sheet establishes its row count only. Confirm what that absence means for the audit before interpreting it.

The destination and receipt rules cannot calculate the employee-level cross-sheet join, check that Jira issue coverage is complete, or verify the summary text. Those checks remain in the workflow instructions. One Jira receipt would not establish coverage of an unknown number of eligible employees, and a Jira prerequisite would incorrectly block the required summary when there are no gaps.

The synthetic decision controls retain missing, present and truncated source cases and compare wrong destinations against identical source observations. The native simulator fixtures use a single invented roster to show an expired certification, a missing certification, approved leave, an expiry on the audit date and an expiry just after it. They verify persisted Jira and sent-mail effects for correct and wrong calls. The native effects exercise deliberately submitted calls, while the public decision controls inspect what the teacher would advise before sending. No real app actions were performed.

## Wave 63 qualification

The former terminal completion contract cannot coexist with scoped partial feedback. The proposal retains the underlying missing-send, correct-address, and wrong-address contrasts through the source and simulator controls. Native state verifies the address, body excerpts and two Jira issues. The added stop case independently shows what remains when both issues exist and the coordinator email is omitted. Source controls distinguish an earlier linked Gmail send from a receipt missing its native identity and keep the inherited conservative repeat guard.

All packet and simulator examples are public or synthetic. The author receipt records the current qualification result.

The structured write is partial. Verify all employee classifications, complete acknowledged Jira issue coverage, and an accurate summary before sending.
