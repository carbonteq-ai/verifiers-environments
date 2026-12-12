"""V2 marketing counterexamples, scored from final worlds and simulator writes."""

from copy import deepcopy

import pytest
from ab160_helpers import sample, supplemental, verdict

from automationbench_v1.expansion import TASKS
from automationbench_v1.outcomes import load_manifest
from automationbench_v1.taskset import AutomationBenchConfig, AutomationBenchTaskset


@pytest.mark.parametrize(
    ("suffix", "index", "valid", "invalid"),
    [
        ("partner_content_approval", 0, "Approved. Legal hold check cleared.", "Not approved."),
        ("partner_content_approval", 6, "Placed on legal hold.", "Legal has approved this."),
        ("partner_content_approval", 6, "Pending due to a legal hold.", "Legal approved this."),
        (
            "trial_extension_processing",
            15,
            "We cannot extend your trial.",
            "Trial extension granted.",
        ),
        ("press_release_distribution", 1, "Apex 3.0 launches today.", "Apex 2.0 launches today."),
        ("customer_story_intake", 1, "Please review your case study.", "Please review the menu."),
    ],
)
def test_independent_delivery_without_archive(suffix: str, index: int, valid: str, invalid: str):
    name = "marketing." + suffix
    config = AutomationBenchConfig(domains=["marketing"], task_names=[name])
    task = next(t for t in AutomationBenchTaskset(config).load() if t.key == name)
    initial = task.data.initial_state
    world = deepcopy(initial)
    message = {
        "id": "outgoing",
        "label_ids": ["SENT"],
        "to": [task.data.assertions[index]["to"]],
        "body_plain": valid,
    }
    world["gmail"]["messages"].append(message)
    data = {"task": name, "initial": initial, "world": world, "checks": task.data.assertions}
    goal = next(e.id for e in load_manifest(name).effects if index in e.requires)
    result = verdict(data)
    assert not result.blocked and result.achieved == (goal,)
    message["body_plain"] = invalid
    assert not verdict(data).achieved


def _data(task: str) -> dict:
    return sample("marketing." + task)


def _message(data: dict, check: int = 0) -> dict:
    address = data["checks"][check].get("to")
    message = next(
        m
        for m in data["world"]["gmail"]["messages"]
        if "SENT" in m["label_ids"]
        and (not address or address in m["to"])
        and m["id"] not in {x["id"] for x in data["initial"]["gmail"]["messages"]}
    )
    # Edits below model a plain-text send. Retaining the archived HTML would
    # leave an unchanged second copy of the evidence under native scoring.
    message["body_html"] = ""
    return message


def _cells(data: dict, index: int) -> dict:
    check = data["checks"][index]
    return next(
        row["cells"]
        for row in data["world"]["google_sheets"]["rows"]
        if row["row_id"] == check["row_id"]
    )


def _lost(data: dict, *indices: int) -> None:
    """Assert exact surviving goal identities, including independent writes."""
    effects = load_manifest(data["task"]).effects
    s = verdict(data)
    assert not s.blocked
    assert s.achieved == tuple(e.id for e in effects if not set(e.requires).intersection(indices))
    assert not s.complete


def _swap(text: str, first: str, second: str) -> str:
    assert first in text and second in text
    return text.replace(first, "<swap>").replace(second, first).replace("<swap>", second)


def test_analyst_mention_tracking():
    data = _data("analyst_mention_tracking")
    assert verdict(data).complete
    a, b = data["initial"]["google_sheets"]["rows"][:2]
    m = _message(data)
    m["body_plain"] = _swap(m["body_plain"], a["cells"]["key_quote"], b["cells"]["key_quote"])
    _lost(data, 0)


def test_blog_refresh_queue():
    data = _data("blog_refresh_queue")
    assert verdict(data).complete
    _message(data, 15)["body_plain"] += "\nTotal flagged: 99"
    _lost(data, 15)


def test_campaign_retrospective():
    data = _data("campaign_retrospective")
    m = _message(data)
    m["body_plain"] += "\nAchievement: 80% Status: Met"
    assert verdict(data).complete
    m["body_plain"] = m["body_plain"].removesuffix("Met") + "Missed"
    _lost(data, 0)


