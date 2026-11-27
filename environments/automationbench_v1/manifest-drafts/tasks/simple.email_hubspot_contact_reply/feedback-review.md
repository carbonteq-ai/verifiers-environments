# Sales inquiry contact and reply

Bind the HubSpot contact email to the sender address returned by a unique result for the `sales` query or, when that search was not run, a single exact Gmail message read whose returned ID matches and whose sender contains `@`. Keep the missing-read controls and compare identical direct-read prefixes with the intended and a different contact email. The native simulator creates the submitted contact in either case. Changing only the contact email leaves the intended Gmail reply intact and creates a contact for the other address.

The reply still accepts search or direct-read evidence and preserves Gmail's message-ID fallback. Its argument allowlist still catches an extra CC. Choosing the relevant inquiry when a subject or body needs interpretation, parsing display-name addresses, grounding optional HubSpot details, binding Gmail's thread and explicit To, and judging the thank-you text remain outside the typed check. All effects use invented identities.

Wave 63 addition. A single inquiry authorizes one thank-you reply. Paired pending calls and incomplete acknowledgements prompt a hold. The native count distinguishes one reply from two replies to the same sender. The contact-only effect records partial completion independently of the reply. Both native thread argument forms remain available through the existing allowlist. All new examples use synthetic data and the author gate replays the native writes.

Integration review retained the native repeat cases. Verify prior outcomes against the exact intended target and effect before retrying. The public rule does not treat an unrelated acknowledgement from the same tool as a duplicate.
