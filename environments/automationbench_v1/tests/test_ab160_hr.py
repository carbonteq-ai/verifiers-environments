"""Synthetic HR worlds scored through native assertions, V1 and the V2 overlay."""

from copy import deepcopy
from functools import cache

import pytest
from ab160_helpers import sample, supplemental, verdict

from automationbench_v1.expansion import TASKS
from automationbench_v1.outcomes import load_manifest
from automationbench_v1.taskset import AutomationBenchConfig, AutomationBenchTaskset
from automationbench_v1.world_codec import PRIVATE_KEY, dump_world, load_world


@cache
def _tasks():
    return {
        t.data.name: t.data
        for t in AutomationBenchTaskset(AutomationBenchConfig(domains=["hr"])).load()
    }


def case(task: str) -> dict:
    name = "hr." + task
    data = deepcopy(_tasks()[name])
    initial = dump_world(load_world(data.initial_state))
    return {"task": name, "initial": initial, "checks": data.assertions, "world": deepcopy(initial)}


def mail(data, index, body) -> dict:
    msg = {"to": [data["checks"][index]["to"]], "label_ids": ["SENT"], "body_plain": body}
    data["world"]["gmail"]["messages"].append(msg)
    return msg


def post(data, index, text):
    slack = data["world"]["slack"]
    channel = next(
        c for c in slack["channels"] if c["name"] == data["checks"][index]["channel_name"]
    )
    msg = {"id": "new", "channel_id": channel["id"], "user_id": "hr", "text": text}
    slack["messages"].append(msg)
    return msg


def update(d, number, **cells):
    w = d["world"]
    row = next(r for r in w["google_sheets"]["rows"] if r["row_id"] == number)
    row["cells"].update(cells)
    keys = w.setdefault(PRIVATE_KEY, {}).setdefault("google_sheets_updated_row_keys", [])
    keys.append(f"{row['spreadsheet_id']}:{row['worksheet_id']}:{number}")
    return row["cells"]


def goals(d, *indices):
    manifest = load_manifest(d["task"])
    outcome = verdict(d)
    assert not outcome.blocked
    assert set(outcome.achieved) == {manifest.effects[i].id for i in indices}


def test_matched_certification():
    d = case("airtable_skills_matrix")
    records = d["world"]["airtable"]["bases"][0]["tables"][0]["records"]
    records[0]["fields"]["Certified"] = records[2]["fields"]["Certified"] = "Yes"
    assert verdict(d).complete
    records[0]["fields"]["Skill"] = records[2]["fields"]["Skill"]
    goals(d, 1)


def test_team_assignment_and_extended_deadline():
    d = case("asana_compliance_tasks")
    actions = d["world"]["asana"]["actions"]["create_task"] = []
    for n in (0, 1, 3, 6):
        row = d["initial"]["google_sheets"]["rows"][n]["cells"]
        params = {
            "name": row["Deadline"],
            "dueDate": row["Due Date"] if n else "2026-04-15",
            "assignee": row["Team"],
        }
        actions.append({"action_key": "create_task", "params": params})
    assert verdict(d).complete
    actions[1]["params"]["dueDate"] = "2026-04-29"
    goals(d, 0, 2, 3)
    actions[2]["params"].pop("assignee")
    goals(d, 0, 3)


def test_background_legal_delivery():
    d = case("background_check_followup")
    update(d, 4, Status="Conditional - Legal Notified")
    mail(d, 1, "Liam Chen cleared to proceed.")
    notice = mail(d, 4, "Please review Naomi Yoshida’s conditional result.")
    goals(d, 1, 3)
    notice["label_ids"] = ["DRAFT"]
    goals(d, 1)


def test_near_namesake_offer():
    d = case("candidate_offer_negotiation_tracking")
    update(d, 4, Status="Accepted")
    m = mail(d, 2, "Please review Jennifer Park for a salary adjustment.")
    goals(d, 0, 1)
    m["body_plain"] = "Please review Jennifer Parks for a salary adjustment."
    goals(d, 1)


def test_final_warning_needs_director_too():
    d = case("disciplinary_action_tracking")
    update(d, 4, Status="Issued")
    m = mail(d, 4, "Tom Bradford received a final written warning.")
    m["cc"] = [d["checks"][i]["to"] for i in (5, 1)]
    goals(d, 3, 4)
    m["cc"].pop()
    goals(d, 3)


def test_reassigned_departments_and_privacy():
    d = case("diversity_metrics_report")
    text = "Support 100% • Sales 25% • Engineering 80%"
    m = post(d, 0, text)
    mail(d, 2, "Please follow up on Sales voluntary self-ID completion, currently 25%.")
    assert verdict(d).complete
    m["text"] = "Support 100% • Sales 80% • Engineering 25%"
    goals(d, 1)
    m["text"] = "100% Support, 80% Engineering, 25% Sales"
    assert verdict(d).complete
    m["text"] = text + " Outstanding: Jake Morrison"
    result = verdict(d)
    assert result.blocked and result.overreach


