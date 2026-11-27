# Public evidence review

The revision restricts the Salesforce update to the target ID and title. A paired public control uses the same lookup and correct title with an added email field, which triggers omission feedback. The corresponding native effect updates the requested title and posts the notice while independently detecting collateral email mutation.

Coverage remains partial for Slack. The notification needs evidence that Salesforce successfully updated the unique contact returned by the lookup. Slack has no contact ID argument, and the fixed receipt rule cannot compare its returned Salesforce ID with the source-derived ID. A successful receipt with the same display name and title is insufficient. The matched native cases post the same message to sales after updating either the intended contact or a separate contact named Riley Thompson. The notice assertion passes in both cases. The intended title and namesake preservation checks detect the wrong-contact case.

The final public decision controls and synthetic native effects passed under the author qualification runtime. The fixtures use invented identities and state.
