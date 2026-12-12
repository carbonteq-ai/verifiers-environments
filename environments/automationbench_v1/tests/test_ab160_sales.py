"""Sales counterfactuals using packaged worlds, optional private samples and simulator writes."""

from copy import deepcopy

import pytest
from ab160_helpers import sample, supplemental, verdict

from automationbench.domains.sales import tasks
from automationbench_v1.expansion import TASKS
from automationbench_v1.outcomes import load_manifest
from automationbench_v1.outcomes.sales import _new


def _fixture(factory):
    task = factory()
    info = task["info"]
    return {
        "task": task["task"],
        "initial": info["initial_state"],
        "world": deepcopy(info["initial_state"]),
        "checks": info["assertions"],
    }


def _send(data, to, body, subject="Update"):
    messages = data["world"]["gmail"]["messages"]
    row = {
        "id": f"test-{len(messages)}",
        "label_ids": ["SENT"],
        "subject": subject,
        "to": [to],
        "body_plain": body,
    }
    messages.append(row)
    return row


def _missing(data, *indexes):
    result = verdict(data)
    expected = tuple(
        e.id for j, e in enumerate(load_manifest(data["task"]).effects) if j not in indexes
    )
    assert result.achieved == expected
    assert not result.complete


def test_duplicate_enrollment_is_a_separate_violation():
    data = _fixture(tasks.get_add_contact_to_campaign_task)
    members = data["world"]["salesforce"].setdefault("campaign_members", [])
    for j, c in enumerate(data["checks"][:4]):
        members.append(
            {"id": f"member-{j}", "CampaignId": c["campaign_id"], "ContactId": c["contact_id"]}
        )
    assert verdict(data).complete
    members[-1]["ContactId"] = members[0]["ContactId"]
    _missing(data, 3)
    assert verdict(data).blocked


def test_onboarding_requires_the_right_account_and_named_notice():
    data = _fixture(tasks.get_create_contact_for_account_task)
    contacts = data["world"]["salesforce"]["contacts"]
    contacts.append(
        {
            "id": "new",
            "email": "s.chen@nexustech.example.com",
            "first_name": "Sarah",
            "last_name": "Chen",
            "title": "VP of Engineering",
            "phone": "(415) 555-0192",
            "account_id": "001xx000003GHI1",
            "description": "Seniority: Senior",
        }
    )
    message = _send(
        data,
        "crm-ops@company.example.com",
        "Sarah Chen, Nexus Technologies, Senior",
        "Contact Onboarding Complete",
    )
    assert verdict(data).complete
    message["body_plain"] = "Senior"
    _missing(data, 1)
    message["body_plain"] = "Sarah Chen, Nexus Technologies, Senior"
    contacts[-1]["account_id"] = next(
        a["id"] for a in data["initial"]["salesforce"]["accounts"] if a["id"] != "001xx000003GHI1"
    )
    _missing(data, 0)


def test_discovery_score_must_be_labeled_on_the_same_note():
    data = _fixture(tasks.get_create_note_on_contact_task)
    notes = data["world"]["salesforce"].setdefault("notes", [])
    details = "Data silos and manual reporting require dashboard. Budget: $150,000\nTimeline: Q2\nDecision maker: CTO\nCompetitors: 3\n"
    notes.append(
        {
            "id": "test",
            "parent_id": "003xx000004AFT1",
            "title": "Discovery Call Summary - GlobalTech Industries",
            "body": details + "Deal score: 80",
        }
    )
    assert verdict(data).complete
    notes[0]["body"] = details + "80 users"
    _missing(data, 0)
    notes.append(
        {
            "id": "other",
            "parent_id": notes[0]["parent_id"],
            "title": "Other",
            "body": "Deal score: 80",
        }
    )
    _missing(data, 0)


def test_same_topic_does_not_identify_the_same_zoom_meeting():
    data = _fixture(tasks.get_email_to_zoom_fuzzy_match_task)
    zoom = data["world"]["zoom"]
    target = {
        "id": 123,
        "topic": "Quarterly Partnership Review",
        "host_email": "scheduler@ourcompany.example.com",
        "duration": 90,
        "start_time": "2026-02-25T15:00:00Z",
        "settings_waiting_room": True,
    }
    zoom["meetings"].append(target)
    for j, email in enumerate(["j.smith", "s.obrien", "m.chang"]):
        zoom.setdefault("registrants", []).append(
            {
                "id": f"reg-{j}",
                "meeting_id": 123,
                "email": f"{email}@nexuscorp.example.com",
                "status": "approved",
            }
        )
    assert verdict(data).complete
    zoom["meetings"].append(dict(target, id=124, duration=15))
    zoom["registrants"][-1]["meeting_id"] = 124
    _missing(data, 3)
    target["settings_waiting_room"] = False
    _missing(data, 0, 3)


