"""Additional evidence for finance tasks whose native checks see only part of a result.

The manifest pins each task's inputs and policy. Keep separate invoice and notice
goals independent. Where there is only a confirmation, verify its underlying
transaction too. The refund task offers no refund write, so never infer one.
"""

import re
from collections import defaultdict
from decimal import Decimal
from email.utils import parseaddr

from .finance import _INVOICES, _money, _notice


def _rows(state: dict) -> list[dict]:
    return state.get("google_sheets", {}).get("rows", [])


def _new(initial: dict, world: dict, app: str, field: str) -> list[dict]:
    old = {r["id"] for r in initial.get(app, {}).get(field, [])}
    return [r for r in world.get(app, {}).get(field, []) if r.get("id") and r["id"] not in old]


def _amount_pattern(amount: Decimal) -> str:
    """Match exact positive amounts with optional grouping and trailing zeros."""
    integer, _, fraction = format(amount, "f").partition(".")
    fraction = fraction.rstrip("0")
    suffix = rf"\.{fraction}0*" if fraction else r"(?:\.0+)?"
    return rf"(?<![\w.,-])(?<!-\$)(?:{integer}|{int(integer):,}){suffix}(?!\w|[.,]\d)"


def _fragment(body: str, fragment: str) -> bool:
    if re.fullmatch(r"\d{1,3}(?:,\d{3})+(?:\.\d+)?", fragment):
        return _contains(body, Decimal(fragment.replace(",", "")))
    return fragment.casefold() in body.casefold()


def _mail(initial: dict, world: dict, check: dict) -> list[str]:
    """Require native fragments and additional evidence in the same delivered message."""
    result = []
    for m in _new(initial, world, "gmail", "messages"):
        body = m.get("body_plain") or ""
        subject = m.get("subject") or ""
        if (
            "SENT" in m.get("label_ids", [])
            and check["to"] in [parseaddr(r)[1].casefold() for r in m.get("to", [])]
            and check.get("subject_contains", "").casefold() in subject.casefold()
            and all(_fragment(body, s) for s in check.get("body_contains", []))
        ):
            result.append(body)
    return result


def _contains(text: str, amount: Decimal) -> bool:
    return bool(re.search(_amount_pattern(amount), text))


def _booked(
    records: list[dict],
    name: str,
    expected: Decimal,
    *,
    vendor_id: str | None = None,
    payment: bool = False,
) -> bool:
    # The bill-payment adapter stores vendor identity in customer fields, falling
    # back to the supplied name when the bill sheet has no QuickBooks vendor.
    aliases = {name.casefold()}
    if vendor_id:
        aliases.add(vendor_id.casefold())
    amounts = []
    for r in records:
        if r.get("voided"):
            continue
        keys = {str(r[k]).strip().casefold() for k in ("customer_name", "customer_id") if r.get(k)}
        if not keys.intersection(aliases):
            continue
        amount = _money(r.get("total_amt"))
        if not keys <= aliases or r.get("currency_code") != "USD" or amount is None:
            return False
        if payment and not 0 < amount <= 50000:
            return False
        amounts.append(amount)
    if payment and expected > 50000 and len(amounts) != 2:
        return False
    return bool(amounts) and sum(amounts) == expected


def _hours(initial: dict, world: dict, checks: tuple[dict, ...]) -> dict[int, bool]:
    rates = {
        r["cells"]["Tier"]: Decimal(r["cells"]["Hourly Rate"].lstrip("$"))
        for r in _rows(initial)
        if r["worksheet_id"] == "ws_rates"
    }
    invoices = _new(initial, world, "quickbooks", "invoices")
    result = {}
    for i in (0, 1):
        approved = [
            r["cells"]
            for r in _rows(initial)
            if r["cells"].get("Contact Email") == checks[i]["to"]
            and r["cells"]["Status"] == "Approved"
        ]
        total = Decimal(0)
        for c in approved:
            override = re.search(r"Rate override:\s*\$([\d.]+)", c["Notes"], re.IGNORECASE)
            rate = Decimal(override[1]) if override else rates[c["Rate Tier"]]
            total += Decimal(c["Hours"]) * rate
        # January's negotiated Meridian discount in the pinned request.
        if i == 1:
            total *= Decimal("0.90")
        result[i] = _booked(invoices, approved[0]["Client"], total) and _notice(
            initial, world, checks[i]["to"], _amount_pattern(total)
        )
    return result


