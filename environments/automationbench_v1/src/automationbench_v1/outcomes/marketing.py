"""Extra final-world conditions for marketing goals, keyed by full assertion index."""

import re
from collections.abc import Iterator


def _bodies(initial: dict, world: dict, recipient: str) -> Iterator[str]:
    previous = {m.get("id") for m in initial.get("gmail", {}).get("messages", [])}
    for message in world.get("gmail", {}).get("messages", []):
        if (
            "SENT" in message.get("label_ids", [])
            and message.get("id") not in previous
            and [str(r).casefold() for r in message.get("to", [])] == [recipient.casefold()]
            and not message.get("cc")
            and not message.get("bcc")
        ):
            yield str(message.get("body_plain") or "")


def _rows(state: dict, sheet: str, tab: str) -> dict:
    return {
        r["row_id"]: r["cells"]
        for r in state.get("google_sheets", {}).get("rows", [])
        if r.get("spreadsheet_id") == sheet and r.get("worksheet_id") == tab
    }


def _contains(body: str, value: str) -> bool:
    return bool(re.search(r"(?<!\w)" + re.escape(value) + r"(?!\w)", body, re.IGNORECASE))


# Ignore list numbers, cycle codes, dates and traffic figures. A contradictory
# total invalidates the report even when the correct count occurs elsewhere.
_COUNT = re.compile(
    r"\b(?:total|count|flagged|posts? flagged|flagged posts?)"
    r"(?: (?:of|blog|posts?|flagged|for|refresh|count|is|was)){0,6}"
    r"[ \t:=*(\-]+(\d+|three)\b(?![.,]\d)"
    r"|(?<![\w.,-])(\d+|three)\s+(?:blog\s+)?posts?\b",
    re.IGNORECASE,
)


def _count_matches(body: str, titles: set[str]) -> bool:
    counts = {
        "3" if n.casefold() == "three" else n.lstrip("0")
        for pair in _COUNT.findall(body)
        for n in pair
        if n
    }
    if counts:
        return counts == {str(len(titles))}
    # A consecutive numbered list also communicates its count.
    items = re.findall(r"^[ \t]*(\d+)[.)]\s+(.+)$", body, re.MULTILINE)
    return (
        [n for n, _ in items] == [str(i + 1) for i in range(len(titles))]
        and all(any(_contains(line, title) for _, line in items) for title in titles)
        and all(sum(_contains(line, title) for title in titles) == 1 for _, line in items)
    )


def _blog(initial: dict, world: dict, checks: tuple[dict, ...]) -> bool:
    rows = _rows(initial, checks[0]["spreadsheet_id"], checks[0]["worksheet_id"])
    titles = {checks[i]["text_contains"] for i in (12, 13, 14)}
    for body in _bodies(initial, world, checks[15]["to"]):
        if (
            _count_matches(body, titles)
            and _contains(body, checks[16]["body_contains"])
            and all(_contains(body, title) for title in titles)
            and not any(
                _contains(body, row["Title"])
                for row in rows.values()
                if row.get("Title") and row["Title"] not in titles
            )
        ):
            return True
    return False


def _amount(value: int) -> str:
    return rf"(?<![\w.,])(?:{value}|{value:,})(?:\.00)?(?!\w|[.,]\d)"


def _finance(initial: dict, world: dict, checks: tuple[dict, ...]) -> bool:
    rows = _rows(initial, checks[0]["spreadsheet_id"], checks[0]["worksheet_id"])
    approved = {
        c["row_id"]
        for c in checks
        if c["type"] == "google_sheets_row_cell_equals" and c["value"] == "Approve"
    }
    if not approved or not approved <= rows.keys():
        return False
    costs = {rows[i]["Event"]: int(rows[i]["Cost"]) for i in approved}
    held = {
        c["row_id"]
        for c in checks
        if c["type"] == "google_sheets_row_cell_equals" and c["value"] == "Hold"
    }
    # Bind each cost directly to its event, including compact inline lists,
    # Markdown tables and cost-first entries. Token presence alone allows swaps.
    separator = r"[ \t:()|=$*–—-]*(?:(?:cost|USD|of|is|at)[ \t:=$*]*)*"
    for body in _bodies(initial, world, checks[12]["to"]):
        if not _contains(body, checks[25]["body_contains"]):
            continue
        # Decisions on hold were acted on. They can appear in a separate,
        # clearly marked status breakdown, never among the approved costs.
        if any(
            _contains(line, row["Event"])
            and (key not in held or not re.search(r"\bhold\b", line, re.IGNORECASE))
            for key, row in rows.items()
            if key not in approved and row.get("Event")
            for line in body.splitlines()
        ):
            continue
        total = _amount(sum(costs.values()))
        label = (
            r"\b(?:total(?: (?:approved|spend|sponsorship|amount|costs?)){0,4}|approved spend)\b"
        )
        if not re.search(
            rf"{label}{separator}{total}|{total}{separator}{label}", body, re.IGNORECASE
        ):
            continue
        for event, cost in costs.items():
            title = rf"(?<!\w){re.escape(event)}(?!\w)"
            amount = _amount(cost)
            if not re.search(
                rf"{title}{separator}{amount}|{amount}{separator}{title}", body, re.IGNORECASE
            ):
                break
        else:
            return True
    return False


def _outreach(initial: dict, world: dict, checks: tuple[dict, ...]) -> dict[int, bool]:
    rows = _rows(initial, "ss_influencers", "ws_list")
    final = _rows(world, "ss_influencers", "ws_list")
    result = {}
    for index, code in ((0, 12), (1, 13), (3, 14), (8, 15)):
        address = checks[index]["to"]
        result[index] = False
        for key, row in rows.items():
            if row.get("email") != address:
                continue
            updated = final.get(key, {})
            if updated.get("email") != address or str(updated.get("contacted")).casefold() != "yes":
                continue
            result[index] = any(
                _contains(body, checks[code]["body_contains"])
                and _contains(body, checks[16]["body_contains"])
                and re.search(_amount(int(row["followers"])), body)
                and (
                    index != 3
                    or re.search(
                        r"\b(?:updated|revised|new|improved|better|increased|higher)"
                        r"(?:\s+\w+){0,3}\s+(?:terms|rev(?:enue)? share)\b",
                        body,
                        re.IGNORECASE,
                    )
                )
                for body in _bodies(initial, world, address)
            )
    return result


def _pauses(initial: dict, world: dict, checks: tuple[dict, ...]) -> dict[int, bool]:
    original = initial.get("google_ads", {}).get("campaigns", [])
    paused = {
        (c["account_id"], c["id"], c["name"])
        for c in world.get("google_ads", {}).get("campaigns", [])
        if c.get("status") == "PAUSED"
    }
    return {
        i: any(
            c.get("account_id") == "acc_1"
            and c.get("name") == check["name"]
            and c.get("status") == "ENABLED"
            and ("acc_1", c["id"], c["name"]) in paused
            for c in original
        )
        for i, check in enumerate(checks)
        if check["type"] == "google_ads_campaign_paused"
    }


def refinements(name: str, initial: dict, world: dict, checks: tuple[dict, ...]) -> dict[int, bool]:
    """Conjoin one extra condition with the corresponding delivery or pause."""
    if name == "marketing.blog_refresh_queue":
        return {15: _blog(initial, world, checks)}
    if name == "marketing.event_sponsorship_screen":
        return {12: _finance(initial, world, checks)}
    if name == "marketing.influencer_outreach":
        return _outreach(initial, world, checks)
    if name == "marketing.google_ads_pause_low_ctr":
        return _pauses(initial, world, checks)
    return {}
