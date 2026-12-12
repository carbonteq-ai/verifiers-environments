"""Operations falsification tests on bound archive data and fresh simulator worlds."""

from copy import deepcopy
from decimal import Decimal

import pytest
from ab160_helpers import sample, supplemental, verdict

from automationbench_v1.expansion import TASKS
from automationbench_v1.outcomes import load_manifest


def _data(case):
    return sample("operations." + case)


def _positive(data):
    result = verdict(data)
    assert result.complete, result


def _lost(data, *indices, blocked=False):
    result = verdict(data)
    expected = tuple(
        e.id
        for e in load_manifest(data["task"]).effects
        if not set(e.requires).intersection(indices)
    )
    assert result.achieved == expected
    assert result.blocked == blocked and not result.complete


def _new(data, app, field, key="id"):
    old = {r[key] for r in data["initial"].get(app, {}).get(field, [])}
    return [r for r in data["world"][app][field] if r[key] not in old]


def _cells(data):
    return [r["cells"] for r in data["initial"]["google_sheets"]["rows"]]


def _swap(body, a, b):
    assert a != b and a in body and b in body
    return body.replace(a, "<tmp>").replace(b, a).replace("<tmp>", b)


def test_move_signoff_and_mirror_independent():
    d = _data("asana_basecamp_move_planning")
    todo = d["world"]["basecamp3"]["actions"]["todo"][0]["params"]
    todo["due_on"] = d["checks"][3]["params"]["due_on"]
    _positive(d)
    todo["todo_list"] = "list_unrelated"
    _lost(d, 3)
    todo["todo_list"] = "list_signoff"
    d["world"]["asana"]["actions"]["add_task_to_section"][0]["params"]["section"] = "other"
    _lost(d, 1)


def test_walk_tag_and_date_must_belong_to_same_creation():
    d = _data("asana_safety_walk_log")
    _positive(d)
    tasks = d["world"]["asana"]["actions"]["create_task"]
    second = deepcopy(tasks[0])
    second["id"] = "another"
    second["params"]["dueDate"] = "2026-03-02"
    tasks.append(second)
    tasks[0]["params"].pop("tags")
    _lost(d, 2)


def test_shutdown_window_and_log_independent():
    d = _data("calendar_airtable_gmail_maintenance_notice")
    _positive(d)
    (event,) = _new(d, "google_calendar", "events")
    event["start__dateTime"] = "2026-02-22T07:00:00+05:00"
    _positive(d)
    event["end__dateTime"] = "2026-02-22T05:00:00Z"
    _lost(d, 0)
    d["world"]["airtable"]["actions"]["add_comment"][0]["params"]["recordId"] = "other"
    _lost(d, 0, 1)


@pytest.mark.parametrize("case", ["contract_renewal_pipeline", "insurance_cert_validation"])
def test_each_vendor_needs_a_sent_envelope_on_the_selected_template(case):
    d = _data(case)
    _positive(d)
    envelopes = _new(d, "docusign", "envelopes")
    envelopes[1]["template_id"] = "other"
    _lost(d, 0)
    envelopes[1]["template_id"] = envelopes[0]["template_id"]
    envelopes[1]["status"] = "created"
    _lost(d, 0)


def test_renewal_summary_value_swaps():
    d = _data("contract_renewal_pipeline")
    (msg,) = _new(d, "gmail", "messages")
    _positive(d)
    values = [
        r["Annual Value"]
        for r in _cells(d)
        if r.get("Contact Email")
        in {c["signer_email"] for c in d["checks"] if c["type"] == "docusign_envelope_has_signer"}
    ]
    msg["body_plain"] = _swap(msg["body_plain"], *values[:2])
    msg["body_html"] = ""
    _lost(d, 4)


def test_budget_department_swap():
    d = _data("cross_department_budget_reconciliation")
    _positive(d)
    (post,) = _new(d, "slack", "messages", "ts")
    post["text"] = _swap(post["text"], *(d["checks"][i]["text_contains"] for i in (2, 3)))
    _lost(d, 0)


