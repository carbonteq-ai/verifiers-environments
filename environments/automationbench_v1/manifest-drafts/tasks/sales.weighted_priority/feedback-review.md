# Weighted lead outreach

The counted Salesforce read requires the exact lead query with default object aliases and field selection. Gmail feedback checks the exact subject and flags extra arguments such as CC and BCC. It also flags multiple proposals in one batch and holds a repeat send when an earlier Gmail response acknowledges the send or leaves it uncertain.

The simulator uses invented leads and an assumed recipient. Its paired sends distinguish a prefixed subject through the exact Gmail receipt, an extra CC through sent state, and a duplicate through the sent count. The personalized body and wrong-recipient checks remain.

The current weights, eligibility details, tie policy, and winner need independent authority. A complete result can reach write inspection before that authority is established. The argument rules leave the recipient, a comma-separated To list, and body for inspection. An earlier unrelated Gmail receipt also needs reconciliation. The native Contact alias override returns Contact data, so it cannot establish the Lead population.

## Wave 63 review

The full query must expose Rating for every lead, even where the value itself is null. The counted projection contrast shows that a response can have the correct count but lack eligibility evidence. Native calls distinguish the rating-bearing query from a projection that strips Rating and show that comma-separated To exposes an otherwise correct outreach to the other lead. Policy weights, tie handling and the actual winner remain separate.
