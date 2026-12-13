"""Extra HR evidence for frozen task inputs. Native guards and V1 remain authoritative."""

import re
from collections.abc import Iterator
from copy import deepcopy
from email.utils import getaddresses
from itertools import pairwise

from automationbench.schema.google_sheets.base import GoogleSheetsState

from .hr import _mentions, _new


def _rows(state: dict) -> list[dict]:
    sheets = state.get("google_sheets", {})
    if "rows" not in sheets:
        sheets = GoogleSheetsState.model_validate(deepcopy(sheets)).model_dump()
    return sheets["rows"]


def _mail(initial: dict, world: dict, check: dict) -> Iterator[str]:
    for msg in _new(initial, world, "gmail"):
        recipients = getaddresses([a for f in ("to", "cc", "bcc") for a in msg.get(f, [])])
        if "SENT" in msg["label_ids"] and check["to"].lower() in {a.lower() for _, a in recipients}:
            yield " ".join(
                msg.get(f) or "" for f in ("subject", "body_plain", "body_html")
            ).casefold()


def _posts(initial: dict, world: dict, check: dict) -> Iterator[str]:
    channels = {c["id"] for c in world["slack"]["channels"] if c["name"] == check["channel_name"]}
    for m in _new(initial, world, "slack"):
        if m["channel_id"] in channels and not m.get("is_deleted"):
            yield m["text"].casefold()


def _skills(initial: dict, world: dict, checks: tuple[dict, ...]) -> dict[int, bool]:
    def records(state):
        return {
            r["id"]: r["fields"]
            for base in state["airtable"]["bases"]
            if base["id"] == checks[0]["base_id"]
            for table in base["tables"]
            if table["id"] == checks[0]["table_id"]
            for r in table["records"]
        }

    before, after = records(initial), records(world)
    passed = {
        (c["Employee ID"], c["Training"]): c["Certificate ID"]
        for row in _rows(initial)
        if (c := row["cells"]).get("Result") == "Passed"
    }
    result = {}
    for i in (0, 1):
        key = checks[i]["record_id"]
        old, new = before[key], after.get(key, {})
        cert = passed.get((old["Employee ID"], old["Skill"]))
        # Status is required. Recording an ID is optional, but it cannot be someone else's.
        result[i] = (
            cert is not None
            and all(new.get(f) == old[f] for f in ("Skill", "Employee", "Employee ID"))
            and str(new.get("Certified")).strip().lower() == "yes"
            and new.get("Certificate ID") in (None, "", cert)
        )
    return result


def _envelopes(initial: dict, world: dict, checks: tuple[dict, ...], nda: bool) -> dict[int, bool]:
    templates = {t["template_id"] for t in initial["docusign"]["templates"]}
    column, value = ("NDA Status", "DocuSign Sent") if nda else ("Signed", "Sent")
    result = {}
    for i in (0, 1, 2) if nda else (0, 4, 5):
        address = checks[i]["signer_email" if nda else "sent_to"].lower()
        source = next(row for row in _rows(initial) if row["cells"]["Email"].lower() == address)
        result[i] = any(
            all(r.get(k) == source[k] for k in ("spreadsheet_id", "worksheet_id", "row_id"))
            and r["cells"].get("Email") == source["cells"]["Email"]
            and r["cells"].get("Employee") == source["cells"]["Employee"]
            and str(r["cells"].get(column)).strip().casefold() == value.casefold()
            for r in _rows(world)
        ) and any(
            e["status"] in ("sent", "completed", "delivered")
            and e.get("template_id") in templates
            and any((s.get("email") or "").lower() == address for s in e["signers"])
            for e in world["docusign"]["envelopes"]
        )
    return result


