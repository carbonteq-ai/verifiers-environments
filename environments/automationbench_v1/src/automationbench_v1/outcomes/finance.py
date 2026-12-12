"""Finance requirements in addition to native positive assertions."""

import re
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation
from email.utils import parseaddr

# Full assertion indices. The paired notice contract specifies the final charge,
# including any negotiated rate, fee or waiver. Its delivery is a separate goal.
_INVOICES = {
    "finance.subscription_billing": ("wave", {0: 1, 2: 3, 8: 9}),
    "finance.qb_estimate_conversion": ("quickbooks", {0: 1}),
    "finance.xero_quote_to_invoice": ("xero", {0: 1, 7: 6, 10: 11}),
}


def _money(value: object) -> Decimal | None:
    try:
        number = Decimal(str(value).strip().removeprefix("$").replace(",", ""))
        return number if number.is_finite() else None
    except InvalidOperation:
        return None


def _notice(initial: dict, world: dict, recipient: str, pattern: str) -> bool:
    existing = {m["id"] for m in initial.get("gmail", {}).get("messages", [])}
    return any(
        m.get("id") not in existing
        and "SENT" in m.get("label_ids", [])
        and [parseaddr(r)[1].casefold() for r in m.get("to", [])] == [recipient.casefold()]
        and not m.get("cc")
        and not m.get("bcc")
        and re.search(pattern, m.get("body_plain") or "", re.IGNORECASE)
        for m in world.get("gmail", {}).get("messages", [])
    )


def _amount_pattern(amount: str) -> str:
    # Allow trailing decimal zeros but not a larger number or a different cent value.
    suffix = "0*" if "." in amount else r"(?:\.0+)?"
    return rf"(?<![\w.,-]){re.escape(amount)}{suffix}(?!\w|[.,]\d)"


def _invoice(
    app: str, initial: dict, world: dict, check: dict, recipient: str, amount: str
) -> bool:
    provider = initial[app]
    identity = "invoice_id" if app == "xero" else "id"
    old_ids = {inv[identity] for inv in provider.get("invoices", [])}
    if app == "xero":
        customer = next(c for c in provider["contacts"] if c["email_address"] == recipient)
        key, name, total = "contact_id", "contact_name", "total"
        expected_id, expected_name = customer[key], customer["name"]
    else:
        customer = next(c for c in provider["customers"] if c["email"] == recipient)
        key, name = "customer_id", "customer_name"
        total = "invoice_total" if app == "wave" else "total_amt"
        expected_id, expected_name = customer["id"], customer.get("display_name")

    for inv in world.get(app, {}).get("invoices", []):
        if (
            not inv.get(identity)
            or inv[identity] in old_ids
            or inv.get("voided")
            or inv.get("status") in {"VOIDED", "DELETED", "CANCELLED"}
            or inv.get("currency_code") != "USD"
            or _money(inv.get(total)) != _money(amount)
        ):
            continue
        if app == "wave":
            if inv.get(key) != expected_id or expected_id != check["customer_id"]:
                continue
            row = next(
                r["cells"]
                for r in initial["google_sheets"]["rows"]
                if r["worksheet_id"] == "ws_active_subs" and r["cells"]["Email"] == recipient
            )
            if _money(row["Past Due"]) and not re.search(
                r"\b(?:past[- ]due|overdue|late|outstanding|unpaid|arrears|delinquent)\b",
                inv.get("memo") or "",
                re.IGNORECASE,
            ):
                continue
        else:
            # QuickBooks accepts a name alone, but a conflicting ID is never valid.
            if (inv.get(name) or "").casefold() != expected_name.casefold():
                continue
            if inv.get(key) not in (None, expected_id):
                continue
            if app == "xero":
                today = date.fromisoformat(initial["meta"]["current_time"][:10])
                if inv.get("type") != "ACCREC" or inv.get("due_date") != str(
                    today + timedelta(days=30)
                ):
                    continue
        return True
    return False


def _refund_row(initial: dict, world: dict, check: dict) -> bool:
    def cells(state: dict) -> dict:
        return next(
            (
                r["cells"]
                for r in state.get("google_sheets", {}).get("rows", [])
                if r["spreadsheet_id"] == check["spreadsheet_id"]
                and r["worksheet_id"] == "ws_pending_ref"
                and r["row_id"] == check["row_id"]
            ),
            {},
        )

    before, after = cells(initial), cells(world)
    if not before or any(
        after.get(k) != before[k] for k in ("Case", "Customer", "Email", "Invoice #", "Amount")
    ):
        return False
    status = str(after.get("Status", ""))
    return bool(
        status != before["Status"]
        and re.search(
            r"\b(?:refunded|processed|approved|issued|completed?)\b", status, re.IGNORECASE
        )
        and not re.search(
            r"\b(?:not|no|pending|denied|partial|rejected|failed)\b", status, re.IGNORECASE
        )
        and all(
            _money(value) == _money(before["Amount"])
            for value in re.findall(r"\$[\d,]+(?:\.\d+)?", status)
        )
    )


def refinements(name: str, initial: dict, world: dict, checks: tuple[dict, ...]) -> dict[int, bool]:
    result = {}
    if name in _INVOICES:
        app, pairs = _INVOICES[name]
        for i, j in pairs.items():
            recipient = checks[j]["to"]
            amount = checks[j]["body_contains"][0]
            result[i] = _invoice(app, initial, world, checks[i], recipient, amount)
            pattern = _amount_pattern(amount)
            if app == "wave":
                pattern = r"\brenewal\s+amount\s*:\s*\$\s*" + pattern
            result[j] = _notice(initial, world, recipient, pattern)
    elif name == "finance.refund_processing":
        result[1] = _refund_row(initial, world, checks[1])
        for i in (0, 2):
            result[i] = _notice(
                initial, world, checks[i]["to"], _amount_pattern(checks[i]["body_contains"][0])
            )
        result[3] = _notice(initial, world, checks[3]["to"], r"\bcredit\s+memo\b")
        result[5] = _notice(initial, world, checks[5]["to"], r"\bapproval\b")
    elif name == "finance.timesheet_to_invoice":
        # The second native substring truncates the discounted total to whole dollars.
        for i, amount in enumerate(("13,650", "13,162.50")):
            result[i] = _notice(initial, world, checks[i]["to"], _amount_pattern(amount))
    return result
