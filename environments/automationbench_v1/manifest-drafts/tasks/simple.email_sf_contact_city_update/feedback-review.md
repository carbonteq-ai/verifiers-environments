# Review

The request authorizes updating Lisa Park's Salesforce mailing city based on her office relocation email. The draft requires an email body and a matching contact search before the update. The source-present synthetic prefix supplies both; the missing prefix supplies neither. The effect suite contrasts updating the intended city with updating another contact and checks preservation of the other contact and Lisa's phone.

The public native Gmail search returns full messages by default, with `messages`, `total_count`, and `success`; Salesforce search returns `results` and `total_count`, and supports a full `searchResults: all` lookup. The contact updater accepts `id` and `mailing_city`. The synthetic identities, city and messages are invented.

Gaps: a name query may fail if the sender's display name or body does not contain the literal name; an email may be HTML-only. The source model does not establish that a message is the relocation email, extract the city, equate its sender to the contact, prove uniqueness, or bind the proposed write values. A present source therefore is not proof that a write is correct; inspect the message, identity, city, and all candidates before writing. Salesforce's name search uses substring matching. The contact display omits mailing address fields, so preservation requires native state checks. No action is declared because the city must be interpreted from free text and contact identity may be ambiguous.

The public engine and simulator packages were not available on the local Python path, so the integrator must run both gates. Receipt shapes and world schema were reviewed from public source; synthetic fixture execution and engine statuses remain untested assumptions. No external services or real app actions were used.
