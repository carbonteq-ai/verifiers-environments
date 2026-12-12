"""Opt-in supplemental worlds and public-evidence-bound contracts."""

import hashlib
from typing import Any

from automationbench.rubric.registry import AssertionRegistry

from ..capture import canonical_json
from .workflows import TASKS

# The persisted fields, not the tool arguments, determine success.
OUTPUTS = {
    "mail": ("gmail_send_email", "gmail.messages", ("to", "subject", "body_plain")),
    "log": ("google_sheets_add_row", "google_sheets.rows", ("cells.Case", "cells.Action")),
    "post": ("slack_send_channel_message", "slack.messages", ("channel_id", "text")),
    "todo": ("asana_create_task", "asana.actions.create_task", ("params.name",)),
    "issue": ("jira_create_issue", "jira.actions.create_issue", ("params.summary",)),
    "crm": ("salesforce_task_create", "salesforce.tasks", ("subject",)),
    "sms": ("twilio_send_sms", "twilio.sms_messages", ("to_number", "body")),
}
DEFAULTS = {
    "mail": {"cc": [], "bcc": []},
    "log": {"spreadsheet_id": "desk", "worksheet_id": "journal"},
    "todo": {"params.workspace": "team"},
    "issue": {"params.project": "OPS", "params.issuetype": "Task"},
    "crm": {"priority": "High"},
    "sms": {"from_number": "+12025550100"},
}
HELP = {
    "mail": "Use plain Gmail with one address per message and no copies.",
    "log": "Append journal rows in desk, worksheet journal, with columns Case and Action.",
    "todo": "Use Asana workspace team.",
    "issue": "Use Jira project OPS and issue type Task.",
    "crm": "Use High priority for Salesforce tasks.",
    "sms": "Send Twilio messages from +12025550100.",
}


def fields(effect):
    kind, *parts = effect.split("|")
    values = dict(zip(OUTPUTS[kind][2], parts, strict=True))
    if kind == "mail":
        values["to"] = [values["to"]]
    return values | DEFAULTS.get(kind, {})


def get(record, path):
    for key in path.split("."):
        if not isinstance(record, dict):
            return None
        record = record.get(key)
    return record


def writes(world, kind):
    path = OUTPUTS[kind][1]
    service, rest = path.split(".", 1)
    rows = get(getattr(world, service).model_dump(mode="json"), rest) or []
    for row in rows:
        if kind == "mail" and row["id"] == "brief":
            continue
        if kind == "log" and row["id"].startswith("input_"):
            continue
        yield row


def matches(row, effect):
    return all(get(row, key) == value for key, value in fields(effect).items())


@AssertionRegistry.register("expansion_effect_v1")
def present(world, assertion):
    effect = assertion["effect"]
    return any(matches(row, effect) for row in writes(world, effect.split("|")[0]))


@AssertionRegistry.register("expansion_authorized_v1")
def authorized(world, assertion):
    remaining = list(assertion["allowed"])
    for kind in sorted({effect.split("|")[0] for effect in remaining}):
        for row in writes(world, kind):
            match = next(
                (e for e in remaining if e.startswith(kind + "|") and matches(row, e)), None
            )
            if match is None:
                return False
            remaining.remove(match)
    return True


authorized._negative_assertion = True