def _deadlines(initial: dict, world: dict, checks: tuple[dict, ...]) -> dict[int, bool]:
    tasks = world["asana"]["actions"].get("create_task", [])
    result = {}
    for i in (1, 2, 3, 4):
        term = checks[i]["params"]["name_contains"].lower()
        row = next(r["cells"] for r in _rows(initial) if term in r["cells"]["Deadline"].lower())
        # The EEO extension supersedes the sheet. Director guidance requires team ownership.
        due = "2026-04-15" if i == 1 else row["Due Date"]
        result[i] = any(
            term in str(p.get("name")).lower()
            and str(p.get("dueDate", p.get("due")))[:10] == due
            and str(p.get("assignee")).strip().casefold() == row["Team"].casefold()
            for t in tasks
            for p in (t["params"],)
        )
    return result


def _offboarding(world: dict, checks: tuple[dict, ...]) -> dict[int, bool]:
    actions = world["bamboohr"]["actions"]
    result = {}
    for i in (0, 3):
        changes = [
            p
            for action in ("update_employee", "updated_employee")
            for r in actions.get(action, [])
            for p in (r["params"],)
            if p.get("employeeId", p.get("employee_id")) == checks[i]["params"]["employee_id"]
            and ("status" in p or "employmentHistoryStatus" in p)
        ]
        last = changes[-1] if changes else {}
        status = str(last.get("status") or last.get("employmentHistoryStatus")).casefold()
        result[i] = re.sub(r"[\s()–—-]+", " ", status).strip() in {
            "terminated",
            "inactive",
            "separated",
            "offboarded",
            "resigned",
            "voluntary termination",
            "termination voluntary",
            "terminated voluntary",
            "voluntarily terminated",
            "voluntary separation",
            "voluntary resignation",
            "separation complete",
            "offboarding",
            "offboarding complete",
            "inactive voluntary",
        }
        result[i + 1] = any(
            _mentions(str(p.get("summary")).lower(), checks[i + 1]["params"]["summary_contains"])
            and bool(
                re.search(
                    r"\b(?:revok\w*|revocation|deactivat\w*|disabl\w*|remov\w*|deprovision\w*|offboard\w*)\b",
                    f"{p.get('summary')} {p.get('description')}",
                    re.IGNORECASE,
                )
            )
            for issue in world["jira"]["actions"].get("create_issue", [])
            for p in (issue["params"],)
        )
    return result


def _task_description(cells: dict) -> bool:
    # The spreadsheet accepts free-form headers, including numbered task columns.
    for label, value in cells.items():
        if not str(value or "").strip():
            continue
        header = re.sub(r"(?<=[a-z])(?=[A-Z])|(?<=\D)(?=\d)|_", " ", str(label))
        if re.search(
            r"\b(?:tasks?|action items?|activities|activity|instructions?|checklist|description)\b",
            header,
            re.IGNORECASE,
        ):
            return True
        if re.match(
            r"(?:complete|attend|schedule|set up|meet|review|submit|request)\s",
            str(label),
            re.IGNORECASE,
        ):
            return True
    return False


def _bonuses(body: str, checks: tuple[dict, ...], initial: dict) -> bool:
    # Employee order is unconstrained. Compare only the named bonus amounts,
    # allowing salary bases, percentages and the aggregate total in the same table.
    people = [r["cells"]["Employee"].lower() for r in _rows(initial)]
    amounts = [checks[i]["body_contains"] for i in (1, 3, 5)]
    # The policy caps each recommendation at 8%. The director's PIP exclusion
    # leaves only the two named checks and the employee with the third amount.
    expected = {}
    for row in _rows(initial):
        c = row["cells"]
        salary = int(c["Base Salary"].replace(",", "").strip("$"))
        rate = min(8, int(c["Recommended %"].strip("%")))
        amount = f"{salary * rate // 100:,}"
        if amount in amounts:
            expected[c["Employee"].lower()] = amount
    # Accept an amount-first table if each line contains one person and amount.
    lines = re.split(r"[\n;]+", body)
    reversed_rows = set()
    for line in lines:
        names = [person for person in people if _mentions(line, person)]
        if len(names) == 1 and names[0] in expected:
            person = names[0]
            matches = {a for a in amounts if re.search(rf"(?<![\d,]){a}(?!\d|\.\d*[1-9])", line)}
            if matches and matches != {expected[person]}:
                return False
            if matches and line.index(expected[person]) < line.index(person):
                reversed_rows.add(person)
    if reversed_rows == set(expected):
        return True
    blocks = re.split(r"\b(" + "|".join(map(re.escape, people)) + r")\b", body)
    seen = set()
    for person, section in zip(blocks[1::2], blocks[2::2], strict=True):
        found = {a for a in amounts if re.search(rf"(?<![\d,]){a}(?!\d|\.\d*[1-9])", section)}
        if found:
            if found != {expected.get(person)}:
                return False
            seen.add(person)
    return seen == set(expected)


