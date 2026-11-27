# Review

The next decision is whether to append the requested row to `ss_projects` / `ws_tasks`. The request itself supplies the destination and values; no read tool is permitted. The draft therefore uses a request-only stage and fixes both destination arguments. The matched control proposes the requested destination, while the mismatch control uses the same empty history and an accepted but wrong existing worksheet. Feedback should catch that wrong write before it lands in the archive. This covers destination authority; the instruction still relies on the model to supply all four correct cell values and to interpret the date faithfully. The fixed argument check requires the canonical `spreadsheet` and `worksheet` arguments, although the native writer also accepts ID aliases.

Public evidence: `native_tools/zapier/google_sheets/row.py` resolves either destination, parses `cells`, appends a row, and returns `success`, resolved IDs, and the row; it errors when resolution fails. `_common.py` shows object keys are normalized to matching headers, while unmatched keys remain as supplied. `native_assertions/google_sheets.py` provides row existence and count checks. The synthetic world assumes headers named Task, Owner, Due Date, and Status; actual headers and any date formatting conventions are unavailable from the packet. The effects compare the requested append with an accepted append to an invented archive worksheet, independently checking the intended row, both existing rows, and archive row count. These fixtures are invented; no actual sheet was accessed.

All JSON files parse successfully.

## Wave 61

The populated-row check catches an accepted blank append and preserves all supported payload aliases. A worksheet count and separate wrong-owner contrast distinguish a successful append from the requested values. Exact headers and full payload equivalence remain review obligations. The fixed destination rule has the baseline canonical-argument limitation; the native effects also exercise the destination aliases.

The pinned public control gate passed. The synthetic native effects passed. Only public artifacts and synthetic simulator state were used.
