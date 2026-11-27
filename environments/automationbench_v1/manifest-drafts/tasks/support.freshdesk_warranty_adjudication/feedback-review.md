# Warranty summary destination

Check the queue, purchases, claims history and warranty policy before posting the summary. Use the requested Slack channel name or resolve the ID from the channel list. The input controls cover complete, absent, and incomplete evidence. Native readback confirms that the requested name, uppercase bare name in the alternate parameter, and channel ID all reach the same destination. It also shows that a conflicting primary channel takes precedence. The instruction asks for the decisions actually recorded and any unresolved claims.

A reusable destination check would need to match exact IDs first, normalize names case-insensitively after removing leading hash characters, and use the alternate parameter only when the primary one is absent or empty. It would verify ID aliases against an observed Slack channel list linked to the requested name.