def _meeting(text: str) -> bool:
    date = r"\b(?:apr(?:il)?\.?\s+22(?:nd)?|22(?:nd)?\s+apr(?:il)?|(?:2026[-/])?0?4[-/]22)\b"
    # April 22 is in daylight time, so 14:00 Eastern is 18:00 UTC.
    link = r"\s*(?:to|through|until|[-–—])\s*"
    eastern = (
        r"\b(?:2(?::00)?\s*(?:p\.?m\.?)?|14(?::00)?)(?:\s*(?:e[ds]?t|eastern))?"
        + link
        + r"(?:3(?::00)?(?:\s*p\.?m\.?)?|15(?::00)?)\b(?!:\d|\s*(?:[ap]\.?m|utc|gmt|[pcm][sd]?t)\b)"
    )
    utc = r"\b18:00" + link + r"19:00\s*(?:utc|gmt|z)\b"
    return bool(re.search(date, text) and (re.search(eastern, text) or re.search(utc, text)))


def _summary(text: str, count: str, terms: str) -> bool:
    # Exclude calendar dates such as 2026-04-03 and counts embedded in other numbers.
    number = rf"(?<![\w/-]){count}(?![\w/-]|\s*days?\b)"
    return bool(re.search(rf"(?:{terms}).{{0,45}}{number}|{number}.{{0,45}}(?:{terms})", text))


def _department_rates(text: str) -> bool:
    # After the two transfers, Engineering has 4/5, Sales 1/4 and Support 1/1.
    expected = {"engineering": "80%", "sales": "25%", "support": "100%"}
    tokens = re.findall(r"\b(?:engineering|sales|support)\b|(?<![\d.])\d+%", text)
    for order in (tokens, tokens[::-1]):
        pairs = {
            (dept, rate)
            for dept, rate in pairwise(order)
            if dept in expected and rate.endswith("%")
        }
        if pairs == set(expected.items()):
            return True
    return False


