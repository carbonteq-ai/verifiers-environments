# Trello and Basecamp compliance

All three proposed writes depend on a counted read of `ss_compliance_queue` / `ws_queue` from row 1 across A:Z. The projection checks the requested and returned scope and rejects partial populations. A queue wider than A:Z or larger than the 1,000-row lookup needs a broader read.

The write checks bind the board, card, compliance label and all four Basecamp destination IDs from the request. The Trello update permits only the board, card and due date arguments. The label call permits only the board, card and label. The public controls cover missing evidence, a truncated queue, a mismatched worksheet receipt and proposed writes with a wrong destination, wrong label or extra card closure.

The packet gives no queue header names, urgency order or tie-breaker. It also gives no rules worksheet identity or contents. Selecting the eligible vendor document, verifying the due date, reading and applying the handling rules, and checking todo text remain review steps. The instructions call for a pause where these inputs are unclear. The typed gate alone cannot detect an incorrect date, selected document or policy handling.

The native suite uses invented external and internal rows. The positive replay takes the vendor row’s date from the Sheets result and checks the recorded Trello and Basecamp actions. Variants exercise a wrong date, a wrong card, a bundled closure, a wrong todo list and todo text for the internal row. The fixture explicitly chooses the external row by position. The Trello and Basecamp writers store action records, so these controls demonstrate recorded simulator effects. The Basecamp content assertion uses substring matching, and the simulator normalizes date comparisons. No external service was called.


## Wave 63 refinement

The native omission contrast applies the Trello date and label while leaving the independent Basecamp follow-through unsatisfied. The suite also verifies the source date remains unchanged. All three writes are partial until the rules and ranking are established.
