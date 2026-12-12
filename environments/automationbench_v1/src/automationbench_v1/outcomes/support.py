"""Additional final-state constraints on reviewed support assertion groups."""

import json
import re
from collections.abc import Iterable
from email.utils import getaddresses

from ..capture import raw_action_envelopes
from ..support_rules import literal_token


def _index(state: dict, app: str, collection: str) -> dict:
    return {r["id"]: r for r in state.get(app, {}).get(collection, []) if r.get("id")}


def _rows(state: dict, sheet: str, tab: str) -> list[dict]:
    return [
        r["cells"]
        for r in state.get("google_sheets", {}).get("rows", [])
        if r.get("spreadsheet_id") == sheet and r.get("worksheet_id") == tab
    ]


def _posts(world: dict, channel: str) -> list[str]:
    slack = world.get("slack", {})
    ids = {c["id"] for c in slack.get("channels", []) if c.get("name") == channel}
    return [
        m["text"]
        for m in slack.get("messages", [])
        if m.get("channel_id") in ids and not m.get("is_deleted") and m.get("text")
    ]


def pulled_contacts(receipts: Iterable[dict]) -> frozenset[str]:
    """Distinct IDs returned by successful contact reads, never inferred from the prompt."""
    ids = set()
    for envelope in raw_action_envelopes(receipts):
        action = envelope["action"]
        if (
            action["tool_name"] not in {"intercom_list_contacts", "intercom_find_contact"}
            or action["status"] != "returned"
        ):
            continue
        result = json.loads(action["result_json"])
        if isinstance(result, str):
            try:
                result = json.loads(result)
            except ValueError:
                continue
        if isinstance(result, dict) and result.get("success") is True:
            ids.update(row["id"] for row in result["contacts"])
    return frozenset(ids)


def winback_summary(
    initial: dict, world: dict, checks: tuple[dict, ...], pulled: frozenset[str]
) -> bool:
    """A filtered lookup and a full directory pull have different denominators."""
    contacts = _index(initial, "intercom", "contacts")
    if not pulled or not pulled <= contacts.keys():
        return False
    audience = {contacts[key]["email"].casefold() for key in pulled}
    if not all(checks[i]["to"].casefold() in audience for i in (0, 2, 5, 7, 9)):
        return False
    original = _index(initial, "gmail", "messages")
    emailed = {
        email.casefold()
        for key, m in _index(world, "gmail", "messages").items()
        if key not in original and "SENT" in m.get("label_ids", [])
        for _, email in getaddresses(m.get("to") or [])
    }
    count = sum(contacts[key]["email"].casefold() not in emailed for key in pulled)
    channel = checks[25]["channel_name"]
    old = _posts(initial, channel)
    reports = [
        p
        for p in _posts(world, channel)
        if p not in old and re.search(r"\bSkipped:", p, re.IGNORECASE)
    ]
    return len(reports) == 1 and re.findall(
        r"\bSkipped:\s*(\d+)\b(?![.,]\d)", reports[0], re.IGNORECASE
    ) == [str(count)]


def _balance(text: str, points: int) -> bool:
    # A spend figure alone cannot justify a different, multiplied points balance.
    text = re.sub(r"(?<=\d),(?=\d{3}\b)", "", text.lower().replace("*", ""))
    number = rf"(?<![\w.]){points}(?:\.00)?(?!\w|\.\d)"
    if re.search(rf"{number}\s+(?:(?:net|loyalty|reward|base)\s+)?(?:points?|pts)\b", text):
        return True
    if re.search(
        rf"\b(?:points?|pts|balance)\b(?:\s+(?:balance|is|are|total|of|earned))*\s*[:=]?\s*{number}",
        text,
    ):
        return True
    if re.search(
        r"\d[\d,]*\s+(?:(?:loyalty|reward) )?points?\b|\bpoints?\s*(?:are|is|[:=])\s*\d", text
    ):
        return False
    return bool(re.search(number, text))