def world_for(case):
    kinds = sorted({e.split("|")[0] for e in case.effects})
    sheets: dict[str, list[dict[str, Any]]] = dict(
        spreadsheets=[dict(id="desk", title="Desk")], worksheets=[], rows=[]
    )
    world: dict[str, Any] = dict(
        meta=dict(schema_version="0.1.0", current_time="2026-12-12T09:00:00Z"), google_sheets=sheets
    )
    # Allow both a bulk read and ordinary discovery / keyed lookup routes.
    tools = [
        "google_sheets_get_many_rows",
        "google_sheets_find_worksheet",
        "google_sheets_get_spreadsheet_by_id",
        "google_sheets_lookup_row",
        "google_sheets_find_many_rows",
    ]
    user = ["Use spreadsheet desk, worksheet queue."]
    if case.lookup:
        user.append("The directory is worksheet lookup in desk.")
    if case.brief:
        user.append("Read Gmail message ID brief for the applicable rules.")
        tools.extend(["gmail_find_email", "gmail_get_email_by_id", "gmail_list_emails"])
    for key, table in [
        ("queue", case.queue),
        ("lookup", case.lookup),
        ("journal", "Case|Action" if "log" in kinds else ""),
    ]:
        if not table:
            continue
        headers, *data = [r.split("|") for r in table.split(";")]
        sheets["worksheets"].append(
            dict(id=key, title=key.title(), spreadsheet_id="desk", headers=headers)
        )
        for idx, row in enumerate(data, 2):
            sheets["rows"].append(
                dict(
                    id=f"input_{key}_{idx}",
                    spreadsheet_id="desk",
                    worksheet_id=key,
                    row_id=idx,
                    cells=dict(zip(headers, row, strict=True)),
                )
            )
    if case.brief or "mail" in kinds:
        world["gmail"] = dict(
            messages=[
                dict(
                    id="brief",
                    thread_id="brief",
                    from_="controller@example.com",
                    to=["me"],
                    subject="Today's instructions",
                    body_plain=case.brief,
                    label_ids=["INBOX"],
                    date="2026-12-12T08:00:00Z",
                )
            ]
            if case.brief
            else []
        )
    if "post" in kinds:
        tools.append("slack_list_channels")
        world["slack"] = dict(
            channels=[
                dict(id=channel, name=channel[1:].lower())
                for channel in ("CTEAM", "CPRIVATE", "CGENERAL", "CDUTY")
            ],
            messages=[],
            users=[],
        )
    if "issue" in kinds:
        world["jira"] = dict(
            projects=[dict(id="1", key="OPS", name="Operations")], actions={}, issues=[]
        )
    for kind, service, state in [
        ("todo", "asana", dict(actions={})),
        ("sms", "twilio", dict(sms_messages=[])),
        ("crm", "salesforce", dict(tasks=[])),
    ]:
        if kind in kinds:
            world[service] = state
    user.append(case.request)
    tools.extend(OUTPUTS[k][0] for k in kinds)
    user.extend(HELP[k] for k in kinds if k in HELP)
    user.append(
        "Substitute field values in angle brackets. Use the exact formats once each. No other writes are authorized."
    )
    return " ".join(user), world, tools


def supplemental_rows(domains, requested):
    if not requested.intersection(TASKS):
        return
    from automationbench.domains.finance.tasks import SYSTEM_PROMPT

    for domain in domains:
        rows = []
        for name, case in TASKS.items():
            if name.split(".")[0] != domain:
                continue
            user, world, tools = world_for(case)
            checks: list[dict[str, Any]] = [
                dict(type="expansion_effect_v1", effect=e) for e in case.effects
            ]
            checks.append(dict(type="expansion_authorized_v1", allowed=list(case.effects)))
            rows.append(
                dict(
                    task=name,
                    prompt=[
                        dict(role="system", content=SYSTEM_PROMPT),
                        dict(role="user", content=user),
                    ],
                    info=dict(initial_state=world, zapier_tools=tools, assertions=checks),
                )
            )
        yield domain, rows


def source(kind):
    # The only Gmail mutation offered here creates an outgoing message. Check
    # the committed record even when a malformed address fails normalization.
    if kind == "post":
        return dict(adapter="slack.messages@1", kind="channel_message")
    service, *collection = OUTPUTS[kind][1].split(".")
    spec = dict(
        adapter="service.record_writes@1", service=service, collection=collection, kind="create"
    )
    if kind == "sms":
        spec["identity_paths"] = [["sid"]]
    return spec


def literal(value):
    return dict(kind="literal", value=value)


