"""Additional sales evidence for the opt-in evaluator, indexed by native assertion."""

import re
from email.utils import getaddresses

from automationbench.rubric.assertions.utils import normalize_numbers

from .sales import _new, _normalized, _prompts


def _sent(initial: dict, world: dict) -> list[dict]:
    return [m for m in _new(initial, world, "gmail", "messages") if "SENT" in m["label_ids"]]


def _addresses(m: dict, *, blind: bool = False) -> set[str]:
    fields = ("to", "cc", "bcc") if blind else ("to", "cc")
    return {
        address.casefold()
        for _, address in getaddresses([a for field in fields for a in m.get(field) or []])
    }


def _body(m: dict) -> str:
    return normalize_numbers(f"{m.get('body_plain') or ''}\n{m.get('body_html') or ''}".casefold())


def _booking(
    initial: dict,
    world: dict,
    email: str,
    event_type: str,
    *,
    host: str | None = None,
    day: str | None = None,
) -> bool:
    kinds = {x["id"] for x in initial["calendly"]["event_types"] if x["name"] == event_type}
    ids = {
        event["id"]
        for event in _new(initial, world, "calendly", "scheduled_events")
        if event["event_type_id"] in kinds
        and event["status"] == "active"
        and (host is None or host in event["host_ids"])
        and (day is None or str(event["start_time"]).startswith(day))
    }
    return any(
        x["event_id"] in ids and x["status"] == "active" and x["email"].casefold() == email
        for x in _new(initial, world, "calendly", "invitees")
    )


def _renewal(initial: dict, world: dict, checks: tuple[dict, ...]) -> dict[int, bool]:
    champion = checks[0]["email"]
    templates = {
        t["id"] for t in initial["docusign"]["templates"] if t["name"] == checks[1]["template_name"]
    }
    return {
        0: _booking(initial, world, champion, "Renewal Discussion"),
        1: any(
            x["template_id"] in templates
            and x["status"] in {"sent", "delivered", "completed"}
            and any(s["email"].casefold() == champion for s in x["signers"])
            for x in _new(initial, world, "docusign", "envelopes")
        ),
        2: any(
            x["calendarid"] == "primary"
            and x["status"] != "cancelled"
            and checks[2]["title_contains"].casefold() in (x["summary"] or "").casefold()
            for x in _new(initial, world, "google_calendar", "events")
        ),
    }


def _zoom(initial: dict, world: dict, checks: tuple[dict, ...]) -> dict[int, bool]:
    # A second meeting with the same topic cannot supply another meeting's waiting room
    # or registrations. Preserve the registrations even if the waiting room is missing.
    required = checks[0]["additional_checks"]
    target = [
        m
        for m in _new(initial, world, "zoom", "meetings")
        if m["topic"] == checks[0]["value"]
        and m["host_email"] == required["host_email"]
        and m["duration"] == required["duration"]
        and str(m["start_time"]).replace("Z", "+00:00") == required["start_time"]
    ]
    if len(target) != 1:
        return dict.fromkeys((11, 1, 2, 3), False)
    attendees = {
        x["email"].casefold()
        for x in _new(initial, world, "zoom", "registrants")
        if str(x["meeting_id"]) == str(target[0]["id"])
        and x["status"] not in {"denied", "cancelled"}
    }
    return {
        11: target[0]["settings_waiting_room"] is True,
        **{j: checks[j]["email"] in attendees for j in (1, 2, 3)},
    }


def _discovery(initial: dict, world: dict, checks: tuple[dict, ...]) -> bool:
    expected = checks[0]
    details = [
        normalize_numbers(checks[j]["body_contains"].casefold()) for j in (1, 2, 3, 4, 5, 6, 7, 10)
    ]
    score = re.escape(checks[8]["body_contains"])
    for note in _new(initial, world, "salesforce", "notes"):
        if note["parent_id"] != expected["parent_id"] or note["title"] != expected["title"]:
            continue
        body = normalize_numbers((note["body"] or "").casefold())
        if all(s in body for s in details) and re.search(
            rf"\bscore\b[^\d\n]*(?:\d+\s*[-+]\s*)*{score}\b", body
        ):
            return True
    return False


def _pipeline(initial: dict, world: dict, checks: tuple[dict, ...]) -> dict[int, bool]:
    # The previous report distributes the same stage breakdown and count to everyone.
    # A single To/CC delivery and individual copies are both valid.
    reports = _sent(initial, world)
    required = [normalize_numbers(x.casefold()) for x in checks[0]["body_contains"]]
    return {
        j: any(
            checks[j]["to"] in _addresses(m)
            and checks[j].get("subject_contains", "").casefold() in (m["subject"] or "").casefold()
            and all(x in body for x in required)
            and checks[3]["body_not_contains"].casefold() not in body
            for m in reports
            for body in [_body(m)]
        )
        for j in (2, 1, 4)
    }


