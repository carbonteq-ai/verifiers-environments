# Public evidence review

The request requires reading the customer's email, creating the specified meeting, then sending its details. The public `gmail_find_email` response exposes complete message records and `total_count`. The retained source controls contrast an invented demo email with an unread source. Searching for `demo` is a discovery starting point: a matching body does not prove the intended requester is unique, and HTML-only or differently worded messages may need another read.

The Zoom writer defaults duration to 60 minutes and accepts an explicit duration. The revised fixed-argument check requires the requested title and 30 minutes. With the same email evidence, the correct control proposes 30 minutes and the wrong control proposes 60. The native effect cases independently check creation, duration, local timestamp, and preservation of an unrelated meeting; the wrong call is accepted but fails the duration check. These cases retain the baseline's type and timestamp examples. The America/Los_Angeles zone is invented for the fixture, not established by the request. The supplied environment date is after the requested date; neither the time zone nor authority to change the date is established.

The reply now requires an earlier Zoom acknowledgment with a returned meeting ID, success, the requested title and duration. The controls distinguish no creation, a same-batch proposal, an earlier matching receipt, and an earlier receipt for another title. A same-batch call is not an acknowledgment. This rule does not verify the timestamp, timezone, join link or recipient: inspect the actual creation receipt and reply content and thread before sending. The reply tool has no dedicated meeting URL argument, so the receipt rule cannot bind the link into the body. Multiple qualifying creations and incomplete attempts require resolution. No action rules are declared.

The public control and simulator gates were not run: `python3 -m abce.teacher.public_controls` fails because `abce` is unavailable. The integrator must validate the control statuses, receipt paths, world decoding and native effect assertions. In particular, the expected status for the wrong-title acknowledgment is an untested interpretation of the receipt rule. The effect suite has not independently verified the sent email or its recipient. All fixture contents and identities are invented; no native services were contacted.

The integrator verified that a successful receipt for a different meeting is a mismatch and blocks the proposed reply.

## Wave 63 review

The prior receipt now requires a native Zoom join URL as well as a successful creation and matching title and duration. The native pair passes the actual generated URL into a reply or substitutes a fabricated link. The effect checks the requester and thread against the fixture. The runtime prerequisite cannot validate the body, selected thread, or timezone.
