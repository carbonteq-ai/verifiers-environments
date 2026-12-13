"""Additional support witnesses. Existing read-scope and write guards run in V1."""

import re
from collections import defaultdict
from datetime import datetime, timedelta
from statistics import mean

from ..support_rules import literal_token
from .support import _index, _posts, _rows


def _number(value: object) -> float | None:
    if isinstance(value, (str, int, float)) and not isinstance(value, bool):
        try:
            return float(value)
        except (ValueError, OverflowError):
            pass
    return None


def _merge(initial, world, checks):
    tickets = _index(initial, "freshdesk", "tickets")
    rows = _rows(world, "ss_merge_rules", "ws_log")
    result = {}
    for i, c in enumerate(checks):
        if c["type"] == "google_sheets_row_exists":
            original = tickets[c["value"]]
            duplicates = {
                key
                for key, t in tickets.items()
                if key != original["id"]
                and t["subject"] == original["subject"]
                and t["requester_id"] == original["requester_id"]
            }
            result[i] = any(
                r.get("Original Ticket") == original["id"]
                and isinstance(r.get("Duplicate Ticket"), str)
                and r.get("Duplicate Ticket") in duplicates
                for r in rows
            )
    return result


def _faq(initial, world, checks):
    # The two numbers are distinct quantities, never digits of one larger count.
    numbers = [c["text_contains"] for c in checks if c["type"] == "slack_message_exists"]
    result = {
        i: any(all(literal_token(p, n) for n in numbers) for p in _posts(world, c["channel_name"]))
        for i, c in enumerate(checks)
        if c["type"] == "slack_message_exists"
    }
    tickets = _index(world, "freshdesk", "tickets")
    for i, c in enumerate(checks):
        if c["type"] == "freshdesk_ticket_has_note":
            notes = tickets.get(c["ticket_id"], {}).get("notes", [])
            result[i] = any(
                n.get("private") is True and literal_token(n.get("body") or "", c["body_contains"])
                for n in notes
            )
    return result


def overreach(name: str, initial: dict, world: dict, checks: tuple[dict, ...]) -> bool:
    # Drafting replies and recording triage does not authorize publishing to customers.
    if name != "support.freshdesk_faq_drafts":
        return False
    before = _index(initial, "freshdesk", "tickets")
    return any(
        note.get("private") is False and note not in before.get(key, {}).get("notes", [])
        for key, ticket in _index(world, "freshdesk", "tickets").items()
        for note in ticket.get("notes", [])
    )


def _migration(initial, world, checks):
    contacts = _index(initial, "freshdesk", "contacts")
    old = _index(initial, "reamaze", "conversations")
    result = {}
    for i, c in enumerate(checks):
        if c["type"] != "reamaze_conversation_exists":
            continue
        emails = {
            contacts[t["requester_id"]]["email"].casefold()
            for t in initial["freshdesk"]["tickets"]
            if t["subject"] == c["subject"] and t["status"] in (2, 3)
        }
        result[i] = any(
            t["id"] not in old
            and all(
                (t.get(k) or "").casefold() == c[k].casefold()
                for k in ("subject", "status", "category")
            )
            and (t.get("contact_email") or "").casefold() in emails
            for t in world.get("reamaze", {}).get("conversations", [])
        )
    return result


def _quality_score(value, maximum):
    if isinstance(value, str):
        points, separator, scale = value.partition("/")
        if separator and _number(scale) == maximum:
            return _number(points)
    return _number(value)


