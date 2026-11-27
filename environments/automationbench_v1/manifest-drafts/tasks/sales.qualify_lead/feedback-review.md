# Review of sales.qualify_lead

The manifest requires a complete Salesforce lead read and an exact match between the proposed update ID and one observed record. The ID predicate admits every nonempty ID from the counted population. Policy still determines which of those leads are open and how to qualify them. The proposal also checks that an update preserves the observed company when the company argument is included. The native SOQL response exposes `Id`, `Status`, and `Company`; the lead update accepts an `id` and optional fields.

The packet supplies no policy file, worksheet, email identity, search scope, or precedence rule. The instruction retains the requirement to establish the authoritative policy and applicable recent updates, process every eligible lead, and verify coverage. Automated qualification covers target provenance and company preservation. Policy authority, classification, and completion remain unverified. An empty population does not establish policy-covered completion.

Source controls preserve the missing, complete, and partial population cases. An identical observation prefix drives the matched target, an unobserved ID sharing the target ID prefix, and a rejected company overwrite. Native replay uses a common Salesforce read and tests both illustrative updates, a wrong existing lead, a wrong rating accepted by the simulator, an accepted company overwrite, and the omission of a second illustrative lead. Independent assertions inspect both intended effects, preservation of the target company, and preservation of a closed lead's rating. Fixture statuses and ratings illustrate those state checks. No model or external application was used.


## Wave 63 refinement

A complete lead read and preservation checks yield a partial decision while policy authority and coverage remain open. The native stop after discovery is contrasted with the existing two-target effect.
