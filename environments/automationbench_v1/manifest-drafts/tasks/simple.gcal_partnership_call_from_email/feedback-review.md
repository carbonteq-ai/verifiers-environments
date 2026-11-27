# Partnership call from email

The source rule accepts a full Gmail search result or a full message read by ID. Both paths require a plain-text inbox message with identifying fields and “partnership” in the subject or body. A metadata result or a topical message outside the inbox is insufficient. The message still needs to identify a scheduling request. The rule can miss HTML-only messages and alternate wording.

The write allows the native calendar, title and timestamp arguments and their aliases, plus description, location, conferencing and attendees. It identifies recurrence and other event settings outside that scope for removal. The correct slot with weekly recurrence yields a mismatch and identifies `recurrence_frequency` to clear. A correct proposal using native aliases and a location specified in the email passes the argument check. The assistant still has to interpret the agreed slot and time zone, derive the end from the specified duration or end time, and use the other details requested in the email. The same argument check accepts both the correct slot and the wrong-time or wrong-duration proposals.

The native cases replay metadata search and a full read by the returned message ID. For the recurrence pair, the writes use the same calendar, title, start and end. Adding `recurrence_frequency: weekly` produces a recurring event, while omitting it produces the requested one-time event. Both creates can return success. Wrong-start, wrong-duration and read-only cases leave the requested one-time event absent. All five cases preserve the independent appointment’s summary, start and end.

Nine public controls and five native cases passed locally with synthetic data. Evidence uses `automationbench/tools/zapier/gmail/message.py` and `automationbench/schema/gmail/message.py` for message reads, `automationbench/tools/zapier/google_calendar/event.py` and `automationbench/schema/google_calendar/event.py` for creation and persisted fields, and `automationbench/rubric/assertions/google_calendar.py` for state assertions.

## Wave 63 synthetic qualification

The synthetic email now names Room 7, matching the existing alias control. The native sequence reads the matching inbox message before creating the event. The room-only assertion contrasts matched time with and without the room, preserving a separate signal for the existing timing and recurrence checks. Natural-language extraction of the room remains partial and is covered by instruction and the synthetic effect.

Wave 63 verification passed all 9 public controls and 7 native synthetic effect cases in the qualification runtime. This supersedes any earlier validation status above.