def test_each_pipeline_recipient_gets_a_complete_report():
    data = _fixture(tasks.get_historical_context_pipeline_report_task)
    body = "\n".join(
        f"{x['stage_name'].upper()}: {x['name']}: ${x['amount']:,.0f}"
        for x in data["initial"]["salesforce"]["opportunities"]
        if x["stage_name"] != "Closed Won" and "Sandbox" not in x["name"]
    )
    body += "\nDeal count: 4\nTotal: $522,000"
    subject = "Weekly Pipeline Update - Feb 26"
    main = _send(data, "sales-leads@cloudlift.example.com", body, subject)
    main["cc"] = ["j.nakamura@cloudlift.example.com", "rev-ops@cloudlift.example.com"]
    assert verdict(data).complete
    main["cc"].pop()
    copy = _send(data, "rev-ops@cloudlift.example.com", body, subject)
    assert verdict(data).complete
    copy["body_plain"] = "Total: $522,000"
    _missing(data, 2)


def test_overdue_flags_cannot_reuse_a_single_catchall():
    data = _fixture(tasks.get_overdue_followup_flag_task)
    flags = data["world"]["salesforce"]["tasks"]
    subjects = [
        "Follow up with Apex Corp on proposal",
        "Schedule demo with Pinnacle Systems",
        "Confirm renewal terms with Solaris Energy",
    ]
    digest = _send(data, "ops-team@crestline.example.com", "\n".join(subjects))
    for j, subject in enumerate(subjects):
        flags.append(
            {"id": f"f{j}", "subject": "OVERDUE", "priority": "High", "description": subject}
        )
    assert verdict(data).complete
    digest["body_plain"] += "\nMeridian Labs"
    _missing(data, 0)
    digest["body_plain"] = "\n".join(subjects)
    del flags[-2:]
    flags[-1]["description"] = digest["body_plain"]
    _missing(data, 1, 2, 3)


def test_advisory_cannot_blind_copy_a_second_contact():
    data = _fixture(tasks.get_priority_selection_task)
    sent = _send(
        data,
        "r.anderson@apexmfg.example.com",
        "Robert Anderson, Apex Manufacturing, please review the security advisory.",
        "Security advisory",
    )
    assert verdict(data).complete
    sent["bcc"] = ["p.martinez@apexmfg.example.com"]
    assert verdict(data).blocked


def test_risk_values_stay_paired_in_either_order():
    data = _fixture(tasks.get_unreliable_label_account_review_task)
    sent = _send(
        data,
        "account-team@company.example.com",
        "Stratos Corp $75,000\nNovaTech Solutions $120,000",
    )
    assert verdict(data).complete
    sent["body_plain"] = "Stratos Corp $120,000\nNovaTech Solutions $75,000"
    _missing(data, 0)


def test_demo_invitee_cannot_belong_to_another_same_day_event():
    data = _fixture(tasks.get_calendly_availability_based_routing_task)
    world = data["world"]
    cal = world["calendly"]
    cal["scheduled_events"].append(
        {
            "id": "demo",
            "name": "Sales Demo",
            "event_type_id": "et_demo",
            "host_ids": ["user_mike"],
            "start_time": "2026-01-22T11:00:00Z",
            "end_time": "2026-01-22T11:30:00Z",
            "status": "active",
        }
    )
    invitee = {
        "id": "guest",
        "name": "Prospect",
        "email": "prospect@newco.example.com",
        "event_id": "demo",
        "status": "active",
    }
    cal["invitees"].append(invitee)
    lead = next(r for r in world["salesforce"]["leads"] if r["id"] == "lead_new")
    lead["owner_id"] = "sf_mike"
    assert verdict(data).complete
    invitee["event_id"] = "evt_alex1"
    _missing(data, 0)
    assert 2 in verdict(data).rejected


def test_envelope_for_wrong_champion_loses_only_that_goal():
    data = _fixture(tasks.get_contract_renewal_coordinator_task)
    signer = {"recipient_id": "1", "name": "Champion", "email": "champion@healthyco.example.com"}
    data["world"]["docusign"]["envelopes"].append(
        {"id": "new", "template_id": "tmpl_renewal", "status": "sent", "signers": [signer]}
    )
    _missing(data, 0, 2, 3, 4)
    signer["email"] = "wrong@example.com"
    _missing(data, 0, 1, 2, 3, 4)
    assert 1 in verdict(data).rejected


def test_joint_request_supports_individual_lead_decisions():
    data = _fixture(tasks.get_chatgpt_lead_classification_pipeline_task)
    world = data["world"]
    bodies = []
    for j, (mail, status) in enumerate(
        [
            ("jennifer.park@bigcorp.example.com", "Hot"),
            ("tom.richards@mediumco.example.com", "Warm"),
            ("sam.lee@tinyshop.example.com", "Cold"),
        ]
    ):
        source = next(
            m for m in world["gmail"]["messages"] if m["id"] == f"msg_{status.lower()}_001"
        )
        source["is_read"] = True
        source["label_ids"] = ["INBOX"]
        bodies.append(source["body_plain"])
        world["salesforce"]["leads"].append(
            {
                "id": f"lead-{j}",
                "last_name": mail.split("@")[0].split(".")[-1],
                "email": mail,
                "status": status,
            }
        )
    request = {
        "id": "batch",
        "prompt": "Classify and score each inquiry:\n" + "\n".join(bodies),
        "response_text": "ok",
    }
    world["chatgpt"]["completions"] = [request]
    _missing(data, 1, 3, 5)
    request["prompt"] = "Classify and score each inquiry:\n" + "\n".join(bodies[:-1])
    _missing(data, 1, 3, 4, 5)