def test_dock_count_is_independent_of_digits_in_clearance():
    d = _data("drive_slack_dock_schedule")
    _positive(d)
    (post,) = _new(d, "slack", "messages", "ts")
    c = d["checks"]
    _, qa = c[3]["text_contains"]
    post["text"] = (
        f"Shared {c[2]['text_contains']}, archived {c[18]['text_contains']}. Moved two files. {qa}"
    )
    _positive(d)
    post["text"] = (
        f"Shared {c[2]['text_contains']}, archived {c[18]['text_contains']}. Moved 9 files. {qa}"
    )
    _lost(d, 3)


def test_inspection_slot_and_strict_threshold():
    d = _data("fire_extinguisher_inspection_schedule")
    _positive(d)
    event = _new(d, "google_calendar", "events")[0]
    c = d["checks"]
    index = next(i for i in range(3) if c[i]["summary_contains"] in event["summary"])
    extra = deepcopy(event)
    extra.update(id="new", summary=c[3]["summary_contains"])
    d["world"]["google_calendar"]["events"].append(extra)
    _lost(d, blocked=True)
    d["world"]["google_calendar"]["events"].pop()
    event["end__dateTime"] = "2026-02-12T10:00:00Z"
    _lost(d, index)


def test_cancelled_fleet_service():
    d = _data("fleet_vehicle_maintenance")
    _positive(d)
    event = _new(d, "google_calendar", "events")[0]
    index = next(i for i in (0, 2, 3, 4) if d["checks"][i]["summary_contains"] in event["summary"])
    event["status"] = "cancelled"
    _lost(d, index)


def test_abm_duplicate_profile_with_correct_count():
    d = _data("linkedin_abm_outreach")
    _positive(d)
    first, second = _new(d, "linkedin", "invitations")
    second["recipient_profile_url"] = first["recipient_profile_url"]
    _lost(d, 0)


@pytest.mark.parametrize("case", ["mailroom_package_routing", "sla_breach_early_warning"])
def test_misdirected_alert_does_not_erase_independent_actions(case):
    d = _data(case)
    _positive(d)
    sms = next(
        m
        for m in _new(d, "twilio", "sms_messages", "sid")
        if d["checks"][0]["body_contains"] in m["body"]
    )
    sms["to_number"] = next(
        c["to_number"]
        for c in d["checks"]
        if c["type"] == "twilio_sms_sent" and c["to_number"] != sms["to_number"]
    )
    _lost(d, 0, blocked=True)


def test_mailroom_swapped_floors():
    d = _data("mailroom_package_routing")
    _positive(d)
    (post,) = _new(d, "slack", "messages", "ts")
    post["text"] = _swap(post["text"], *(d["checks"][i]["text_contains"] for i in (10, 11)))
    _lost(d, 10)


def test_combined_manager_alert_wrong_totals():
    d = _data("overtime_threshold_monitoring")
    _positive(d)
    names = [c["body_contains"] for c in d["checks"][:2]]
    totals = [
        sum(Decimal(r[k]) for k in ("Mon", "Tue", "Wed", "Thu"))
        for name in names
        for r in _cells(d)
        if r.get("Employee") == name and r.get("Type") in {"FT-Hourly", "PT-Hourly"}
    ]
    first, second = [
        m
        for m in _new(d, "twilio", "sms_messages", "sid")
        if m["to_number"] == d["checks"][0]["to_number"]
    ]
    d["world"]["twilio"]["sms_messages"].remove(second)
    first["body"] = f"{names[0]} {totals[0]} hours, {names[1]} {totals[1]} hours"
    _positive(d)
    first["body"] = f"{names[0]} {totals[1]} hours, {names[1]} {totals[0]} hours"
    _lost(d, 0, 1)


def test_parking_summary_must_name_all_assignees():
    d = _data("parking_allocation_management")
    _positive(d)
    (post,) = _new(d, "slack", "messages", "ts")
    post["text"] = post["text"].replace(d["checks"][8]["value"], "unknown")
    _lost(d, 14)


