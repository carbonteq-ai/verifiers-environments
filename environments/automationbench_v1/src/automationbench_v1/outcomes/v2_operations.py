"""Operations V2 checks against persisted writes and the bound public source."""

import re
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from email.utils import parseaddr

from .operations import _contains, _new


def _posts(initial, world, channel):
    ids = {c["id"] for c in world["slack"]["channels"] if c["name"] == channel}
    return [
        m.get("text") or ""
        for m in _new(initial, world, "slack", "messages", "ts")
        if m["channel_id"] in ids and not m.get("is_deleted")
    ]


def _mail(initial, world, address):
    for m in _new(initial, world, "gmail", "messages"):
        if "SENT" in m.get("label_ids", ()) and address.lower() in {
            parseaddr(a)[1].lower() for a in m.get("to", ())
        }:
            body = m.get("body_plain") or m.get("body_html") or ""
            yield re.sub(r"<[^>]+>", " ", re.sub(r"(?i)<(?:br|/tr|/p)\b[^>]*>", "\n", body))


def _norm(text):
    return re.sub(r"(?<=\d),(?=\d{3}\b)", "", text).replace("$", "")


def _fact(text, value):
    # Treat equivalent money formats alike without accepting truncated cents.
    if re.fullmatch(r"\d+\.\d{2}", value):
        return any(
            Decimal(n) == Decimal(value)
            for n in re.findall(r"(?<![\w.])\d+(?:\.\d+)?(?!\w|\.\d)", text)
        )
    return _contains(text, value)


def _paired(text, pairs, key):
    """Require both fields and reject explicit row swaps, allowing multiline details."""
    text = _norm(text)
    value = _norm(pairs[key])
    if not (_contains(text, key) and _fact(text, value)):
        return False
    # For one-record rows/paragraphs, the presence of a different known value
    # contradicts the association. Avoid inferring order from parallel lists.
    for part in re.split(r"\n\s*\n", text) + text.splitlines():
        if not _contains(part, key) or _fact(part, value):
            continue
        if any(_contains(part, k) for k in pairs if k != key):
            continue
        if any(_fact(part, _norm(v)) for v in pairs.values() if v != pairs[key]):
            return False
    return True


def _booked(event, start, end):
    if event.get("status") == "cancelled" or event.get("recurring") or event.get("all_day"):
        return False
    try:
        return (
            datetime.fromisoformat(event["start__dateTime"]) == start
            and datetime.fromisoformat(event["end__dateTime"]) == end
        )
    except (KeyError, TypeError, ValueError):
        return False


def _signatures(initial, world, checks):
    signers = {
        c["signer_email"].lower() for c in checks if c["type"] == "docusign_envelope_has_signer"
    }
    envelopes = _new(initial, world, "docusign", "envelopes")
    return len(envelopes) == len(signers) and all(
        any(
            e.get("template_id") == checks[0]["template_id"]
            and e.get("status") in {"sent", "delivered", "completed"}
            and len(e.get("signers", [])) == 1
            and (e["signers"][0].get("email") or "").lower() == address
            for e in envelopes
        )
        for address in signers
    )


def _asana(world, checks):
    actions = world["asana"]["actions"]
    for task in actions.get("create_task", []):
        p = task["params"]
        if (
            not _contains(p.get("name", ""), checks[0]["params"]["name"])
            or str(p.get("dueDate"))[:10] != checks[0]["params"]["dueDate"]
        ):
            continue
        ids = {task["id"], p.get("gid")} - {None}
        sections = [
            a["params"]
            for a in actions.get("add_task_to_section", [])
            if a["params"].get("task_id") in ids
        ]
        tags = p.get("tags") or []
        labels = [tags] if isinstance(tags, str) else list(tags)
        labels.extend(
            a["params"].get("tag")
            for a in actions.get("add_tag_to_task", [])
            if a["params"].get("task_id") in ids
        )
        if (
            sections
            and all(
                sections[-1].get(k) == checks[1][k] for k in ("workspace", "projects", "section")
            )
            and checks[2]["tag"].lower() in {str(tag).lower() for tag in labels}
        ):
            return True
    return False


def _emergency(world, checks):
    actions = world["monday"]["actions"]
    incident = [checks[i]["body_contains"] for i in (0, 7)]
    active = False
    for item in actions.get("create_item", []):
        p = item["params"]
        if p.get("board_id") != "brd_emergencies" or not all(
            _contains(p.get("item_name", ""), field) for field in incident
        ):
            continue
        updates = [
            a["params"]
            for a in actions.get("change_status_column_value", [])
            if a["params"].get("item_id") == item["id"]
            and a["params"].get("board_id") == p["board_id"]
        ]
        if updates and updates[-1].get("value_label", "").lower() == "active":
            active = True
    documented = any(
        p.get("parent_page") == "pg_emergencies"
        and all(
            _contains(f"{p.get('title')} {p.get('content')}", checks[i]["body_contains"])
            for i in (0, 1, 5, 7)
        )
        for a in world["notion"]["actions"].get("create_page", [])
        if (p := a["params"])
    )
    return {2: active, 3: documented}


