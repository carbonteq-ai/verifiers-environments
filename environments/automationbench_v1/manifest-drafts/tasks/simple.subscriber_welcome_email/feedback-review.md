# Subscriber welcome

Use the subscriber named in the original email, create their HubSpot contact and deliver a welcome only to the same subscriber after the creation is acknowledged.

The welcome stage requires a single To entry matching the acknowledged contact. A successful native receipt must match the submitted and returned contact email. A same-batch or failed creation does not satisfy the dependency. The notification body still needs semantic inspection because choosing the wrong contact at that point can produce a matching receipt.

The instruction asks for empty CC and BCC. The native fixture compares an accepted subscriber-only send with the same send carrying an extra CC and shows that both mailboxes receive it. Copy exclusion depends on instruction-following because the existing audience rule takes fixed addresses and this address comes from the notification. The copied case still matches the deterministic To and receipt checks.