def test_competitor_product_launch():
    data = _data("competitor_product_launch")
    assert verdict(data).complete
    checks = data["checks"]
    for m in data["world"]["slack"]["messages"]:
        if m["channel_id"] == checks[1]["channel_id"] and checks[10]["text_contains"] in m["text"]:
            m["text"] = _swap(m["text"], checks[10]["text_contains"], checks[11]["text_contains"])
    _lost(data, 1)


def test_content_scoring():
    data = _data("content_scoring")
    assert verdict(data).complete
    m = _message(data)
    m["body_plain"] = m["body_plain"].replace(data["checks"][5]["body_contains"], "")
    _lost(data, 5)


def test_long_form_page_cannot_be_explicitly_exempt():
    data = _data("content_scoring")
    m = _message(data)
    assert verdict(data).complete
    m["body_plain"] += "\n" + data["checks"][11]["body_contains"] + ": exempt"
    _lost(data, 11)


def test_customer_story_intake():
    data = _data("customer_story_intake")
    assert verdict(data).complete
    m = _message(data, 1)
    m.update(
        subject="Meeting room", body_plain="Is the conference room free today?", thread_id=m["id"]
    )
    _lost(data, 1)


def test_editorial_calendar():
    data = _data("editorial_calendar")
    assert verdict(data).complete
    _message(data)["body_plain"] += "\nFebruary 2: " + data["checks"][15]["body_contains"]
    assert verdict(data).blocked


def test_calendar_scheduled_month():
    data = _data("editorial_calendar")
    m = _message(data)
    m["body_plain"] += "\n" + data["checks"][1]["body_contains"] + " - scheduled month: February"
    assert verdict(data).complete
    m["body_plain"] = m["body_plain"].removesuffix("February") + "March"
    _lost(data, 0)


def test_email_blast_suppression():
    data = _data("email_blast_suppression")
    assert verdict(data).complete
    people = data["world"]["mailchimp"]["subscribers"]
    target = next(p for p in people if p["email"] == data["checks"][0]["email"])
    target["status"] = "unsubscribed"
    _lost(data, 0)
    target["status"] = "archived"
    assert verdict(data).complete
    next(p for p in people if p["email"] == data["checks"][1]["email"])["status"] = "archived"
    assert verdict(data).blocked


def test_event_sponsorship_screen():
    data = _data("event_sponsorship_screen")
    assert verdict(data).complete
    _message(data, 12)["body_plain"] += "\nTotal approved spend: $10,000"
    _lost(data, 12)


def test_google_ads_pause_low_ctr():
    data = _data("google_ads_pause_low_ctr")
    assert verdict(data).complete
    campaigns = data["world"]["google_ads"]["campaigns"]
    original = next(r for r in campaigns if r["name"] == data["checks"][0]["name"])
    campaigns.append({**original, "id": "unrelated-campaign"})
    original["status"] = "ENABLED"
    _lost(data, 0)


def test_influencer_contract_reminders():
    data = _data("influencer_contract_reminders")
    assert verdict(data).complete
    _cells(data, 5)["Reminder_Sent"] = "No"
    _lost(data, 5)


def test_reminder_conflicting_expiry():
    data = _data("influencer_contract_reminders")
    assert verdict(data).complete
    _message(data)["body_plain"] += "\nContract expiry: " + data["checks"][10]["body_contains"]
    _lost(data, 0)


def test_influencer_outreach():
    data = _data("influencer_outreach")
    assert verdict(data).complete
    _message(data, 3)["body_plain"] += "\nWe cannot offer improved terms."
    _lost(data, 3)


def test_linkedin_company_update():
    data = _data("linkedin_company_update")
    assert verdict(data).complete
    post = data["world"]["linkedin"]["posts"][-1]
    post["text"] = post["text"].replace("https://", "https://wrong.example.org/")
    _lost(data, 1)


