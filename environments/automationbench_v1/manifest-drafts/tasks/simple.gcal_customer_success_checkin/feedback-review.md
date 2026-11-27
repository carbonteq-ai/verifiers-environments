# simple.gcal_customer_success_checkin

The native writer normalizes recurrence_count=0 and an empty recurrence_until to unset. Leave those optional arguments usable while guarding against a recurrence frequency on the one requested event. Decision controls preserve native title, calendar and datetime aliases plus the EST offset. The native pair holds the requested event details and both no-op fields constant and varies only weekly recurrence. The frequency key should be omitted for a one-off event.