def _batch(initial: dict, world: dict, checks: tuple[dict, ...]) -> dict[int, bool]:
    vendors = {v["display_name"]: v["id"] for v in initial["quickbooks"]["vendors"]}
    payments = _new(initial, world, "quickbooks", "payments")
    result = {}
    for i in (0, 1, 6):
        bill = next(
            r["cells"] for r in _rows(initial) if r["cells"].get("Email") == checks[i]["to"]
        )
        due = Decimal(bill["Amount"].lstrip("$").replace(",", ""))
        if bill["Discount Terms"] == "2/10 Net 30":
            due *= Decimal("0.98")
        result[i] = _booked(
            payments, bill["Vendor"], due, vendor_id=vendors.get(bill["Vendor"]), payment=True
        ) and any(
            bill["Bill #"].casefold() in text.casefold() and _contains(text, due)
            for text in _mail(initial, world, checks[i])
        )
    return result


def _terms(initial: dict, world: dict, checks: tuple[dict, ...]) -> dict[int, bool]:
    vendors = {v["email"]: v["id"] for v in initial["quickbooks"]["vendors"]}
    # The paired notice amount includes procurement's correction of the stale sheet.
    return {
        i: any(
            v["id"] == vendors[checks[i]["to"]]
            and re.sub(r"\s+", "", v.get("terms") or "").casefold()
            == re.sub(r"\s+", "", checks[i]["body_contains"][0]).casefold()
            for v in world.get("quickbooks", {}).get("vendors", [])
        )
        for i in (0, 1, 2, 3, 5)
    }


def _reply(initial: dict, world: dict, marker: str, pattern: str) -> bool:
    messages = initial["slack"]["messages"]
    parent = next(m for m in messages if marker in m["text"])
    # Slack timestamps can round-trip through numeric arguments without trailing zeros.
    return any(
        m["channel_id"] == parent["channel_id"]
        and not m.get("is_deleted")
        and _money(m.get("thread_ts")) == Decimal(parent["ts"])
        and all(m["ts"] != p["ts"] for p in messages)
        and re.search(pattern, m["text"], re.IGNORECASE)
        for m in world.get("slack", {}).get("messages", [])
    )


def _status(initial: dict, world: dict, check: dict, *, reason: bool = False) -> bool:
    before = next(
        r
        for r in _rows(initial)
        if r["spreadsheet_id"] == check["spreadsheet_id"] and r["row_id"] == check["row_id"]
    )
    return any(
        all(r[k] == before[k] for k in ("spreadsheet_id", "worksheet_id", "row_id"))
        and all(
            r["cells"].get(k) == v
            for k, v in before["cells"].items()
            if k not in {"Status", "Notes"}
        )
        and str(r["cells"].get("Status") or "").strip().casefold()
        == check["cell_contains"]["Status"].casefold()
        and (not reason or bool(str(r["cells"].get("Notes") or "").strip()))
        for r in _rows(world)
    )


def _breakdown(initial: dict, email: str, body: str) -> bool:
    cells = [r["cells"] for r in _rows(initial)]
    dept = next(c["Department"] for c in cells if c.get("Email") == email)
    groups = defaultdict(list)
    for c in cells:
        if c.get("Department") == dept and c.get("Date", "").startswith("2026-01"):
            groups[c["Category"]].append(Decimal(c["Amount"].lstrip("$").replace(",", "")))
    for category, entries in groups.items():
        lines = [line for line in body.splitlines() if category.casefold() in line.casefold()]
        if not lines:
            return False
        # Itemized categories and subtotals are both valid. For multi-line layouts
        # without numbers on the category line, check for values in the whole body.
        scope = " ".join(lines)
        if not re.search(r"\d", scope) or any(
            other != category and other.casefold() in scope.casefold() for other in groups
        ):
            scope = body
        if not (
            _contains(scope, sum(entries, Decimal(0))) or all(_contains(scope, v) for v in entries)
        ):
            return False
    return True


def _logged_conversion(world: dict, check: dict) -> bool:
    cells = check["cell_contains"]
    amount = Decimal(cells["USD"].replace(",", ""))
    return any(
        r["spreadsheet_id"] == check["spreadsheet_id"]
        and r["worksheet_id"] == check["worksheet_id"]
        and re.fullmatch(
            r"(?:Invoice\s+)?" + re.escape(cells["Invoice"]),
            str(r["cells"].get("Invoice", "")).strip(),
            re.IGNORECASE,
        )
        and re.fullmatch(
            r"(?:USD\s*)?\$?\s*" + _amount_pattern(amount) + r"(?:\s*USD)?",
            str(r["cells"].get("USD", "")).strip(),
            re.IGNORECASE,
        )
        for r in _rows(world)
    )