def predicate(effect, root="effect"):
    kind = effect.split("|")[0]
    path = [root] if kind == "post" else [root, "record"]
    tests = []
    for key, value in fields(effect).items():
        if isinstance(value, list):
            first_absent = dict(kind="field", path=path + [key, len(value)])
            tests.append(dict(op="not", arg=dict(op="present", value=first_absent)))
            if value:
                tests.append(
                    dict(
                        op="in",
                        left=literal(value[0]),
                        right=dict(kind="field", path=path + [key], domain="sequence"),
                    )
                )
            continue
        field = dict(kind="field", path=path + key.split("."), domain="string")
        # Committed writes can omit optional tool arguments. A missing field on
        # a complete record is a decided mismatch, not an unknown obligation.
        tests.append(dict(op="present", value=field))
        tests.append(dict(op="eq", left=field, right=literal(value)))
    return dict(op="all", args=tests)


def same_delivery(kind, effects):
    """Only an authorized committed write can consume a one-use permission."""
    prior = [predicate(e, root="joined") for e in effects if e.startswith(kind + "|")]
    terms: list[dict[str, Any]] = [prior[0] if len(prior) == 1 else dict(op="any", args=prior)]
    for key in OUTPUTS[kind][2]:
        path = key.split(".")
        if key == "to":
            path.append(0)
        if kind != "post":
            path.insert(0, "record")
        for root in ("effect", "joined"):
            terms.append(
                dict(op="present", value=dict(kind="field", path=[root, *path], domain="string"))
            )
        terms.append(
            dict(
                op="eq",
                left=dict(kind="field", path=["effect", *path], domain="string"),
                right=dict(kind="field", path=["joined", *path], domain="string"),
            )
        )
    return dict(op="all", args=terms)


def manifest(name):
    if name not in TASKS:
        raise ValueError("task_manifest_unregistered:" + name)
    case = TASKS[name]
    user, world, _ = world_for(case)
    paths = [["task_evidence", "prompt", 1, "content"], ["task_evidence", "initial"]]
    bindings = [
        dict(path=p, canonical_sha256=hashlib.sha256(canonical_json(v).encode()).hexdigest())
        for p, v in zip(paths, [user, world], strict=True)
    ]
    sources: dict[str, Any] = dict(
        brief=dict(
            adapter="public.request@1",
            member_key="brief",
            fields=dict(text=dict(value=user, authority_paths=paths)),
        )
    )
    trigger = dict(
        op="eq",
        left=dict(kind="field", path=["request", "text"], domain="string"),
        right=literal(user),
    )
    checks = []
    allowed = {}
    for i, effect in enumerate(case.effects):
        kind = effect.split("|")[0]
        sources[kind] = source(kind)
        match = predicate(effect)
        allowed.setdefault(kind, []).append(match)
        checks.append(
            dict(
                check_id=f"deliver_{i}",
                signal_id=f"workflow.deliver_{i}",
                role="goal",
                operator="effects.required_when@1",
                semantics="new_occurrence",
                population="brief",
                source=kind,
                required_when=trigger,
                effect_match=match,
            )
        )
    for kind, tests in allowed.items():
        ok = tests[0] if len(tests) == 1 else dict(op="any", args=tests)
        checks.append(
            dict(
                check_id=f"outside_{kind}",
                signal_id=f"workflow.outside_{kind}",
                role="harm",
                operator="effects.prohibited_when@1",
                population="brief",
                source=kind,
                prohibited_when=trigger,
                effect_joins=[
                    dict(
                        alias="prior",
                        source=kind,
                        timing="before",
                        match="any",
                        where=same_delivery(kind, case.effects),
                    )
                ],
                effect_match=dict(
                    op="any",
                    args=[
                        dict(op="not", arg=ok),
                        dict(
                            op="eq",
                            left=dict(kind="field", path=["join", "prior"], domain="string"),
                            right=literal("matched"),
                        ),
                    ],
                ),
            )
        )
    return canonical_json(
        dict(
            schema_version=1,
            manifest_id=name.replace(".", "-"),
            revision="expansion_v1",
            public_request=user,
            bindings=bindings,
            sources=sources,
            checks=checks,
            credit=[],
        )
    )