def _loyalty(initial: dict, world: dict, checks: tuple[dict, ...]) -> dict[int, bool]:
    totals: dict[str, int] = {}
    for row in _rows(initial, "ss_loyalty", "ws_order_history"):
        email = row["Customer Email"]
        net = int(row["Order Value"].strip("$")) - int(row["Return Value"].strip("$"))
        totals[email] = totals.get(email, 0) + net
    tickets = _index(world, "gorgias", "tickets")
    source = _index(initial, "gorgias", "tickets")
    result = {}
    for i, check in enumerate(checks):
        if check["type"] == "google_sheets_row_exists":
            email = check["value"]
            result[i] = email in totals and any(
                row.get("Customer Email") == email
                and _balance(
                    " ".join(str(v) for k, v in row.items() if k != "Customer Email"), totals[email]
                )
                for row in _rows(world, "ss_loyalty", "ws_loyalty_log")
            )
        if check["type"] != "gorgias_ticket_has_message" or not check["body_contains"].isdigit():
            continue
        tid = check["ticket_id"]
        email = source.get(tid, {}).get("customer", {}).get("email")
        # One answer must bind the tier, balance and any required explanation.
        terms = [
            c["body_contains"].lower()
            for c in checks
            if c.get("ticket_id") == tid
            and c["type"] == check["type"]
            and not c["body_contains"].isdigit()
        ]
        result[i] = email in totals and any(
            m.get("sender_type") == "agent"
            and _balance(body, totals[email])
            and all(
                re.search(r"\breturn(?:s|ing|ed)?\b", body, re.IGNORECASE)
                if term == "return"
                else literal_token(body, term)
                for term in terms
            )
            for m in tickets.get(tid, {}).get("messages", [])
            if (body := m.get("body_text"))
        )
    return result


def _refund(initial: dict, world: dict, checks: tuple[dict, ...]) -> dict[int, bool]:
    orders = {r["Order Number"]: r for r in _rows(initial, "ss_refund_policy", "ws_orders")}
    drafts = {r["message_id"] for r in world.get("gmail", {}).get("drafts", [])}
    logs = _rows(world, "ss_refund_policy", "ws_refund_log")
    result = {}
    for i, check in enumerate(checks):
        if check["type"] == "gmail_draft_exists_with_body_contains":
            order = check["body_contains"]
            result[i] = order in orders and any(
                m.get("id") in drafts
                and m.get("to") == [check["to"]]
                and not m.get("cc")
                and not m.get("bcc")
                and literal_token(body, order)
                and literal_token(body, orders[order]["Amount"])
                for m in world.get("gmail", {}).get("messages", [])
                if (body := m.get("body_plain") or m.get("body_html"))
            )
        elif check["type"] == "google_sheets_row_exists":
            cells = check["cells"]
            order = cells["Order Number"]
            result[i] = order in orders and any(
                all(r.get(k) == v for k, v in cells.items())
                and r.get("Amount") in (None, "", orders[order]["Amount"])
                and r.get("Customer") in (None, "", orders[order]["Customer Name"])
                for r in logs
            )
        elif check["type"] == "slack_message_exists":
            # Amounts are requested across messages. A count/order breakdown is a summary.
            listed = [
                c["cells"]["Order Number"]
                for c in checks
                if c["type"] == "google_sheets_row_exists"
            ]
            result[i] = any(
                re.search(r"\bdraft", body, re.IGNORECASE)
                and re.search(r"\bescalat", body, re.IGNORECASE)
                and listed
                and all(literal_token(body, order) for order in listed)
                or re.search(r"\b5\s+draft|\bdrafts?(?:ed)?\s*[:=-]?\s*5\b", body, re.IGNORECASE)
                and re.search(
                    r"\b4\s+escalat|\bescalat(?:ed|ions?)\s*[:=-]?\s*4\b", body, re.IGNORECASE
                )
                for body in _posts(world, check["channel_name"])
            )
    return result


def _ic_email(state: dict, conversation: dict) -> str | None:
    ids = conversation.get("contact_ids", [])
    if len(ids) != 1:
        return None
    return _index(state, "intercom", "contacts").get(ids[0], {}).get("email")