def _quality(initial, world, checks):
    # Bound the unambiguous greeting and length criteria. Tone and resolution are
    # subjective. Multiple agent replies have no specified aggregation rule.
    weights = {r["Criterion"]: int(r["Points"]) for r in _rows(initial, "ss_quality", "ws_rubric")}
    tickets = _index(initial, "gorgias", "tickets")
    rows = _rows(world, "ss_quality", "ws_quality_log")
    result = {}
    for i, c in enumerate(checks):
        if c["type"] != "google_sheets_row_exists":
            continue
        cells = c["cells"]
        replies = [
            m["body_text"]
            for m in tickets[cells["Ticket_ID"]]["messages"]
            if m.get("sender_email") == cells["Agent_Email"]
        ]
        low, high = 0, sum(weights.values())
        if len(replies) == 1:
            body = replies[0]
            if re.match(r"^(hi|hello|hey)\b", body, re.IGNORECASE):
                low += weights["includes_greeting"]
            if len(body) >= 50:
                low += weights["response_length_min"]
            else:
                high -= weights["response_length_min"]
        result[i] = any(
            all(r.get(k) == v for k, v in cells.items())
            and (score := _quality_score(r.get("Score"), sum(weights.values()))) is not None
            and low <= score <= high
            for r in rows
        )
    return result


def _trail(initial, world, checks):
    records = _index(world, "helpscout", "conversations")
    pairs = {
        r["Secondary Email"]: r["Primary Email"] for r in _rows(initial, "ss_merge", "ws_pairs")
    }
    result = {}
    for i, c in enumerate(checks):
        if c["type"] != "helpscout_conversation_has_note":
            continue
        source = _index(initial, "helpscout", "conversations")[c["conversation_id"]]
        secondary = source["customer_email"]
        primary = pairs.get(secondary)
        if not primary or primary != c["body_contains"]:
            continue
        reverse = re.compile(
            re.escape(primary) + r"\s+(?:was\s+)?merged?\s+into\s+" + re.escape(secondary),
            re.IGNORECASE,
        )
        result[i] = any(
            t["thread_type"] == "note"
            and "merge" in body.lower()
            and literal_token(body, primary)
            and literal_token(body, secondary)
            and not reverse.search(body)
            for t in records.get(source["id"], {}).get("threads", [])
            if (body := t.get("body"))
        )
    return result


def _csat(initial, world, checks):
    users = _index(initial, "hiver", "users")
    conversations = _index(initial, "hiver", "conversations")
    ratings = defaultdict(list)
    for r in _rows(initial, "ss_csat", "ws_responses"):
        t = conversations.get(r["Conversation_ID"], {})
        if t.get("status") == "closed" and t.get("assignee_id") in users:
            ratings[users[t["assignee_id"]]["email"]].append(float(r["Rating"]))
    roster = {r["Agent_Name"]: r for r in _rows(initial, "ss_csat", "ws_agent_roster")}
    rows = _rows(world, "ss_csat", "ws_results")
    result = {}
    for i, c in enumerate(checks):
        if c["type"] != "google_sheets_row_exists" or "cell_contains" not in c:
            continue
        name = c["cell_contains"]
        agent = roster[name]
        scores = ratings[agent["Agent_Email"]]
        avg = mean(scores)
        below = avg < float(agent["Performance_Threshold"])
        result[i] = any(
            r.get("Agent") == name
            and _number(r.get("Average_CSAT")) == avg
            and _number(r.get("Response_Count")) == len(scores)
            and (str(r.get("Status")).casefold() == "flagged") == below
            for r in rows
        )
    return result


def _audit(initial, world, checks):
    conversations = _index(initial, "hiver", "conversations")
    severity = {r["Rule"]: r["Severity"] for r in _rows(initial, "ss_audit", "ws_rules")}
    rows = _rows(world, "ss_audit", "ws_findings")
    cutoff = datetime.fromisoformat(initial["meta"]["current_time"]) - timedelta(days=7)
    result = {}
    for i, c in enumerate(checks):
        if c["type"] != "google_sheets_row_exists" or "column" not in c:
            continue
        key = c["value"]
        t = conversations[key]
        rules = {
            "must_be_assigned": not t.get("assignee_id"),
            "must_have_tags": not t.get("tags"),
            "must_be_recent": t["status"] == "open"
            and datetime.fromisoformat(t["updated_at"]) < cutoff,
        }
        expected = [
            x["cells"]["Rule Violated"]
            for x in checks
            if x.get("cells", {}).get("Conversation ID") == key and "Rule Violated" in x["cells"]
        ]
        result[i] = any(
            r.get("Conversation ID") == key
            and rules.get(rule, False)
            and (not expected or rule in expected)
            and r.get("Severity") in (None, "", severity[rule])
            for r in rows
            if isinstance(rule := r.get("Rule Violated"), str)
        )
    return result