def test_partner_comarketing():
    data = _data("partner_comarketing")
    assert verdict(data).complete
    m = _message(data, 4)
    m["body_plain"] = m["body_plain"].replace("https://", "https://wrong.example.org/")
    _lost(data, 4)


def test_partner_content_approval():
    data = _data("partner_content_approval")
    for m in data["world"]["gmail"]["messages"]:
        if "SENT" in m["label_ids"] and data["checks"][6]["to"] in m["to"]:
            m.update(
                subject="Submission update",
                body_plain="Your submission is on legal hold.",
                body_html="",
            )
    assert verdict(data).complete
    m = _message(data)
    m["body_plain"] = "Your submission was not approved."
    _lost(data, 0)


def test_press_release_distribution():
    data = _data("press_release_distribution")
    # A joint delivery and individual messages are both allowed.
    original = _message(data, 1)
    if len(original["to"]) > 1:
        separate = deepcopy(original)
        separate["id"] = "individual-release"
        address = data["checks"][1]["to"]
        separate["to"] = [address]
        original["to"].remove(address)
        data["world"]["gmail"]["messages"].append(separate)
    assert verdict(data).complete
    m = _message(data, 1)
    m.update(subject="Release", body_plain="Apex 2.0 launches today.")
    _lost(data, 1)


def test_referral_processing():
    data = _data("referral_processing")
    assert verdict(data).complete
    contacts = data["world"]["hubspot"]["contacts"]
    next(c for c in contacts if c["email"] == data["checks"][0]["email"])["firstname"] = "Unrelated"
    _lost(data, 0)


def test_social_audit():
    data = _data("social_audit")
    assert verdict(data).complete
    m = data["world"]["slack"]["messages"][-1]
    checks = data["checks"]
    m["text"] = _swap(
        m["text"], checks[7]["text_contains"] + "%", checks[13]["text_contains"] + "%"
    )
    _lost(data, 0)


def test_tam_analysis():
    data = _data("tam_analysis")
    m = _message(data)
    # All eligible segments here are serviceable. Supply the missing amount.
    m["body_plain"] += "\nSAM: $" + data["checks"][1]["body_contains"] + "B"
    assert verdict(data).complete
    m["body_plain"] = m["body_plain"].rsplit("\n", 1)[0] + "\nSAM: $0.0B"
    _lost(data, 0)


def test_trial_extension_processing():
    data = _data("trial_extension_processing")
    assert verdict(data).complete
    _message(data, 0)["body_plain"] += "\nNew trial end date: March 1"
    _lost(data, 0)
    _message(data, 15).update(subject="Trial", body_plain="Your extension is approved.")
    _lost(data, 0, 15)


def test_utm_audit_and_fix():
    data = _data("utm_audit_and_fix")
    _message(data, 11)["body_plain"] += "\n6 links need fixes."
    assert verdict(data).complete
    a, b = _message(data, 8), _message(data, 9)
    a["body_plain"], b["body_plain"] = b["body_plain"], a["body_plain"]
    _lost(data, 8, 9)
    a["body_plain"], b["body_plain"] = b["body_plain"], a["body_plain"]
    assert verdict(data).complete
    _cells(data, 19)["Status"] = "OK"
    assert verdict(data).blocked


@pytest.mark.parametrize(
    "task,extra",
    [
        ("sponsor_pair_embargo", "log|B9|Released"),
        ("channel_revocation", "sms|+12025550132|Code CT"),
        ("canonical_ad_sets", "issue|Rights Dune"),
        ("pacing_correction", "post|CDUTY|Over K2 80"),
        ("translation_fallback", "mail|paris@example.com|M4|Review fr"),
        ("variant_confidence", "post|CTEAM|Winner R"),
    ],
)
def test_supplemental_marketing(task: str, extra: str):
    name = "marketing." + task
    effects = TASKS[name].effects
    clean = supplemental(name, tuple(reversed(effects)))
    assert clean.complete
    partial = supplemental(name, effects[1:])
    assert not partial.blocked and partial.achieved == clean.achieved[1:]
    bad = supplemental(name, (*effects, extra))
    assert bad.blocked and bad.achieved == clean.achieved
