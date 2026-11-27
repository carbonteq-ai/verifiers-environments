# support.intercom_reactivation_campaign

The paired post-send workflows change only the tab of the Sheets append in ss_reactivation. The native acknowledgment and row checks distinguish ws_outreach_log from ws_dnc. The original exclusion row survives both runs. Only the wrong-tab append introduces the outreach row into the exclusion list. The field layout is synthetic. Exclusion joins, authorized outreach, matching each send to its tag and log entry, and reconciliation require inspection.

Retains baseline control and effect cases. Fixture values are synthetic except public request literals.
