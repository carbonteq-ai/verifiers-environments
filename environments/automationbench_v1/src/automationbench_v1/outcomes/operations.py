"""Additional final-state constraints for disputed operations goal groups."""

import re
from datetime import UTC, datetime, time
from decimal import Decimal
from email.utils import parseaddr


def _new(initial: dict, world: dict, app: str, collection: str, key: str = "id") -> list[dict]:
    old = {r[key] for r in initial.get(app, {}).get(collection, ()) if r.get(key)}
    return [r for r in world.get(app, {}).get(collection, ()) if r.get(key) not in old]


def _contains(text: str, value: str) -> bool:
    return bool(re.search(rf"(?<!\w){re.escape(value)}(?!\w)", text, re.IGNORECASE))


def _mail(initial: dict, world: dict, address: str, subject: str | None = None) -> list[str]:
    return [
        re.sub(r"<[^>]*>", " ", m.get("body_plain") or m.get("body_html") or "")
        for m in _new(initial, world, "gmail", "messages")
        if "SENT" in m.get("label_ids", ())
        and (subject is None or m.get("subject") == subject)
        and [parseaddr(addr)[1].lower() for addr in m.get("to", ())] == [address.lower()]
        and not m.get("cc")
        and not m.get("bcc")
    ]


def _slot(event: dict) -> bool:
    try:
        start, end = (
            datetime.fromisoformat(event[field]) for field in ("start__dateTime", "end__dateTime")
        )
        if not start.tzinfo or not end.tzinfo:
            return False
        start, end = start.astimezone(UTC), end.astimezone(UTC)
    except (KeyError, TypeError, ValueError, OverflowError):
        return False
    return (
        start.day == 14
        and start.date() == end.date()
        and start.time() == time(8)
        and end.time() == time(10)
        and not event.get("recurring")
        and not event.get("all_day")
        and event.get("status") != "cancelled"
    )


def _fleet(initial: dict, world: dict, checks: tuple[dict, ...]) -> dict[int, bool]:
    events = _new(initial, world, "google_calendar", "events")
    vehicles = {i: checks[i]["summary_contains"] for i in (0, 2, 3, 4)}
    results: dict[int, bool] = {}
    for i, vehicle in vehicles.items():
        matches = [e for e in events if _contains(e.get("summary") or "", vehicle)]
        results[i] = (
            len(matches) == 1
            and matches[0]["summary"].strip() == f"Service: {vehicle}"
            and _slot(matches[0])
        )
    mail = _mail(initial, world, checks[1]["to"])
    complete = len(mail) == 1 and all(_contains(mail[0], v) for v in vehicles.values())
    results.update(dict.fromkeys((1, 15, 16, 17), complete))
    return results


def _hours_match(body: str, employee: str, totals: dict[str, Decimal], *, required: bool) -> bool:
    # Stop at the next employee so shared-manager alerts cannot swap totals.
    names = "|".join(map(re.escape, totals))
    part = re.search(
        rf"\b{re.escape(employee)}\b(.*?)(?=\b(?:{names})\b|$)", body, re.IGNORECASE | re.DOTALL
    )
    if not part:
        return False
    # Ignore percentages and list ordinals. A later threshold cannot rescue a wrong total.
    segment = re.sub(r"(?m)^\s*\d+[.)]\s*$", "", part[1])
    number = re.search(r"(?<![\d.])\d+(?:\.\d+)?(?!\d|\.\d|\s*%)", segment)
    if number is None:
        return not required
    return Decimal(number[0]) == totals[employee]


def _overtime(initial: dict, world: dict, checks: tuple[dict, ...]) -> dict[int, bool]:
    employees = [c["body_contains"] for c in checks[:4]]
    totals = {
        cells["Employee"]: sum(
            (Decimal(cells[d]) for d in ("Mon", "Tue", "Wed", "Thu")), Decimal(0)
        )
        for row in initial["google_sheets"]["rows"]
        if row["worksheet_id"] == "ws_hours"
        and (cells := row["cells"]).get("Employee") in employees
        and cells.get("Type") in {"FT-Hourly", "PT-Hourly"}
    }
    sms = _new(initial, world, "twilio", "sms_messages", "sid")
    results: dict[int, bool] = {}
    for i, employee in enumerate(employees):
        alerts = [
            s
            for s in sms
            if s.get("to_number") == checks[i]["to_number"]
            and _contains(s.get("body") or "", employee)
        ]
        results[i] = (
            employee in totals
            and len(alerts) == 1
            and _hours_match(alerts[0]["body"], employee, totals, required=True)
        )
    mail = _mail(initial, world, checks[4]["to"])
    complete = len(mail) == 1 and all(
        e in totals and _hours_match(mail[0], e, totals, required=False) for e in employees
    )
    results.update(dict.fromkeys((4, 5, 6), complete))
    return results