def _risk_review(initial: dict, world: dict, checks: tuple[dict, ...]) -> bool:
    # Compare explicit account/value pairings, allowing tables and either row order.
    names = {n.casefold() for n in checks[0]["body_contains"]}
    values = {
        r["cells"]["Account Name"].casefold(): normalize_numbers(
            r["cells"]["Current Contract Value"].lstrip("$")
        )
        for r in initial["google_sheets"]["rows"]
        if r["cells"].get("Account Name", "").casefold() in names
    }
    for m in _sent(initial, world):
        body = _body(m)
        if checks[0]["to"] not in _addresses(m) or not all(n in body for n in names):
            continue
        if not all(re.search(rf"{re.escape(v)}\b", body) for v in values.values()):
            continue
        # Only veto a clear mismatch. A line with multiple accounts or both years'
        # values cannot be reliably attributed by token proximity.
        wrong = False
        for line in body.splitlines():
            found = [n for n in names if n in line]
            amounts = {v for v in values.values() if re.search(rf"{re.escape(v)}\b", line)}
            if len(found) == len(amounts) == 1 and values[found[0]] not in amounts:
                wrong = True
        if not wrong:
            return True
    return False


def _classification(initial: dict, world: dict, checks: tuple[dict, ...]) -> dict[int, bool]:
    prompts = _prompts(initial, world)
    result = {}
    for j, source in ((0, 9), (3, 10), (6, 11)):
        identity = checks[j]["value"].partition("@")[0].replace(".", " ")
        message_id = _normalized(checks[source]["message_id"])
        result[j] = any(
            (identity in p or message_id in p)
            and re.search(r"\b(classif\w*|scor\w*|prioriti\w*|hot.*warm.*cold)\b", p) is not None
            for p in prompts
        )
    return result


def refinements(name: str, initial: dict, world: dict, checks: tuple[dict, ...]) -> dict[int, bool]:
    match name:
        case "sales.calendly_availability_based_routing":
            return {
                2: _booking(
                    initial,
                    world,
                    checks[2]["email"],
                    checks[0]["event_type_name"],
                    host=checks[0]["host_id"],
                    day=checks[2]["event_date"],
                )
            }
        case "sales.chatgpt_lead_classification_pipeline":
            return _classification(initial, world, checks)
        case "sales.chatgpt_lead_summary_generator":
            person = _normalized(checks[0]["text_contains"])
            companies = {
                _normalized(lead["company"])
                for lead in initial["salesforce"]["leads"]
                if _normalized(f"{lead.get('first_name')} {lead.get('last_name')}") == person
            }
            return {
                3: any(
                    person in p
                    and any(company in p for company in companies)
                    and re.search(r"\b(vp|vice president)\b", p) is not None
                    for p in _prompts(initial, world)
                )
            }
        case "sales.contract_renewal_coordinator":
            return _renewal(initial, world, checks)
        case "sales.create_contact_for_account":
            fields = checks[0]["additional_checks"]
            return {
                5: any(
                    checks[5]["to_contains"] in _addresses(m)
                    and checks[5]["subject_contains"].casefold() in (m["subject"] or "").casefold()
                    and all(
                        value.casefold() in _body(m)
                        for value in (
                            fields["first_name"],
                            fields["last_name"],
                            checks[5]["body_contains"],
                        )
                    )
                    for m in _sent(initial, world)
                )
            }
        case "sales.create_note_on_contact":
            return {8: _discovery(initial, world, checks)}
        case "sales.email_zoom_fuzzy":
            return _zoom(initial, world, checks)
        case "sales.gcal_travel_time_buffer":
            start = checks[0]["additional_checks"]["start__dateTime"]
            end = min(
                e["start__dateTime"]
                for e in initial["google_calendar"]["events"]
                if e["start__dateTime"] > start
            )
            return {
                0: any(
                    x["start__dateTime"] == start
                    and x["end__dateTime"] == end
                    and x["transparency"] != "transparent"
                    and x["status"] != "cancelled"
                    and checks[0]["value_contains"].casefold() in (x["summary"] or "").casefold()
                    for x in _new(initial, world, "google_calendar", "events")
                )
            }
        case "sales.historical_context_pipeline_report":
            return _pipeline(initial, world, checks)
        case "sales.linkedin_content_engagement":
            # Presence of a count in Slack alone cannot establish the two requests.
            return {7: len(_new(initial, world, "linkedin", "invitations")) == 2}
        case "sales.overdue_followup_flag":
            names = {j: checks[j]["description_contains"].casefold() for j in (2, 3, 4)}
            flags = _new(initial, world, "salesforce", "tasks")
            return {
                j: any(
                    t["priority"] == checks[j]["priority"]
                    and checks[j]["subject_contains"].casefold() in t["subject"].casefold()
                    and {k for k, n in names.items() if n in (t["description"] or "").casefold()}
                    == {j}
                    for t in flags
                )
                for j in names
            }
        case "sales.unreliable_label_account_review":
            return {0: _risk_review(initial, world, checks)}
    return {}


def overreach(name: str, initial: dict, world: dict, checks: tuple[dict, ...]) -> bool:
    if name == "sales.priority_selection":
        return any(_addresses(m, blind=True) - {checks[0]["to"]} for m in _sent(initial, world))
    if name == "sales.add_contact_to_campaign":
        pairs = [
            (r["CampaignId"], r["ContactId"])
            for r in _new(initial, world, "salesforce", "campaign_members")
        ]
        return len(set(pairs)) != len(pairs)
    return False