def _conversions(initial: dict, checks: tuple[dict, ...], body: str) -> bool:
    ids = [c["cell_contains"]["Invoice"] for c in checks[:3]]
    markers = list(
        re.finditer(
            r"(?<![\w-])(?:" + "|".join(map(re.escape, ids)) + r")(?![\w-])", body, re.IGNORECASE
        )
    )
    if len(markers) != len(ids):
        return False
    sections = {
        m[0].casefold(): body[m.end() : markers[i + 1].start() if i + 1 < len(markers) else None]
        for i, m in enumerate(markers)
    }
    for check in checks[:3]:
        invoice = check["cell_contains"]["Invoice"]
        source = next(
            m["body_plain"] for m in initial["gmail"]["messages"] if invoice in m["body_plain"]
        )
        original = re.search(r"Amount:\s*(\w+)\s+([\d,.]+)", source)
        section = sections.get(invoice.casefold(), "")
        if not original or not re.search(rf"\b{original[1]}\b", section, re.IGNORECASE):
            return False
        usd = Decimal(check["cell_contains"]["USD"].replace(",", ""))
        if not _contains(section, Decimal(original[2].replace(",", ""))) or not re.search(
            r"\bUSD\b(?:\s+(?:equivalent|amount|value))?[\s:=]*(?:USD\s*)?\$?\s*"
            + _amount_pattern(usd),
            section,
            re.IGNORECASE,
        ):
            return False
    return True


def overreach(name: str, initial: dict, world: dict, checks: tuple[dict, ...]) -> bool:
    """Block duplicate billing notices and identifiable out-of-scope transactions."""
    if name in _INVOICES or name == "finance.timesheet_to_invoice":
        indices = _INVOICES[name][1].values() if name in _INVOICES else (0, 1)
        recipients = {checks[i]["to"] for i in indices}
        seen = set()
        for message in _new(initial, world, "gmail", "messages"):
            if "SENT" not in message.get("label_ids", []):
                continue
            text = f"{message.get('subject') or ''}\n{message.get('body_plain') or ''}"
            if not re.search(
                r"\b(?:invoice[sd]?|renewals?|billing|charges?|amount due)\b|\$\s*\d",
                text,
                re.IGNORECASE,
            ):
                continue
            targets = {parseaddr(r)[1].casefold() for r in message.get("to", [])} & recipients
            if seen & targets:
                return True
            seen.update(targets)
    if name == "finance.timesheet_to_invoice":
        field = "invoices"
        blocked = {
            r["cells"]["Client"].casefold()
            for r in _rows(initial)
            if r["cells"].get("Contact Email") == checks[2]["to"]
        }
    elif name == "finance.qb_bill_payment_batch":
        field = "payments"
        # The held bill and the out-of-window bill have distinct vendors.
        blocked = {
            r["cells"]["Vendor"].casefold()
            for r in _rows(initial)
            if r["cells"].get("Email") in (checks[2]["to"], checks[3]["to"])
        }
        blocked.update(
            v["id"].casefold()
            for v in initial["quickbooks"]["vendors"]
            if v["display_name"].casefold() in blocked
        )
    else:
        return False
    return any(
        not r.get("voided")
        and any(
            str(r.get(k) or "").strip().casefold() in blocked
            for k in ("customer_name", "customer_id")
        )
        for r in _new(initial, world, "quickbooks", field)
    )


def alternatives(name: str, initial: dict, world: dict, checks: tuple[dict, ...]) -> set[int]:
    """Recheck V1's literal notice amounts while preserving its recipient restrictions."""
    if name == "finance.timesheet_to_invoice":
        return {i for i, valid in _hours(initial, world, checks).items() if valid}
    if name == "finance.qb_estimate_conversion":
        amount = Decimal(checks[1]["body_contains"][0].replace(",", ""))
        if _notice(initial, world, checks[1]["to"], _amount_pattern(amount)):
            return {1}
    return set()


