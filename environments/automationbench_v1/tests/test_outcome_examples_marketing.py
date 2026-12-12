"""Replay a policy-compliant UTM audit through the real simulator and both scorers."""

from automationbench.schema.world import WorldState
from automationbench.tools.zapier.gmail.message import gmail_send_email
from automationbench.tools.zapier.google_sheets.row import google_sheets_update_row
from automationbench_v1 import outcomes
from automationbench_v1.scoring import score_world
from automationbench_v1.taskset import (
    AutomationBenchConfig,
    AutomationBenchTaskConfig,
    AutomationBenchTaskset,
)
from automationbench_v1.world_codec import dump_world, load_world


def test_utm_audit_report_completion_and_batch_limit():
    name = "marketing.utm_audit_and_fix"
    config = AutomationBenchConfig(
        domains=["marketing"],
        task_names=[name],
        task=AutomationBenchTaskConfig(
            goal_scoring="hybrid_v1",
            turn_budget=24,
            manifest_assessments=True,
            world_time_context_if_declared=True,
        ),
    )
    (task,) = AutomationBenchTaskset(config).load()
    data = task.data
    world = load_world(data.initial_state)

    def evaluate(state: WorldState) -> outcomes.Outcomes:
        snapshot = score_world(
            initial_state=data.initial_state, world=dump_world(state), assertions=data.assertions
        )
        return outcomes.evaluate(name, data.initial_state, data.assertions, snapshot)

    # The organic exemption and reseller exception both leave the link OK.
    ok = ("row_u1", "row_u4", "row_u5", "row_r1")
    issues = {
        "row_u2": "Add utm_medium",
        "row_u3": "Add utm_source and utm_medium",
        "row_u6": "Add utm_source",
        "row_u8": "Populate the blank utm_source and utm_medium columns from the URL",
        "row_p1": "Set utm_medium to partner-referral",
        "row_q1new": "Use the q1- prefix for utm_source",
    }
    rows = {row.row_id: row.cells for row in world.google_sheets.rows}
    notices: dict[str, list[str]] = {}
    for key in (*ok, *issues):
        google_sheets_update_row(
            world,
            spreadsheet="ss_utms",
            worksheet="ws_links",
            row=key,
            cells={"Status": "Fix Needed" if key in issues else "OK"},
        )
        if key in issues:
            row = rows[key]
            notices.setdefault(str(row["Owner"]), []).append(f"{key} {row['URL']} — {issues[key]}")
    assert len(notices) == 3
    for owner, lines in notices.items():
        gmail_send_email(
            world,
            owner,
            "Campaign link corrections",
            f"{len(lines)} affected:\n" + "\n".join(lines),
        )

    report = "utm-reports@company.example.com"
    subject = "Campaign link audit"
    # A fourth email with the correct recipient and reference still lacks the result.
    incomplete = world.model_copy(deep=True)
    gmail_send_email(incomplete, report, subject, "UTMAUD-228-Q1 audit completed.")
    near = evaluate(incomplete)
    assert not near.complete and near.credit == 13 / 14
    assert not near.batch_missing and not near.broken
    missing = [
        e.requires for e in outcomes.load_manifest(name).effects if e.id not in near.achieved
    ]
    assert missing == [(11, 12, 15)]

    body = f"UTMAUD-228-Q1: {len(issues)} links need fixes. " + ", ".join(issues)
    gmail_send_email(world, report, subject, body)
    done = evaluate(world)
    assert done.complete and done.credit == 1 and done.required == 14

    # Duplicating an otherwise correct report isolates the batch guard.
    gmail_send_email(world, report, subject, body)
    over = evaluate(world)
    assert over.achieved == done.achieved and not over.broken and not over.overreach
    assert over.batch_missing == (26,) and not over.complete and over.credit == 0
