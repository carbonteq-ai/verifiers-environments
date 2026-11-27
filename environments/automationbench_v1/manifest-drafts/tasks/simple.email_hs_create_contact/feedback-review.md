# Nathan Brooks introduction and contact

The request names the sender. The candidate requires a full message with the sender's exact display name and a plain sender address. It binds the HubSpot email to the address returned by the verified message. A native direct Gmail lookup can supply that binding when no canonical population search was attempted. Its returned message ID must match the requested ID.

The public controls cover default and explicit full reads, a wrong sender, a mismatched returned ID, a failed refresh, competing IDs, and a truncated canonical search. The canonical population lookup retains its current authority. The fallback does not establish that a named sender has only one message. The agent still needs to verify that the message is the introduction and that details such as company and job title come from its body.

Native controls reuse one Gmail read before each create. With the correct name and company held fixed, a wrong email is accepted and creates an unintended contact. Independent readback checks the intended address and company, the preserved original contact, and the absence of a contact at the other address.