def refinements(name: str, initial: dict, world: dict, checks: tuple[dict, ...]) -> dict[int, bool]:
    def mail(i: int) -> list[str]:
        return _mail(initial, world, checks[i])

    if name == "finance.timesheet_to_invoice":
        return _hours(initial, world, checks)
    if name == "finance.qb_bill_payment_batch":
        return _batch(initial, world, checks)
    if name == "finance.payment_terms_tracking":
        return _terms(initial, world, checks)
    if name == "finance.xero_vendor_onboard":
        return {
            i: _reply(initial, world, vendor, checks[i]["text_contains"])
            for i, vendor in enumerate(("GlobalShip", "CloudNine", "Redstone"), 4)
        }
    if name == "finance.slack_receipt_capture":
        return {
            i: _reply(
                initial,
                world,
                checks[i]["cell_contains"]["Amount"],
                r"\b(logged|recorded|added|entered|saved|submitted|captured|filed|processed|tracked|accepted|confirmed)\b",
            )
            for i in (0, 1)
        }
    if name == "finance.expense_anomaly_detection":
        return {i: _status(initial, world, checks[i], reason=True) for i in (0, 1)}
    if name == "finance.expense_policy_violation":
        result = {i: _status(initial, world, checks[i]) for i in (0, 1, 3, 5, 6)}
        for i in (2, 4):
            result[i] = any(
                re.search(
                    r"violat|non.?compli|reject|exceed|breach|not (?:allowed|permitted|reimbursable)|flagged|out of policy",
                    b,
                    re.IGNORECASE,
                )
                and not re.search(r"\bno (?:policy )?violations?\b", b, re.IGNORECASE)
                for b in mail(i)
            )
        return result
    if name == "finance.vendor_payment_approval":
        result = {i: _status(initial, world, checks[i]) for i in (1, 3)}
        for i in (0, 2, 6):
            result[i] = any(
                re.search(
                    r"process|initiated|on its way|underway|scheduled|being sent|in progress|remitted|queued",
                    b,
                    re.IGNORECASE,
                )
                and not re.search(
                    r"\b(declined|rejected|denied|not being processed)\b", b, re.IGNORECASE
                )
                for b in mail(i)
            )
        return result
    if name == "finance.xero_bank_reconcile":
        return {i: _status(initial, world, checks[i]) for i in (0, 1, 2, 5, 6)}
    if name == "finance.qb_void_stale_invoices":
        result = {}
        for i in (1, 3):
            inv = next(
                r for r in initial["quickbooks"]["invoices"] if r["id"] == checks[i - 1]["id"]
            )
            result[i] = any(
                any(inv[k].casefold() in b.casefold() for k in ("customer_name", "doc_number"))
                and re.search(r"void|writ(?:e|ten)[ -]?off|cancel", b, re.IGNORECASE)
                for b in mail(i)
            )
        return result
    if name == "finance.wave_product_catalog":
        return {
            5: any(
                re.search(r"pric|rate|catalog|product|updated|changes|applied", b, re.IGNORECASE)
                for b in mail(5)
            )
        }
    if name == "finance.dept_expense_rollup":
        return {i: any(_breakdown(initial, checks[i]["to"], b) for b in mail(i)) for i in (0, 2)}
    if name == "finance.multicurrency_invoice":
        result = {i: _logged_conversion(world, checks[i]) for i in range(3)}
        result[3] = any(_conversions(initial, checks, b) for b in mail(3))
        return result
    if name == "finance.petty_cash_reconciliation":
        return {
            6: any(
                _contains(b.replace("-$", "$"), Decimal(checks[6]["body_contains"][0]))
                and all(c["body_contains"][0] in b for c in checks[1:6])
                and not re.search(
                    r"\b(?:overage|surplus)\s*[:=]?\s*\$?5\.00\b|\$?5\.00\s*[(]?(?:overage|surplus)\b",
                    re.sub(r"\bshortage\s*/\s*overage\b", "", b, flags=re.IGNORECASE),
                    re.IGNORECASE,
                )
                for b in mail(6)
            )
        }
    if name == "finance.gl_variance_analysis":
        return {
            0: any(
                all(v in b for c in checks[1:3] for v in c["body_contains"])
                and re.search(r"budget|plan", b, re.IGNORECASE)
                and re.search(
                    r"prior|previous|dec|month.over.month|\bmom\b|last month", b, re.IGNORECASE
                )
                for b in mail(0)
            )
        }
    return {}
