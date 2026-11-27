# simple.gmail_contract_renewal_reminder

Gmail stores native To, CC and BCC lists independently. Fixing To alone leaves a send to Ben plus an unrequested copy unguarded. Same-prefix controls cover all three recipient fields. The native CC case preserves the reminder and inbox, and fails only the unauthorized-recipient assertion. The existing negative native assertion covers To and CC, while BCC is verified at the decision boundary.
