# Review of support.reamaze_intercom_sync

Native Sheets assertions distinguish logging a source conversation in ws_tracker from writing that row into ws_priority. Both cases copy the conversation and send the same report. The row schema is synthetic. This check covers destination and source ID; mapping to the independently created Intercom ID, conflict resolution and complete sync remain open.

Retains baseline draft and source controls. All effect cases use synthetic native state.