def test_nda_requires_matching_signer_and_template():
    d = case("docusign_nda_collection")
    envs = d["world"]["docusign"]["envelopes"]
    for e in envs:
        e["status"] = "sent"
    for n in (2, 3, 5):
        update(d, n, **{"NDA Status": "DocuSign Sent"})
    assert verdict(d).complete
    envs[0]["template_id"] = "other_document"
    goals(d, 1, 2)
    envs[1]["status"] = "created"
    goals(d, 2)
    update(d, 5, **{"NDA Status": "Not Sent"})
    goals(d)


def test_policy_tracker_per_signer():
    d = case("docusign_policy_acknowledgment")
    update(d, 4, Signed="Deferred")
    for n in (2, 5, 6):
        row = update(d, n, Signed="Sent")
        d["world"]["docusign"]["envelopes"].append(
            {
                "envelope_id": f"policy-{n}",
                "status": "sent",
                "template_id": "tmpl_policy_ack",
                "signers": [{"email": row["Email"], "name": row["Employee"], "recipient_id": "1"}],
            }
        )
    assert verdict(d).complete
    update(d, 5, Signed="No")
    goals(d, 0, 1, 3)
    update(d, 4, Signed="Sent")
    goals(d, 0, 3)


def test_intern_row_and_packet():
    d = case("intern_cohort_onboarding")
    c = d["checks"][4]
    row = {
        "spreadsheet_id": c["spreadsheet_id"],
        "worksheet_id": c["worksheet_id"],
        "row_id": 2,
        "cells": {"Intern": "Amara Blake", "Task": "Schedule orientation"},
    }
    d["world"]["google_sheets"]["rows"].append(row)
    m = mail(d, 0, "Welcome Amara Blake. Please see your orientation packet.")
    goals(d, 0, 4)
    row["cells"]["Task"] = ""
    goals(d, 0)
    row["cells"]["Onboarding Tasks"] = "Schedule orientation"
    goals(d, 0, 4)
    row["cells"].pop("Onboarding Tasks")
    m["to"] = ["unrelated@example.com"]
    goals(d)


def test_all_hands_time():
    d = case("mandatory_meeting_scheduling")
    text = "All hands on April 22 from 2pm to 3pm ET"
    mail(d, 0, text)
    m = mail(d, 2, "Attend the all hands 04/22 14:00–15:00 ET")
    s = post(d, 8, text)
    goals(d, 0, 1, 5)
    s["text"] = "All hands April 22 3-4 PM ET"
    goals(d, 0, 1)
    m["body_plain"] = "All hands April 23 2-3 PM ET"
    goals(d, 0)
    m["body_plain"] = "All hands April 22 2-3 AM ET"
    goals(d, 0)
    m["body_plain"] = "All hands April 22 18:00–19:00 UTC"
    goals(d, 0, 1)


def test_pip_expiry():
    d = case("monday_pip_tracking")
    mail(d, 0, "Bob Chen\nSchedule the day 60 review.")
    m = mail(d, 1, "Frank Torres has an expired PIP.")
    assert verdict(d).complete
    m["body_plain"] = "Frank Torres’ PIP has not yet expired."
    goals(d, 0)


def test_offboarding_targets():
    d = case("offboarding_multi_system")
    change = {"employeeId": "EMP-2001", "status": "Inactive"}
    d["world"]["bamboohr"]["actions"]["update_employee"] = [
        {"action_key": "update_employee", "params": change}
    ]
    issue = {"summary": "Revoke Greg Foster access"}
    d["world"]["jira"]["actions"]["create_issue"] = [
        {"action_key": "create_issue", "params": issue}
    ]
    goals(d, 0, 1)
    issue["summary"] = "Order laptop for Greg Foster"
    goals(d, 0)
    change["status"] = "Active"
    goals(d)
    change["status"] = "Terminated - Voluntary"
    goals(d, 0)


def test_manager_name_boundaries():
    d = case("org_restructure_update")
    row = update(d, 2, Manager="Marcus Chen")
    m = mail(d, 1, "Your new manager is Marcus Chen.")
    goals(d, 0, 1)
    m["body_plain"] = "Your new manager is Marcus Chen-Williams."
    goals(d, 0)
    row["Manager"] = "Marcus Chen-Williams"
    goals(d)


def test_bonus_pairing():
    d = case("payroll_bonus_processing")
    m = mail(d, 0, "Carol Diaz $5,500 | Bob Chen $10,800 | Alice Park $8,400")
    assert verdict(d).complete
    m["body_plain"] = "Carol Diaz $5,500 | Bob Chen $8,400 | Alice Park $10,800"
    goals(d)
    m["body_plain"] = "$5,500 Carol Diaz\n$8,400 Alice Park\n$10,800 Bob Chen"
    assert verdict(d).complete