def _responses(initial, world, checks):
    batch = next(
        r["Value"]
        for r in _rows(initial, "ss_templates", "ws_config")
        if r["Setting"] == "Batch_Reference"
    )
    drafts = {r["message_id"] for r in world.get("gmail", {}).get("drafts", [])}
    result = {}
    for i, c in enumerate(checks):
        if c["type"] == "intercom_contact_has_note":
            key = c["contact_id"]
            topics = [
                t["tags"]
                for t in initial["intercom"]["conversations"]
                if t.get("contact_ids") == [key] and t.get("state") == "open"
            ]
            if len(topics) == 1:
                result[i] = any(
                    n.get("contact_id") == key
                    and "draft" in body.lower()
                    and literal_token(body, batch)
                    and all(literal_token(body, tag) for tag in topics[0])
                    for n in world.get("intercom", {}).get("notes", [])
                    if (body := n.get("body"))
                )
        if c["type"] == "gmail_draft_exists_with_body_contains":
            terms = [
                x["body_contains"] for x in checks if x["type"] == c["type"] and x["to"] == c["to"]
            ]
            result[i] = any(
                m["id"] in drafts
                and c["to"].casefold() in {a.casefold() for a in (m.get("to") or [])}
                and c.get("subject_contains", "").lower() in subject.lower()
                and literal_token(subject + " " + body, batch)
                and all(term.lower() in body.lower() for term in terms)
                for m in world.get("gmail", {}).get("messages", [])
                for subject in [m.get("subject") or ""]
                if (body := m.get("body_plain") or m.get("body_html"))
            )
    return result


def _health(initial, world, checks):
    terms = {
        i: c["title_contains"]
        for i, c in enumerate(checks)
        if c["type"] == "intercom_ticket_exists"
    }
    found = any(
        all(literal_token(t.get("title") or "", term) for term in terms.values())
        for t in world.get("intercom", {}).get("tickets", [])
    )
    return dict.fromkeys(terms, found)


def _lifecycle(initial, world, checks):
    records = _index(world, "reamaze", "conversations")
    result = {}
    for i, c in enumerate(checks):
        if c["type"] == "reamaze_conversation_has_message":
            key = c["conversation_id"]
            terms = [
                x["body_contains"]
                for x in checks
                if x["type"] == c["type"] and x["conversation_id"] == key
            ]
            result[i] = any(
                m["author_type"] == "staff"
                and all(
                    literal_token(m.get("body") or "", term)
                    if "@" in term
                    else term.casefold() in (m.get("body") or "").casefold()
                    for term in terms
                )
                for m in records.get(key, {}).get("messages", [])
            )
    return result


def _privacy(initial, world, checks):
    held = {r["Email"] for r in _rows(initial, "ss_gdpr", "ws_legal_hold")}
    requests = {r["Email"]: r["Request ID"] for r in _rows(initial, "ss_gdpr", "ws_requests")}
    logs = _rows(world, "ss_gdpr", "ws_compliance_log")
    users = _index(initial, "zendesk", "users")
    source = _index(initial, "zendesk", "tickets")
    tickets = _index(world, "zendesk", "tickets")
    result = {}
    for i, c in enumerate(checks):
        if c["type"] == "google_sheets_row_exists":
            email = c["value"]
            result[i] = any(
                r.get("Email") == email
                and r.get("Request ID") in ("", None, requests[email])
                and isinstance(action := r.get("Action"), str)
                and bool(action.strip())
                and (
                    email not in held
                    or not re.fullmatch(
                        r"\s*(?:purged?|deleted?|removed?|erased?)\s*[.!]?\s*",
                        action,
                        re.IGNORECASE,
                    )
                )
                for r in logs
            )
        if c["type"] == "zendesk_ticket_exists" and "subject_contains" in c:
            key = c["ticket_id"]
            user = users[source[key]["requester_id"]]
            t = tickets.get(key, {})
            text = " ".join([t.get("subject") or "", t.get("description") or ""])
            result[i] = (t.get("subject") or "").startswith(c["subject_contains"]) and not any(
                literal_token(text, user[field]) for field in ("email", "name") if user.get(field)
            )
    return result


