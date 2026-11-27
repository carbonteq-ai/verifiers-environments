# Review of sales.multi_hop_lookup

The opportunity update now binds the proposed Salesforce `id` to the sole exact-name match from a complete `salesforce_find_records` opportunity search. Salesforce searches by substring and returns both `count` (returned rows) and `total_count` (all matches). Coverage uses `total_count` before applying the exact-name filter. An incomplete result, a duplicate exact name, or a proposed ID from the similarly named renewal cannot qualify. The update requires the `Closed Won` stage with both `is_closed` and `is_won` set to true. Its scope is the canonical ID, stage, and those two flags.

The native effect pair replays the same Salesforce search from the same initial state. Both updates execute successfully and use IDs drawn from that receipt. The exact deal update sets its stage and both status flags while preserving both amounts and the renewal's stage and flags. The wrong update closes the renewal and leaves the requested opportunity untouched. An additional accepted write to the correct ID shows that including an amount would change the protected amount. Further accepted writes on the same search show that the stage-only update leaves both flags false and that explicitly passing a false win flag stores false even with stage `Closed Won`. Only the complete update establishes all three native status fields. The contract binds the canonical `id` spelling; it requests that form for proposals using Salesforce's native `opportunity_id` alias. It uses the complete name-search route already present in the baseline.

The Gmail notice remains deferred. The public request names mailbox candidates, but it supplies no verified policy thresholds, hierarchy or FX worksheet schema, or classification and lookup rule for open escalations. The necessary public evidence is the current routing policy, the deal's linked account tier, the applicable amount in the policy's currency, and the account's escalation status. The manifest does not infer a recipient or authorize an email from the opportunity receipt alone.

Verified locally with `abce.teacher.public_controls` using the scratch audit environment and public tool code. Fixture IDs and amounts are invented. No service or model calls were made.

## Wave 63 qualification

The same search now contrasts the scoped win with a native accepted mutation that also changes the opportunity’s account link. The effect suite verifies the link independently of stage, win flags and amounts. The recipient and notice remain deferred until the latest routing policy, linked account tier, applicable FX and open escalations are verified.

All packet and simulator examples are public or synthetic. The author receipt records the current qualification result.