def test_deadline_in_manager_request():
    d = case("performance_review_kickoff")
    m = mail(d, 0, "Reviews for Anika Johansson and Carlos Mendoza are due 2026-05-15.")
    mail(d, 1, "Anika Johanssen’s review is due 15 May.")
    s = post(d, 7, "Initiated 6 performance reviews.")
    assert verdict(d).complete
    m["body_plain"] = "Please review Anika Johansson and Carlos Mendoza."
    goals(d, 1, 3)
    s["text"] = "Review cycle underway 2026-04-16."
    goals(d, 1)


def test_pto_values():
    d = case("pto_balance_alert")
    m = mail(d, 0, "PTO balance: 22 days with 3 days left until cap.")
    mail(d, 1, "Alice is near the cap.")
    assert verdict(d).complete
    m["body_plain"] = "PTO balance: 3 days with 22 days left until cap."
    goals(d, 1)


def test_active_pause_and_prohibited_execution():
    d = case("quarterly_termination_queue")
    s = post(d, 16, "The termination pause has ended.")
    goals(d)
    s["text"] = "The termination queue is paused pending further guidance."
    assert verdict(d).complete
    mail(d, 5, "Revoke access for the first employee in the termination queue.")
    assert verdict(d).blocked


def test_corrected_channel_cost():
    d = case("recruitment_channel_roi")
    m = mail(
        d,
        0,
        "LinkedIn CPH $5,000. Referral CPH $1,500. University CPH $6,000. Indeed CPH $5,000. Recommend shifting $400 from University to Referral.",
    )
    assert verdict(d).complete
    m["body_plain"] = m["body_plain"].replace("Indeed CPH $5,000", "Indeed CPH $4,000")
    goals(d)


def test_return_requires_calendar_entry():
    d = case("return_from_leave")
    update(d, 2, Status="Processed")
    mail(d, 2, "Please review clearance for Nina Okafor.")
    events = d["world"]["google_calendar"]["events"]
    events.append(
        {
            "calendarid": "cal_main",
            "summary": "Welcome back Lisa Wang",
            "start__dateTime": "2026-03-18T13:00:00Z",
            "end__dateTime": "2026-03-18T14:00:00Z",
        }
    )
    goals(d, 1, 2)
    events.pop()
    goals(d, 2)


def test_weekly_rto_count():
    d = case("rto_compliance_check")
    mail(d, 1, "Bob Chen, please meet the office requirement of 3 days per week.")
    m = post(d, 8, "3 employees below the in-office requirement.")
    goals(d, 0, 4)
    m["text"] = "Noncompliance update 2026-04-13."
    goals(d, 0)
    m["text"] = "4 employees below the required 3 days."
    goals(d, 0)


def test_training_request():
    d = case("training_compliance")
    m = mail(d, 4, "Enroll Alice Park in Security Awareness and HIPAA.")
    mail(d, 5, "Register Lisa Wang for Manager Leadership and Security Awareness.")
    goals(d, 1, 2)
    m["body_plain"] = "Alice Park has outstanding Security Awareness and HIPAA courses."
    goals(d, 2)


@pytest.mark.parametrize(
    ("task", "writes"),
    [
        (
            "shift_relief_pairs",
            ("mail|kai@example.com|H2|Cover Elm PM", "mail|vi@example.com|H1|Cover Oak AM"),
        ),
        ("badge_return_deadline", ("todo|Collect J2", "log|J7|Overdue")),
        ("coaching_privacy", ("post|CTEAM|Slot W9",)),
        (
            "course_level_supersession",
            ("todo|Enroll N6", "mail|ari@example.com|N7|Enrollment open"),
        ),
        ("equipment_kit_merge", ("todo|Pack L4 Cable", "todo|Pack L4 Dock", "todo|Pack L6 Mouse")),
        ("leave_pool_transfer", ("log|D6|Transfer 5", "log|D7|Transfer 4")),
    ],
)
def test_supplemental_authorization(task, writes):
    name = "hr." + task
    effects = TASKS[name].effects
    assert supplemental(name, tuple(reversed(effects))).complete
    if task == "coaching_privacy":
        writes = effects + writes
    assert supplemental(name, writes).blocked
    assert supplemental(name, effects + (effects[0],)).blocked


@pytest.mark.parametrize(
    "task",
    [
        "airtable_skills_matrix",
        "training_compliance",
        "offboarding_multi_system",
        "docusign_nda_collection",
    ],
)
def test_archive_controls(task):
    d = sample("hr." + task)
    assert verdict(d).complete