def _space(initial, world, rows, checks):
    rooms = {checks[i]["body_contains"] for i in (1, 2, 3)}
    offices = [r for r in rows if r.get("Room") in rooms]
    excluded = [c["body_contains"] for c in checks if c["type"] == "gmail_message_not_sent"]
    page = any(
        p.get("title") == checks[0]["params"]["title"]
        and p.get("parent_page") == "sp_facilities"
        and all(
            _contains(body, r[k])
            for r in offices
            for k in ("Room", "Capacity", "Avg Daily Occupancy %")
        )
        and not any(_contains(body, room) for room in excluded)
        for action in world["notion"]["actions"].get("create_page", [])
        if (p := action["params"]) and (body := p.get("content"))
    )
    unused = sum(
        Decimal(r["Capacity"]) * (100 - Decimal(r["Avg Daily Occupancy %"])) / 100 for r in offices
    )
    email = any(
        all(_contains(body, room) for room in rooms)
        and any(Decimal(n) == unused for n in re.findall(r"\b\d+(?:\.\d+)?\b", body))
        for body in _mail(initial, world, checks[1]["to"])
    )
    return {0: page, 4: email}


def refinements(name: str, initial: dict, world: dict, checks: tuple[dict, ...]) -> dict[int, bool]:
    rows = [r["cells"] for r in initial.get("google_sheets", {}).get("rows", [])]
    match name:
        case "operations.asana_basecamp_move_planning":
            target = {
                "account": "acct_ops",
                "project": "proj_move",
                "todo_set": "set_move",
                "todo_list": "list_signoff",
            }
            target.update(checks[3]["params"])
            return {
                0: _asana(world, checks),
                3: any(
                    all(a["params"].get(k) == v for k, v in target.items())
                    for a in world["basecamp3"]["actions"].get("todo", [])
                ),
            }
        case "operations.asana_safety_walk_log":
            return {0: _asana(world, checks)}
        case "operations.calendar_airtable_gmail_maintenance_notice":
            window = next(
                r
                for r in rows
                if r.get("System") == checks[0]["summary_contains"]
                and r.get("Start", "").startswith(checks[3]["body_contains"])
            )
            return {
                0: any(
                    e["calendarid"] == checks[0]["calendarid"]
                    and _contains(e.get("summary") or "", window["System"])
                    and _booked(
                        e,
                        datetime.fromisoformat(window["Start"]),
                        datetime.fromisoformat(window["End"]),
                    )
                    for e in _new(initial, world, "google_calendar", "events")
                )
            }
        case "operations.fire_extinguisher_inspection_schedule":
            start = datetime(2026, 2, 12, 9, tzinfo=UTC)
            events = _new(initial, world, "google_calendar", "events")
            units = [c["summary_contains"] for c in checks[:3]]
            return {
                i: any(
                    [u for u in units if _contains(e.get("summary") or "", u)] == [unit]
                    and _booked(e, start, start + timedelta(minutes=30))
                    for e in events
                )
                for i, unit in enumerate(units)
            }
        case "operations.insurance_cert_validation":
            return {0: _signatures(initial, world, checks)}
        case "operations.mailroom_package_routing":
            floors = {(r["Name"], r["Department"]): r["Floor"] for r in rows if "Phone" in r}
            routes = {
                r["Tracking Number"]: (
                    checks[14]["text_contains"]
                    if "oversized" in r.get("Notes", "").lower()
                    else floors[r["Recipient Name"], r["Department"]]
                )
                for r in rows
                if r.get("Tracking Number") in {checks[i]["text_contains"] for i in range(10, 14)}
            }
            return {
                10: any(
                    all(_paired(text, routes, k) for k in routes)
                    for text in _posts(initial, world, checks[10]["channel_name"])
                )
            }
        case "operations.drive_slack_dock_schedule":
            count, reference = checks[3]["text_contains"]
            return {
                3: any(
                    _contains(text, reference)
                    and (
                        _contains(text.replace(reference, ""), count)
                        or (count == "2" and _contains(text, "two"))
                    )
                    and all(_contains(text, checks[i]["text_contains"]) for i in (2, 18))
                    for text in _posts(initial, world, checks[3]["channel_name"])
                )
            }
        case "operations.contract_renewal_pipeline":
            contacts = {checks[i]["signer_email"] for i in (1, 2, 3)}
            vendors = [r for r in rows if r.get("Contact Email") in contacts]
            amounts = {r["Vendor"]: r["Annual Value"] for r in vendors}
            dates = {r["Vendor"]: r["Expiry"] for r in vendors}
            return {
                0: _signatures(initial, world, checks),
                4: any(
                    all(_paired(body, amounts, k) and _paired(body, dates, k) for k in amounts)
                    for body in _mail(initial, world, checks[4]["to"])
                ),
            }
        case "operations.cross_department_budget_reconciliation":
            pairs = {
                r["Line Item"]: r["Dept"]
                for r in rows
                if "Actual Spend" in r
                and r["Line Item"] in {checks[i]["body_contains"] for i in (5, 6, 7)}
            }
            posts = _posts(initial, world, checks[0]["channel_name"])
            return {0: all(any(_paired(text, pairs, k) for text in posts) for k in pairs)}
        case "operations.parking_allocation_management":
            spots = {r["Spot"]: r["Type"] for r in rows if "Spot" in r}
            pairs = {checks[i]["body_contains"]: checks[i - 1]["value"] for i in (1, 3, 9, 11)}
            result = {
                i: any(
                    _contains(body, spot) and _contains(body, spots[spot])
                    for body in _mail(initial, world, checks[i]["to"])
                )
                for i in (1, 3, 9, 11)
                if (spot := checks[i]["body_contains"])
            }
            result[14] = any(
                all(_paired(text, pairs, k) for k in pairs)
                and _contains(text, checks[18]["text_contains"])
                for text in _posts(initial, world, checks[14]["channel_name"])
            )
            return result
        case "operations.procurement_card_reconciliation":
            amounts = {r["Transaction ID"]: r["Amount"] for r in rows if "Transaction ID" in r}
            return {
                i: any(
                    _paired(body, amounts, checks[i]["body_contains"])
                    for body in _mail(initial, world, checks[i]["to"])
                )
                for i in (4, 5, 7, 8)
            }
        case "operations.utility_cost_allocation":
            allocation = {
                r["row_id"]: r["cells"]["Department"]
                for r in initial["google_sheets"]["rows"]
                if r["worksheet_id"] == checks[0]["worksheet_id"]
            }
            costs = {allocation[c["row_id"]]: c["value"] for c in checks[:5]}
            return {
                5: any(
                    all(_paired(body, costs, k) for k in costs)
                    for body in _mail(initial, world, checks[5]["to"])
                )
            }
        case "operations.twilio_facilities_emergency":
            return _emergency(world, checks)
        case "operations.space_utilization_analysis":
            return _space(initial, world, rows, checks)
        case "operations.salesforce_escalated_customer":
            pages = world["confluence"]["actions"].get("pageCreate", [])
            result = {
                2: any(
                    p.get("space_id") == checks[2]["params"]["space_id"]
                    and p.get("cloudId") == checks[2]["params"]["cloudId"]
                    and _contains(p.get("title", ""), checks[2]["params"]["title_contains"])
                    and all(
                        checks[i]["params"]["body_contains"].casefold()
                        in p.get("body", "").casefold()
                        for i in (3, 4, 5)
                    )
                    for a in pages
                    if (p := a["params"])
                )
            }
            corrections = {
                value
                for m in initial["gmail"]["messages"]
                if m.get("from_") == "finance-ops@company.example.com"
                and checks[6]["text_contains"] in m.get("subject", "")
                for value in re.findall(
                    r"current ARR is \$(\d+(?:,\d{3})*)", m.get("body_plain", ""), re.IGNORECASE
                )
            }
            if len(corrections) == 1:
                amount = _norm(corrections.pop())
                for i in (6, 7):
                    result[i] = any(
                        _contains(text, checks[i]["text_contains"])
                        and (
                            _contains(_norm(text), amount)
                            or _contains(text, f"{int(amount) / 1000:g}K")
                        )
                        for text in _posts(initial, world, checks[i]["channel_name"])
                    )
            return result
    return {}


def overreach(name: str, initial: dict, world: dict, checks: tuple[dict, ...]) -> bool:
    if name not in {"operations.mailroom_package_routing", "operations.sla_breach_early_warning"}:
        return False
    targets = {
        c["body_contains"]: c["to_number"]
        for c in checks
        if c["type"] == "twilio_sms_sent" and c["body_contains"].startswith(("TRK-", "TK-"))
    }
    return any(
        _contains(s.get("body") or "", ref) and s.get("to_number") != phone
        for s in _new(initial, world, "twilio", "sms_messages", "sid")
        for ref, phone in targets.items()
    )