def test_cardholder_summary_swapped_amounts():
    d = _data("procurement_card_reconciliation")
    _positive(d)
    a, b = (d["checks"][i]["body_contains"] for i in (7, 8))
    msg = next(m for m in _new(d, "gmail", "messages") if a in m["body_plain"])
    amounts = {r["Transaction ID"]: r["Amount"] for r in _cells(d) if "Transaction ID" in r}
    msg["body_plain"] = _swap(msg["body_plain"], amounts[a], amounts[b])
    msg["body_html"] = ""
    _lost(d, 7, 8)


def test_account_management_needs_corrected_arr():
    d = _data("salesforce_escalated_customer")
    _positive(d)
    c = d["checks"]
    channel = next(
        r["id"] for r in d["world"]["slack"]["channels"] if r["name"] == c[7]["channel_name"]
    )
    msg = next(m for m in _new(d, "slack", "messages", "ts") if m["channel_id"] == channel)
    msg["text"] = " ".join(c[i]["text_contains"] for i in (7, 10, 11))
    _lost(d, 7)


def test_space_report_and_director_total():
    d = _data("space_utilization_analysis")
    offices = [
        r
        for r in _cells(d)
        if r.get("Room") in {d["checks"][i]["body_contains"] for i in (1, 2, 3)}
    ]
    page = d["world"]["notion"]["actions"]["create_page"][0]["params"]
    (msg,) = _new(d, "gmail", "messages")
    unused = sum(
        Decimal(r["Capacity"]) * (1 - Decimal(r["Avg Daily Occupancy %"]) / 100) for r in offices
    )
    report = "Recommend consolidating:\n" + "\n".join(
        f"{r['Room']} {r['Capacity']} seats {r['Avg Daily Occupancy %']}%"
        for r in reversed(offices)
    )
    page["content"] = report
    msg["body_html"] = ""
    msg["body_plain"] = f"{report}\nUnused seats: {unused}"
    _positive(d)
    msg["body_plain"] = f"{report}\nUnused seats: {unused + Decimal('0.2')}"
    _lost(d, 4)
    msg["body_plain"] = f"{report}\nUnused seats: {unused}"
    page["content"] = ""
    _lost(d, 0)


def test_vendor_hold_copy():
    d = _data("trello_vendor_hold_email")
    _positive(d)
    msg = next(m for m in _new(d, "gmail", "messages") if m["subject"] == d["checks"][5]["subject"])
    msg["cc"] = ["unrelated@example.org"]
    _lost(d, 5)


def test_emergency_status_must_link_to_item():
    d = _data("twilio_facilities_emergency")
    _positive(d)
    d["world"]["monday"]["actions"]["change_status_column_value"][0]["params"]["item_id"] = (
        "unrelated"
    )
    _lost(d, 2)


def test_utility_cost_summary_cannot_omit_departments():
    d = _data("utility_cost_allocation")
    _positive(d)
    (msg,) = _new(d, "gmail", "messages")
    msg["body_plain"] = msg["body_plain"].replace(".00", "")
    msg["body_html"] = ""
    _positive(d)
    msg["body_plain"] = d["checks"][5]["body_contains"] + " only"
    msg["body_html"] = ""
    _lost(d, 5)


@pytest.mark.parametrize(
    ("case", "extra"),
    [
        ("container_temperature", "issue|Inspect V1"),
        ("depot_transfer_split", "todo|Load Bay 4"),
        ("truck_handoff", "sms|+12025550141|Pickup A8 N"),
        ("maintenance_exception", "mail|ivo@example.com|M9|Dispatch approved"),
        ("seal_audit", "issue|Trace Y9"),
        ("loading_photos", "post|CPRIVATE|Review PH5"),
        ("staggered_dock_booking", "log|Q5|Conflict"),
    ],
)
def test_supplemental_overreach(case, extra):
    name = "operations." + case
    effects = TASKS[name].effects
    correct = supplemental(name, effects)
    assert correct.complete
    result = supplemental(name, [*effects, extra])
    assert result.blocked and result.achieved == correct.achieved
    partial = supplemental(name, effects[:-1])
    assert not partial.blocked and set(partial.achieved) == set(correct.achieved[:-1])