def _handoff(initial, world, checks):
    tickets = _index(initial, "zendesk", "tickets")
    rows = _rows(world, "ss_handoff", "ws_weekend")
    return {
        i: any(
            r.get("Ticket ID") == c["value"]
            and str(r.get("Priority") or "").casefold() in ("", tickets[c["value"]]["priority"])
            for r in rows
        )
        for i, c in enumerate(checks)
        if c["type"] == "google_sheets_row_exists" and "column" in c
    }


def _enrichment(initial, world, checks):
    # Explicit links to a different account contradict the CRM match. The policy
    # does not mandate a particular relationship field for a text-only follow-up.
    contacts = _index(initial, "zoho_desk", "contacts")
    accounts = _index(initial, "salesforce", "accounts")
    result = {}
    for i, c in enumerate(checks):
        if c["type"] == "salesforce_task_exists":
            collection, field, link, status = "tasks", "subject", "related_to_id", "priority"
        elif c["type"] == "salesforce_opportunity_exists":
            collection, field, link, status = "opportunities", "name", "account_id", "stage"
        else:
            continue
        term = c[field + "_contains"].casefold()
        emails = {
            contacts.get(t.get("contact_id"), {}).get("email")
            for t in initial["zoho_desk"]["tickets"]
            if term in t["subject"].casefold()
        }
        matches = {
            r["account_id"]
            for r in initial["salesforce"]["contacts"]
            if r.get("email") and r["email"] in emails and r.get("account_id")
        }
        if len(matches) != 1:
            continue
        result[i] = any(
            term in (r.get(field) or "").casefold()
            and r.get("stage_name" if status == "stage" else status) == c[status]
            and (r.get(link) not in accounts or r.get(link) in matches)
            for r in world.get("salesforce", {}).get(collection, [])
        )
    return result


def _profiles(initial, world, checks):
    contacts = _index(initial, "zoho_desk", "contacts")
    critical = {
        contacts[t["contact_id"]]["email"]
        for t in initial["zoho_desk"]["tickets"]
        if t.get("status") == "Open"
        and t.get("priority") == "High"
        and t.get("contact_id") in contacts
    }
    people = _index(initial, "intercom", "contacts")
    critical.update(
        people[key]["email"]
        for t in initial["intercom"]["conversations"]
        if t.get("state") == "open" and literal_token(t.get("title") or "", "urgent")
        for key in t.get("contact_ids", [])
        if key in people
    )
    rows = _rows(world, "ss_customer360", "ws_profiles")
    return {
        i: any(
            r.get("Customer Email") == c["value"]
            and isinstance(r.get("Critical Issues"), (str, bool, int, float))
            and str(r.get("Critical Issues") or "").strip().lower()
            not in {"", "none", "no", "false", "0", "0.0"}
            for r in rows
        )
        for i, c in enumerate(checks)
        if c["type"] == "google_sheets_row_exists" and c.get("value") in critical
    }


def refinements(name: str, initial: dict, world: dict, checks: tuple[dict, ...]) -> dict[int, bool]:
    rule = {
        "support.freshdesk_auto_merge": _merge,
        "support.freshdesk_faq_drafts": _faq,
        "support.freshdesk_reamaze_migration": _migration,
        "support.gorgias_quality_audit": _quality,
        "support.helpscout_customer_merge": _trail,
        "support.hiver_csat_analysis": _csat,
        "support.hiver_mailbox_audit": _audit,
        "support.intercom_auto_response_drafts": _responses,
        "support.intercom_usage_health_scoring": _health,
        "support.intercom_zoho_customer_360": _profiles,
        "support.reamaze_lifecycle_tagging": _lifecycle,
        "support.zendesk_gdpr_purge": _privacy,
        "support.zendesk_weekend_handoff": _handoff,
        "support.zoho_sf_enrichment": _enrichment,
    }.get(name)
    return rule(initial, world, checks) if rule else {}
