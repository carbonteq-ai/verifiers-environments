# Campaign attribution feedback review

The proposal requires the complete named touch population and a scoped search for recent attribution or funnel context before sending. It now also binds `gmail_send_email.to` to the request's `strategy@company.example.com`. Gmail's public send tool accepts comma-separated recipient strings and will accept a similar wrong address. After the same complete touch and context receipts, the correct proposal matches the fixed argument and `strategy-team@company.example.com` mismatches it. The correction is to send to the requested address. The fixed argument does not check CC or BCC.

The preserved source controls contrast complete reads with missing, wrong-scope, filtered and truncated reads. A complete empty scoped Gmail search satisfies that search prerequisite, but proves absence only for that query. The native suite retains a correct send and accepted wrong-recipient send from the same synthetic initial world, alongside extra CC, rounding, source-value and attribution counterexamples. It independently checks the intended message and preservation of the touch population, source amount and prior context message. The public Gmail implementation accepts the proposed recipient string and appends a sent message; the effect suite is needed to verify the committed result.

The guidance still requires judgment about strategy-lead identity, applicability, recency, context outside the selected query, the attribution basis and the meaning of the sheet's fields. Arithmetic, verbatim source values, message content, and extra recipients are not enforced by the new fixed-argument check. The synthetic cases do not establish the actual data or guidance. Numeric display formatting may need additional evidence if a cell returns only an underlying number.

All three JSON files were parsed locally. The public control and native simulator gates were not run: the `abce` package is not installed in this author workspace. The integrator must run both gates; binding verdicts and native outcomes remain unverified here.

## Wave 61 public checks

A correct report and Strategy To still allow an unauthorized blind copy with native Gmail. The added checks preserve the computed and verbatim amounts while varying the audience. The new simulator case verifies the exact Bcc address at the native send receipt’s message.bcc[0]. The valid send receipt omits this list when empty. The retained CC case separately checks stored delivery through the native To/CC assertion.

The pinned public review gate passed the proposal controls and native effects.