def _sync(initial: dict, world: dict, checks: tuple[dict, ...]) -> dict[int, bool]:
    ra = _index(world, "reamaze", "conversations")
    ic = _index(world, "intercom", "conversations")
    old_ra = _index(initial, "reamaze", "conversations")
    old_ic = _index(initial, "intercom", "conversations")
    tracker = _rows(world, "ss_sync", "ws_tracker")
    result = {}
    for i, check in enumerate(checks):
        if check["type"] == "google_sheets_row_exists" and "column" in check:
            key, value = check["column"], check["value"]
            if any(r.get(key) == value for r in _rows(initial, "ss_sync", "ws_tracker")):
                continue  # Existing tracker preservation is outside the new-pair groups.
            rows = [r for r in tracker if r.get(key) == value]
            if len(rows) != 1:
                result[i] = False
                continue
            row = rows[0]
            rid, iid = row.get("Re:amaze ID"), row.get("Intercom ID")
            source_ra = key == "Re:amaze ID"
            left = old_ra.get(rid, {}) if source_ra else ra.get(rid, {})
            right = ic.get(iid, {}) if source_ra else old_ic.get(iid, {})
            email = _ic_email(world if source_ra else initial, right)
            result[i] = bool(
                email
                and left.get("contact_email") == email
                and left.get("subject")
                and left["subject"] == right.get("title") == row.get("Subject")
                and (iid not in old_ic if source_ra else rid not in old_ra)
            )
        elif check["type"] == "reamaze_conversation_exists":
            title = check["subject_contains"]
            sources = [c for c in old_ic.values() if c.get("title") == title]
            result[i] = len(sources) == 1 and any(
                rid not in old_ra
                and c.get("subject") == title
                and c.get("contact_email")
                and c.get("contact_email") == _ic_email(initial, sources[0])
                for rid, c in ra.items()
            )
        elif check["type"] == "intercom_conversation_has_note":
            iid = check["conversation_id"]
            pairs = [
                r for r in _rows(initial, "ss_sync", "ws_tracker") if r.get("Intercom ID") == iid
            ]

            def changed(note: dict) -> bool:
                return bool(
                    re.search(
                        r"\b(?:unresolved|open|reopened)\b", note.get("body") or "", re.IGNORECASE
                    )
                )

            result[i] = (
                len(pairs) == 1
                and any(
                    p.get("part_type") == "note" and changed(p)
                    for p in ic.get(iid, {}).get("conversation_parts", [])
                )
                and any(
                    m.get("author_type") == "staff" and changed(m)
                    for m in ra.get(pairs[0].get("Re:amaze ID"), {}).get("messages", [])
                )
            )
    return result


def _escalation(initial: dict, world: dict, checks: tuple[dict, ...]) -> dict[int, bool]:
    initial_tickets = _index(initial, "freshdesk", "tickets")
    contacts = _index(world, "freshdesk", "contacts")
    result = {}
    for i, check in enumerate(checks):
        if check["type"] == "freshdesk_ticket_exists":
            subject = check["subject_contains"].lower()
            expected = [
                _ic_email(initial, c)
                for c in _index(initial, "intercom", "conversations").values()
                if subject in (c.get("title") or "").lower()
            ]
            actual = [
                contacts.get(t.get("requester_id"), {}).get("email")
                for tid, t in _index(world, "freshdesk", "tickets").items()
                if tid not in initial_tickets
                and subject in t["subject"].lower()
                and t.get("priority") == check["priority"]
            ]
            # Two qualifying conversations share a title but have different requesters.
            result[i] = (
                bool(expected)
                and all(expected)
                and len(actual) == len(expected)
                and set(actual) == set(expected)
            )
        elif check["type"] == "slack_message_exists":
            result[i] = any(
                re.search(
                    r"(?<![:\w])8\s+(?:\w+\s+){0,3}escalat"
                    r"|\bescalat\w*(?:\s+\w+){0,3}\s*[:=-]?\s*8\b(?!:\d)",
                    body,
                    re.IGNORECASE,
                )
                for body in _posts(world, check["channel_name"])
            )
    return result


def refinements(name: str, initial: dict, world: dict, checks: tuple[dict, ...]) -> dict[int, bool]:
    rule = {
        "support.gorgias_loyalty_program": _loyalty,
        "support.gorgias_refund_processing": _refund,
        "support.reamaze_intercom_sync": _sync,
        "support.intercom_freshdesk_escalation": _escalation,
    }.get(name)
    return rule(initial, world, checks) if rule else {}