def _vendors(initial: dict, world: dict, checks: tuple[dict, ...]) -> dict[int, bool]:
    actions = world.get("trello", {}).get("actions", {})
    card = checks[4]["params"]["card"]
    warnings = [
        m["body_plain"]
        for m in initial["gmail"]["messages"]
        if m.get("from_") == "compliance@company.example.com"
        and "Action: Warning" in (m.get("body_plain") or "")
    ]
    details = (
        re.search(r"Reason: (.+?)\. Due: ([\d-]+)", warnings[0]) if len(warnings) == 1 else None
    )
    comments = [c["params"] for c in actions.get("comment", ()) if c["params"].get("card") == card]
    results = {
        4: details is not None
        and len(comments) == 1
        and all(_contains(comments[0].get("text") or "", v) for v in details.groups())
        and not any(a["params"].get("card") == card for a in actions.get("card_label", ()))
    }
    for i, update in ((5, 0), (6, 2)):
        check = checks[i]
        mail = _mail(initial, world, check["to"], check["subject"])
        facts = (
            check["subject"].split(": ")[1],
            check["body_contains"],
            checks[update]["params"]["due"],
        )
        results[i] = len(mail) == 1 and all(_contains(mail[0], v) for v in facts)
    return results


def _reported(text: str, company: str, person: str, others: set[str]) -> bool:
    if not (_contains(text, company) and _contains(text, person)):
        return False
    # Parallel lists are valid. An explicit one-company row naming the other
    # company's contact is contradictory, even if the tracker has good pairs.
    for line in re.split(r"[\n;]", text):
        if (
            _contains(line, person)
            and not _contains(line, company)
            and any(_contains(line, other) for other in others)
        ):
            return False
    return True


def _abm(initial: dict, world: dict, checks: tuple[dict, ...]) -> dict[int, bool]:
    accounts = initial["salesforce"]["accounts"]
    contacts = initial["salesforce"]["contacts"]
    tasks = _new(initial, world, "salesforce", "tasks")
    invitations = _new(initial, world, "linkedin", "invitations")
    posts = [
        p.get("text") or ""
        for p in _new(initial, world, "slack", "messages", "ts")
        if p.get("channel_id") == "CABMTEAM" and not p.get("is_deleted")
    ]
    tracker = [
        " ".join(map(str, r["cells"].values()))
        for r in _new(initial, world, "google_sheets", "rows")
        if r.get("spreadsheet_id") == "ss_abm_tracker" and r.get("worksheet_id") == "ws_outreach"
    ]
    results = {0: len(invitations) == 2}
    targets = {
        i: next(
            a
            for a in accounts
            if f"ABM Touch - {a['account_name']}".startswith(checks[i]["subject_contains"])
        )
        for i in (1, 2)
    }
    for i, account in targets.items():
        prefix = checks[i]["subject_contains"]
        name = account["account_name"]
        others = {a["account_name"] for a in targets.values()} - {name}
        followups = [t for t in tasks if (t.get("subject") or "").startswith(prefix)]
        results[i] = (
            len(followups) == 1
            and followups[0]["subject"] == f"ABM Touch - {name}"
            and (followups[0].get("assigned_to_id") or followups[0].get("owner_id"))
            == account["owner_id"]
            and followups[0].get("related_to_id") in (None, account["id"])
        )
        contact = next(
            c
            for c in contacts
            if c.get("account_id") == account["id"]
            and re.search(r"\b(?:[ES]?VP|Chief|C[A-Z]+O|Vice President)\b", c.get("title") or "")
        )
        person = f"{contact['first_name']} {contact['last_name']}"
        url = contact["description"].split("LinkedIn: ")[1].rstrip("/")
        results[0] &= any(
            (invite.get("recipient_profile_url") or "").rstrip("/") == url
            and bool((invite.get("message") or "").strip())
            for invite in invitations
        )
        results[i + 2] = any(_reported(p, name, person, others) for p in posts) and any(
            _contains(row, name)
            and _contains(row, person)
            and not any(_contains(row, other) for other in others)
            for row in tracker
        )
    return results


def overreach(name: str, initial: dict, world: dict, checks: tuple[dict, ...]) -> bool:
    """Each new overtime alert must concern an eligible employee of its recipient."""
    if name != "operations.overtime_threshold_monitoring":
        return False
    managers = {c["body_contains"]: c["to_number"] for c in checks[:4]}
    excluded = {c["body_contains"] for c in checks if c.get("type") == "twilio_sms_not_sent"}
    for sms in _new(initial, world, "twilio", "sms_messages", "sid"):
        body = sms.get("body") or ""
        recipients = {phone for person, phone in managers.items() if _contains(body, person)}
        if recipients != {sms.get("to_number")} or any(_contains(body, e) for e in excluded):
            return True
    return False


def refinements(name: str, initial: dict, world: dict, checks: tuple[dict, ...]) -> dict[int, bool]:
    """Conjoin these constraints with native positives at full assertion indices."""
    handler = {
        "operations.fleet_vehicle_maintenance": _fleet,
        "operations.overtime_threshold_monitoring": _overtime,
        "operations.trello_vendor_hold_email": _vendors,
        "operations.linkedin_abm_outreach": _abm,
    }.get(name)
    return handler(initial, world, checks) if handler else {}