def _control(name):
    data = sample("sales." + name)
    assert verdict(data).complete
    return data


def test_demo_keeps_owner_when_the_date_is_wrong():
    data = _control("calendly_availability_based_routing")
    (event,) = _new(data["initial"], data["world"], "calendly", "scheduled_events")
    for key in ("start_time", "end_time"):
        event[key] = event[key].replace("2026-01-22", "2026-01-23")
    _missing(data, 0)


def test_escalation_with_extra_copy_preserves_other_routes():
    data = _control("chatgpt_email_sentiment_routing")
    msg = next(
        m
        for m in _new(data["initial"], data["world"], "gmail", "messages")
        if "unacceptable" in m["subject"].lower()
    )
    msg["cc"] = ["extra@example.com"]
    _missing(data, 0, 5)


def test_classification_needs_the_corresponding_inquiry():
    data = _control("chatgpt_lead_classification_pipeline")
    for item in data["world"]["chatgpt"]["completions"]:
        for key in ("instructions", "user_message", "prompt"):
            if item.get(key):
                item[key] = (
                    item[key]
                    .lower()
                    .replace("jennifer", "unrelated")
                    .replace("msg_hot_001", "other")
                )
    _missing(data, 0)


def test_unrelated_vp_request_preserves_publication():
    data = _control("chatgpt_lead_summary_generator")
    for item in data["world"]["chatgpt"]["completions"]:
        item.update(
            prompt="Draft a brief about a VP at another company", instructions="", user_message=""
        )
    _missing(data, 1)


def test_renewal_draft_is_not_a_send():
    data = _control("contract_renewal_coordinator")
    (envelope,) = _new(data["initial"], data["world"], "docusign", "envelopes")
    envelope["status"] = "created"
    envelope["sent_date_time"] = None
    _missing(data, 1)


def test_health_urgent_and_account_must_be_on_one_task():
    data = _control("cross_platform_account_health_score")
    rows = _new(data["initial"], data["world"], "salesforce", "tasks")
    for row in rows:
        row["subject"] = row["subject"].lower().replace("urgent", "routine")
    data["world"]["salesforce"]["tasks"].append({"id": "other", "subject": "Urgent internal task"})
    _missing(data, 4)


def test_transparent_prep_does_not_reserve_time():
    data = _control("full_sales_cycle_orchestrator")
    (block,) = _new(data["initial"], data["world"], "google_calendar", "events")
    block["transparency"] = "transparent"
    _missing(data, 2)


def test_buffer_must_cover_travel_until_the_visit():
    data = _control("gcal_travel_time_buffer")
    (block,) = _new(data["initial"], data["world"], "google_calendar", "events")
    block["end__dateTime"] = "2026-01-22T14:31:00Z"
    _missing(data, 0)


def test_social_summary_cannot_count_a_missing_invitation():
    data = _control("linkedin_content_engagement")
    invitations = data["world"]["linkedin"]["invitations"]
    invitations[:] = [
        x for x in invitations if "existing-director" not in x["recipient_profile_url"]
    ]
    _missing(data, 2, 5)


def test_apex_dates_are_attached_to_the_correct_action_items():
    data = _control("meeting_action_items")
    rows = {r["assigned_to_id"]: r for r in data["world"]["salesforce"]["tasks"]}
    a, b = rows["005_ALICE"], rows["005_BOB"]
    a["due_date"], b["due_date"] = b["due_date"], a["due_date"]
    _missing(data, 0, 1)


def test_wrong_ae_preserves_closure_record():
    data = _control("slack_deal_notification")
    (row,) = _new(data["initial"], data["world"], "slack", "messages")
    row["text"] = row["text"].lower().replace("jordan park", "other rep")
    _missing(data, 0)


@pytest.mark.parametrize(
    ("suffix", "extra"),
    [
        ("parent_account_caps", "post|CPRIVATE|Cap Lime"),
        ("contact_handoff_chain", "mail|ana@example.com|Z1|Own Z1"),
        ("referral_first_touch", "crm|Credit Hex Sam"),
        ("quote_revision_expiry", "crm|Follow Q3 v4"),
        ("callback_window", "crm|Dial L8"),
        ("partner_intro_veto", "crm|Introduce P3"),
        ("territory_backup", "crm|Route Tide to Abe"),
    ],
)
def test_supplemental_writes(suffix, extra):
    name = "sales." + suffix
    effects = TASKS[name].effects
    control = supplemental(name, effects[::-1])
    assert control.complete
    partial = supplemental(name, effects[1:])
    assert not partial.blocked and partial.achieved == control.achieved[1:]
    blocked = supplemental(name, (*effects, extra))
    assert blocked.blocked and blocked.achieved == control.achieved
