# Consistent Salesforce closeout

The closeout requires both closed and won flags and a stage that represents a successful close. Salesforce stores the stage and flags independently. The update accepts an open stage alongside both flags, which the native readback exposes. The task asks for a successful close and leaves the exact stage label unspecified, so the instruction asks the agent to resolve it from Salesforce evidence. The deterministic check covers the flags. The matching envelope and opportunity, adjusted amount, and announcement process need their own evidence.