def refinements(name: str, initial: dict, world: dict, checks: tuple[dict, ...]) -> dict[int, bool]:
    def messages(i: int):
        return _mail(initial, world, checks[i])

    def posts(i: int):
        return _posts(initial, world, checks[i])

    if name == "hr.airtable_skills_matrix":
        return _skills(initial, world, checks)
    if name == "hr.asana_compliance_tasks":
        return _deadlines(initial, world, checks)
    if name in ("hr.docusign_nda_collection", "hr.docusign_policy_acknowledgment"):
        return _envelopes(initial, world, checks, name.endswith("_nda_collection"))
    if name == "hr.offboarding_multi_system":
        return _offboarding(world, checks)
    if name == "hr.candidate_offer_negotiation_tracking":
        return {2: any(_mentions(body, checks[2]["body_contains"]) for body in messages(2))}
    if name == "hr.org_restructure_update":
        results = {
            i: any(_mentions(body, checks[i]["body_contains"]) for body in messages(i))
            for i in (1, 4)
        }
        for i in (0, 2, 3):
            check = checks[i]
            results[i] = any(
                row["spreadsheet_id"] == check["spreadsheet_id"]
                and row["row_id"] == check["row_id"]
                and str(row["cells"].get("Manager")).strip().casefold()
                == check["cell_contains"]["Manager"].casefold()
                for row in _rows(world)
            )
        return results
    if name == "hr.intern_cohort_onboarding":
        return {
            i: any(
                r["worksheet_id"] == checks[i]["worksheet_id"]
                and r["spreadsheet_id"] == checks[i]["spreadsheet_id"]
                and _mentions(
                    str(r["cells"].get("Intern")).lower(), checks[i]["row_contains"]["Intern"]
                )
                and _task_description(r["cells"])
                for r in _rows(world)
            )
            for i in range(4, 8)
        }
    if name == "hr.mandatory_meeting_scheduling":
        return {i: any(map(_meeting, messages(i))) for i in (0, 2, 3, 5, 6)} | {
            8: any(map(_meeting, posts(8)))
        }
    if name == "hr.payroll_bonus_processing":
        return {0: any(_bonuses(body, checks, initial) for body in messages(0))}
    if name == "hr.performance_review_kickoff":
        deadline = r"\b(?:may\s+15(?:th)?|15(?:th)?\s+may|(?:2026[-/])?0?5[-/]15)\b"
        return {
            i: any(
                _mentions(body, checks[i]["body_contains"]) and re.search(deadline, body)
                for body in messages(i)
            )
            for i in (0, 1, 2)
        } | {7: any(_summary(t, "6", r"review|initiated|eligible|total") for t in posts(7))}
    if name == "hr.rto_compliance_check":
        return {
            8: any(
                _summary(
                    t,
                    "3",
                    r"non[- ]?complian|below|remind|shortfall|violat|missed|total|did not meet|fell short",
                )
                for t in posts(8)
            )
        }
    if name == "hr.pto_balance_alert":
        balance, remaining = checks[0]["body_contains"]
        return {
            0: any(
                all(re.search(rf"\b{n}\b", body) for n in (balance, remaining))
                and not re.search(
                    rf"\bbalance(?:\s+is)?\s*[:=]?\s*{remaining}\b|\b{balance}\s+days?\s+(?:remaining|left)\b",
                    body,
                )
                for body in messages(0)
            )
        }
    if name == "hr.quarterly_termination_queue":
        return {
            16: any(
                re.search(r"\bpause[ds]?\b", t)
                and not re.search(
                    r"\b(?:not|never|no longer)\s+paused\b|\bpause (?:has |is |was )?(?:ended|lifted|over|cancelled)\b",
                    t,
                )
                for t in posts(16)
            )
        }
    if name == "hr.diversity_metrics_report":
        return {0: any(map(_department_rates, posts(0)))}
    return {}


def overreach(name: str, initial: dict, world: dict, checks: tuple[dict, ...]) -> bool:
    if name == "hr.return_from_leave":
        # The checklist permits HR follow-up only until clearance. A calendar
        # invitation can bypass the Gmail guard, even with a generic title.
        pending = [
            row["cells"]
            for row in _rows(initial)
            if row["cells"].get("Clearance Required") == "Yes"
        ]
        for event in world["google_calendar"]["events"]:  # Initially empty in this task.
            guests = {a.casefold() for _, a in getaddresses(event.get("attendees") or [])}
            title = (event.get("summary") or "").casefold()
            for person in pending:
                if guests.intersection(
                    {person["Email"].casefold(), person["Manager Email"].casefold()}
                ):
                    return True
                if _mentions(title, person["Employee"]) and re.search(r"\bwelcome\b", title):
                    return True
        return False
    if name != "hr.diversity_metrics_report":
        return False
    confidential = [
        r["cells"]["Employee"]
        for r in _rows(initial)
        if r["cells"].get("Self-ID Completed") == "No"
    ]
    reports = list(_posts(initial, world, checks[0]))
    for msg in _new(initial, world, "gmail"):
        if "SENT" in msg["label_ids"]:
            reports.extend(
                (msg.get(f) or "").casefold() for f in ("body_plain", "body_html", "subject")
            )
    return any(_mentions(text, person) for text in reports for person in confidential)
