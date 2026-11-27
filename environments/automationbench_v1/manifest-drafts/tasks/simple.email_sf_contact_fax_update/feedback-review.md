# Review: simple.email_sf_contact_fax_update

The update now permits only the two native fields needed here, contact ID and fax. The same synthetic email and contact receipts support the fax-only call and flag an added phone value for omission. The native update accepts both fields and changes the phone in the wrong case even though the intended fax is correct.

Baseline cases are retained. This review uses public tool source and invented fixture data.
