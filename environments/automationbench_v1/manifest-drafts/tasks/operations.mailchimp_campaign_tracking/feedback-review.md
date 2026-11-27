# operations.mailchimp_campaign_tracking

The new native case isolates loss of case in the subscriber email using a raw body regex. The retained intended-recipient and wrong-recipient checks remain independent. The record update, campaign-specific bounce population and interpretation of the worksheet remain unresolved. All added cases use invented data and an independent simulator state.

The worksheet’s recipient and policy use invented cell labels in controls. The actual schema is unspecified, so both candidate recipients have identical source status. The Airtable tool creates rows and does not update existing ones. Mailchimp provides a current subscriber list without campaign-specific bounce history. Verify both upstream facts before stating that the record work is complete.

Public author review passed 7 controls and 3 native simulator cases using the live engine and environment source trees. The fixtures do not establish real policy, state or delivery.
