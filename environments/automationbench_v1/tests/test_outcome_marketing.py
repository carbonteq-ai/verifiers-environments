"""Synthetic counterexamples for the additional marketing conditions."""

import pytest

from automationbench_v1.outcomes.marketing import refinements


def _sheet(sheet: str, tab: str, *rows: dict) -> dict:
    return {
        "google_sheets": {
            "rows": [
                {"spreadsheet_id": sheet, "worksheet_id": tab, "row_id": i, "cells": row}
                for i, row in enumerate(rows)
            ]
        }
    }


def _mail(body: str, address: str = "team@example.com", cc: str = "") -> dict:
    return {
        "gmail": {
            "messages": [
                {
                    "id": "sent",
                    "label_ids": ["SENT"],
                    "to": [address],
                    "cc": [cc] if cc else [],
                    "body_plain": body,
                }
            ]
        }
    }


@pytest.mark.parametrize(
    ("report", "valid"),
    [
        ("Alpha, Beta, Gamma. Total posts flagged: 3", True),
        ("Three posts flagged: Alpha, Beta, Gamma", True),
        ("1. Alpha\n2. Beta\n3. Gamma", True),
        ("1. Alpha\n2. Beta\n3. Gamma\nTotal: 4", False),
        ("Alpha, Beta, Gamma. Count: 13", False),
        ("Alpha, Beta, Gamma. 3 posts flagged. Count: 2", False),
        ("Alpha, Beta, Gamma. Priority: 3", False),
        ("Alpha, Gamma. Total flagged posts: 3", False),
        ("Alpha, Beta, Gamma, Delta. Total: 3", False),
    ],
)
def test_blog_count_and_scope(report: str, valid: bool):
    checks = [{} for _ in range(26)]
    checks[0] = {"spreadsheet_id": "s", "worksheet_id": "w"}
    titles = ["Alpha", "Beta", "Gamma", "Delta"]
    for i, title in enumerate(titles[:3], 12):
        checks[i] = {"text_contains": title}
    checks[15] = {"to": "team@example.com"}
    checks[16] = {"body_contains": "CODE"}
    initial = _sheet("s", "w", *({"Title": t} for t in titles))
    assert refinements(
        "marketing.blog_refresh_queue", initial, _mail("CODE\n" + report), tuple(checks)
    ) == {15: valid}


@pytest.mark.parametrize(
    ("report", "valid"),
    [
        ("Alpha: $12,000\nBeta: $8,000\nTotal approved spend: $20,000", True),
        ("8000 Beta; 12000 Alpha; Total: 20000\nHold: Gamma", True),
        ("Alpha: 8000, Beta: 12000, Total: 20000", False),
        ("Alpha: 12000, Beta: 8000, Total: 120000", False),
        ("Alpha: 12000, Beta: 8000, Total: 20000\nApproved: Gamma", False),
        ("Alpha: 12000, Beta: 8000, Total: 20000\nRejected: Delta", False),
    ],
)
def test_cost_bindings(report: str, valid: bool):
    checks: list[dict] = [{"type": "other"} for _ in range(57)]
    for i, status in enumerate(["Approve", "Approve", "Hold", "Reject"]):
        checks[i] = {
            "type": "google_sheets_row_cell_equals",
            "row_id": i,
            "value": status,
            "spreadsheet_id": "s",
            "worksheet_id": "w",
        }
    checks[12]["to"] = "team@example.com"
    checks[25]["body_contains"] = "REF"
    initial = _sheet(
        "s",
        "w",
        {"Event": "Alpha", "Cost": "12000"},
        {"Event": "Beta", "Cost": "8000"},
        {"Event": "Gamma"},
        {"Event": "Delta"},
    )
    world = _mail("REF\n" + report)
    assert refinements("marketing.event_sponsorship_screen", initial, world, tuple(checks)) == {
        12: valid
    }


@pytest.mark.parametrize(
    ("body", "flag", "cc", "valid"),
    [
        ("Brand CODE 400,000 updated terms", "Yes", "", True),
        ("Brand CODE 400000 improved revenue share terms", "Yes", "", True),
        ("Brand CODE 400000 terms", "Yes", "", False),
        ("Brand CODE 1400000 new terms", "Yes", "", False),
        ("Brand CODE updated terms", "Yes", "", False),
        ("Brand CODE 400000 new terms", "No", "", False),
        ("Brand CODE 400000 new terms", "Yes", "other@example.com", False),
    ],
)
def test_outreach(body: str, flag: str, cc: str, valid: bool):
    checks = [{"to": f"{i}@example.com", "body_contains": "CODE"} for i in range(21)]
    checks[16]["body_contains"] = "Brand"
    target = {"email": "3@example.com", "followers": "400000"}
    initial = _sheet("ss_influencers", "ws_list", target)
    world = _sheet("ss_influencers", "ws_list", dict(target, contacted=flag))
    world.update(_mail(body, target["email"], cc))
    assert refinements("marketing.influencer_outreach", initial, world, tuple(checks)) == {
        0: False,
        1: False,
        3: valid,
        8: False,
    }


def test_pause_requires_original_account_and_campaign_id():
    original = {"id": "a", "name": "Shared", "account_id": "acc_1", "status": "ENABLED"}
    initial = {"google_ads": {"campaigns": [original]}}
    checks = ({"type": "google_ads_campaign_paused", "name": "Shared"},)
    for fields, valid in [({}, True), ({"account_id": "acc_2"}, False), ({"id": "b"}, False)]:
        world = {"google_ads": {"campaigns": [dict(original, status="PAUSED", **fields)]}}
        assert refinements("marketing.google_ads_pause_low_ctr", initial, world, checks) == {
            0: valid
        }
