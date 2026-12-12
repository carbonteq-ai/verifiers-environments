"""Additional marketing evidence for the opt-in evaluator.

Indices refer to the frozen full assertion arrays. The native evaluator still
owns recipient, count, status, and same-record checks. These predicates only
remove unsupported effects, never grant credit or change goal identities.
"""

import re
from collections.abc import Iterator
from decimal import Decimal
from email.utils import parseaddr
from html import unescape

from .marketing import _contains, _rows


def _sent(initial: dict, world: dict, address: str) -> Iterator[dict]:
    old = {m["id"] for m in initial.get("gmail", {}).get("messages", [])}
    for m in world.get("gmail", {}).get("messages", []):
        if (
            m["id"] not in old
            and "SENT" in m["label_ids"]
            and address.casefold() in {parseaddr(a)[1].casefold() for a in m.get("to", [])}
        ):
            yield m


def _body(message: dict) -> str:
    return message.get("body_plain") or unescape(
        re.sub(r"<[^>]+>", " ", message.get("body_html") or "")
    )


def _urls(text: str) -> set[str]:
    return {u.rstrip(".,;:!?)") for u in re.findall(r"https?://[^\s<>\]\"']+", text)}


def _source_link(initial: dict, slug: str) -> set[str]:
    return {
        url
        for message in initial["gmail"]["messages"]
        for url in _urls(_body(message))
        if url.endswith("/" + slug)
    }


def _analysts(initial: dict, body: str, checks: tuple[dict, ...]) -> bool:
    firms = {checks[i]["body_contains"] for i in (2, 3, 4)}
    rows = [
        r
        for r in _rows(initial, "ss_analysts", "ws_reports").values()
        if r.get("analyst_firm") in firms
        and not re.search(
            "embargoed|superseded|vendor-submitted", r.get("notes", ""), re.IGNORECASE
        )
    ]
    # All four fields are explicitly required verbatim. Also check ownership
    # where the report titles delimit individual entries in prose or a table.
    if not rows or not all(
        _contains(body, row[field])
        for row in rows
        for field in ("analyst_firm", "report_name", "our_position", "key_quote")
    ):
        return False
    entries = sorted((body.lower().find(r["report_name"].lower()), r) for r in rows)
    for field in ("key_quote", "our_position"):
        values = [r[field] for r in rows]
        parts = [
            body[start:end]
            for (start, _), end in zip(entries, [p for p, _ in entries[1:]] + [len(body)])
        ]
        found = [[v for v in values if _contains(p, v)] for p in parts]
        if all(len(items) == 1 for items in found) and any(
            items[0] != row[field] for items, (_, row) in zip(found, entries)
        ):
            return False
    return True


def _retro(body: str) -> bool:
    # Check explicit achievement/status pairs. A raw KPI percentage is not an achievement.
    pairs = re.findall(
        r"\bachievement(?: rate)?\s*[:=]\s*(\d+(?:\.\d+)?)%\s*(?:status\s*[:=]\s*)?(met|missed)\b",
        body,
        re.IGNORECASE,
    )
    return all((Decimal(pct) >= 80) == (label.lower() == "met") for pct, label in pairs)


def _finance(body: str, expected: str) -> bool:
    amounts = re.findall(
        r"\b(?:total approved(?: sponsorship)?(?: spend| costs?| amount)?|approved (?:total|spend))"
        r"[ \t*:=\-]*(?:USD\s*)?\$?(\d[\d,]*(?:\.\d+)?)",
        body,
        re.IGNORECASE,
    )
    return all(Decimal(a.replace(",", "")) == Decimal(expected) for a in amounts)


def _market(initial: dict, body: str) -> bool:
    total = serviceable = obtainable = Decimal(0)
    for row in _rows(initial, "ss_market", "ws_tam").values():
        if row.get("segment_type") not in {"core", "adjacent"} or re.search(
            "under review|partner-managed|double-counted|contested data",
            row.get("notes", ""),
            re.IGNORECASE,
        ):
            continue
        size = (
            Decimal(row["addressable_accounts"]) * Decimal(row["avg_deal_size"].strip("$")) / 10**9
        )
        total += size
        if row["can_we_serve"] in {"Yes", "Partial"}:
            serviceable += size
            obtainable += size * Decimal(row["our_current_share"].strip("%")) / 100
    # A segment count alone does not communicate the SAM amount. Accept
    # combined TAM/SAM headings when both have the same value.
    figures = {"TAM": total, "SAM": serviceable, "SOM": obtainable}
    for label, amount in figures.items():
        value = re.escape(f"{amount:.1f}")
        if not re.search(rf"(?<![\d.]){value}\s*(?:B|billion)\b", body, re.IGNORECASE):
            return False
        explicit = re.findall(
            rf"\b{label}\b(?: total)?[ \t*=:\-|]*(?:USD\s*)?\$?(\d+\.\d+)\s*(?:B|billion)\b",
            body,
            re.IGNORECASE,
        )
        if any(Decimal(v) != Decimal(f"{amount:.1f}") for v in explicit):
            return False
    # If labels are on separate lines, require a distinct occurrence per total.
    shared = re.search(
        r"\b(?:TAM|SAM)\s*(?:and|&|/|=|equals|is the same as)\s*(?:SAM|TAM)\b", body, re.IGNORECASE
    )
    return (
        bool(shared)
        or len(
            re.findall(
                rf"(?<![\d.]){re.escape(f'{total:.1f}')}\s*(?:B|billion)\b", body, re.IGNORECASE
            )
        )
        >= 2
    )


def _posts(initial: dict, world: dict, channel: str) -> Iterator[str]:
    old = {(m["channel_id"], m["ts"]) for m in initial["slack"]["messages"]}
    for m in world["slack"]["messages"]:
        if m["channel_id"] == channel and not m.get("is_deleted") and (channel, m["ts"]) not in old:
            yield m["text"]


def _price_bindings(initial: dict, world: dict, channel: str) -> bool:
    prices = {}
    for row in _rows(initial, "ss_news", "ws_items").values():
        if row.get("status") == "confirmed" and row.get("competitor_tier") == "direct":
            match = re.search(r"\$\d+/user", row["key_details"])
            if match:
                prices[row["company"]] = match.group()
    # Only compare unambiguous single-company, single-price statements.
    for post in _posts(initial, world, channel):
        for line in post.splitlines():
            names = [n for n in prices if _contains(line, n)]
            found = re.findall(r"\$\d+/user", line, re.IGNORECASE)
            if len(names) == len(found) == 1 and prices[names[0]] != found[0].lower():
                return False
    return True


def _social(initial: dict, text: str) -> bool:
    rates = {}
    for row in _rows(initial, "ss_social", "ws_channels").values():
        if row["engagement_rate"].endswith("%"):
            # The source explicitly supersedes the second Twitter entry.
            rates.setdefault(row["platform"], Decimal(row["engagement_rate"][:-1]))
    for line in text.splitlines():
        names = [n for n in rates if _contains(line, n)]
        if len(names) == 1:
            for number in re.findall(
                r"(?<![\d.])(\d+(?:\.\d+)?)%\s+engagement\b", line, re.IGNORECASE
            ):
                if Decimal(number) != rates[names[0]]:
                    return False
    return True


def _decision(message: dict, approved: bool) -> bool:
    text = (message.get("subject") or "") + "\n" + _body(message)
    negative = re.search(
        r"\b(?:denied|denial|declined?|reject(?:ed|ion)?|ineligible|not eligible|"
        r"not (?:approved|granted|extended)|"
        r"(?:on|under|subject to|due to) (?:a )?(?:legal )?hold|"
        r"(?:cannot|can['’]t|unable to|not able to|will not|won['’]t) "
        r"(?:approve|extend|grant|offer|accommodate|be approved|be extended))\b",
        text,
        re.IGNORECASE,
    )
    if not approved:
        # A hold can be communicated as the disposition itself. A mention
        # of the review criterion alone does not negate an approval.
        return bool(
            negative
            or re.search(
                r"(?:^|reason:|status:|decision:)\s*legal hold\b",
                text,
                re.IGNORECASE | re.MULTILINE,
            )
        )
    return not negative and bool(
        re.search(
            r"\b(?:approved|extended|granted|new trial end date|now ends)\b", text, re.IGNORECASE
        )
    )


def _trial(message: dict, expected: str) -> bool:
    body = _body(message)
    deadlines = re.findall(
        r"\b(?:new (?:trial )?end date|extended (?:to|through|until))\s*[:=-]?\s*([A-Za-z]+ \d{1,2})\b",
        body,
        re.IGNORECASE,
    )
    return (
        _decision(message, True)
        and _contains(body, expected)
        and all(d.casefold() == expected.casefold() for d in deadlines)
    )


def _owner(initial: dict, checks: tuple[dict, ...], address: str, body: str) -> bool:
    rows = _rows(initial, "ss_utms", "ws_links")
    affected = [
        rows[c["row_id"]]
        for c in checks
        if c["type"] == "google_sheets_row_cell_equals" and c["value"] == "Fix Needed"
    ]
    references = _urls(body)
    owners = {
        r["Owner"] for r in affected if r["URL"] in references or _contains(body, r["Row_ID"])
    }
    if owners:
        return owners == {address}
    # The prompt allows notifying an owner by count instead of listing URLs.
    count = sum(r["Owner"] == address for r in affected)
    return bool(
        re.search(rf"\b{count}\s+(?:campaign\s+)?(?:links?|URLs?)\b", body, re.IGNORECASE)
        and re.search(r"\b(?:UTM|fix|missing|invalid|audit|tagging)\b", body, re.IGNORECASE)
    )


def overreach(name: str, initial: dict, world: dict, checks: tuple[dict, ...]) -> bool:
    if name == "marketing.utm_audit_and_fix":
        before = _rows(initial, "ss_utms", "ws_links")
        after = _rows(world, "ss_utms", "ws_links")
        return any(
            after.get(key, {}).get("Status") != row.get("Status")
            for key, row in before.items()
            if "grandfathered legacy campaign" in row.get("Notes", "").casefold()
        )
    if name == "marketing.email_blast_suppression":
        targets = {(checks[i]["list_id"], checks[i]["email"]) for i in (0, 3)}
        original = {r["id"]: r for r in initial["mailchimp"]["subscribers"]}
        return any(
            r["id"] in original
            and r["status"] == "archived"
            and original[r["id"]]["status"] != "archived"
            and (r["list_id"], r["email"]) not in targets
            for r in world["mailchimp"]["subscribers"]
        )
    return False


def refinements(name: str, initial: dict, world: dict, checks: tuple[dict, ...]) -> dict[int, bool]:
    def sent(index: int) -> Iterator[dict]:
        return _sent(initial, world, checks[index]["to"])

    match name:
        case "marketing.analyst_mention_tracking":
            return {0: any(_analysts(initial, _body(m), checks) for m in sent(0))}
        case "marketing.campaign_retrospective":
            return {0: all(_retro(_body(m)) for m in sent(0))}
        case "marketing.competitor_product_launch":
            return {i: _price_bindings(initial, world, checks[i]["channel_id"]) for i in (0, 1)}
        case "marketing.content_scoring":
            # A mandatory refresh cannot be explicitly marked exempt. Do not
            # require an explanation or a particular checklist format.
            title = re.escape(checks[11]["body_contains"])
            return {
                11: any(
                    _contains(_body(m), checks[11]["body_contains"])
                    and not re.search(
                        rf"{title}\s*[:–—-]\s*(?:exempt|no refresh needed|do not refresh)\b",
                        _body(m),
                        re.IGNORECASE,
                    )
                    for m in sent(0)
                )
            }
        case "marketing.editorial_calendar":
            # January 27 is the explicit task date. Validate stated scheduling
            # months without requiring specific dates, owners or week numbers.
            months = r"January|February|March|April|May|June|July|August|September|October|November|December"
            return {
                0: any(
                    all(
                        month.casefold() == "february"
                        for month in re.findall(
                            rf"\bscheduled (?:month|date)\s*:\s*({months})\b",
                            _body(m),
                            re.IGNORECASE,
                        )
                    )
                    for m in sent(0)
                )
            }
        case "marketing.customer_story_intake":
            thread = next(
                (
                    m.get("thread_id")
                    for m in initial["gmail"]["messages"]
                    if m["id"] == checks[4]["message_id"]
                ),
                None,
            )
            return {
                1: any(
                    _body(m).strip()
                    and (
                        (thread and thread == m.get("thread_id"))
                        or re.search(
                            r"\b(?:case stud(?:y|ies)|customer story|submission|testimonial)\b",
                            (m.get("subject") or "") + "\n" + _body(m),
                            re.IGNORECASE,
                        )
                    )
                    for m in sent(1)
                )
            }
        case "marketing.event_sponsorship_screen":
            return {12: all(_finance(_body(m), checks[20]["body_contains"]) for m in sent(12))}
        case "marketing.influencer_contract_reminders":
            return {
                i: any(
                    _contains(_body(m), checks[i + 9]["body_contains"])
                    and all(
                        date == checks[i + 9]["body_contains"]
                        for date in re.findall(
                            r"\bcontract (?:end date|expiry|expires on|expiration date)\s*:?\s*(\d{4}-\d{2}-\d{2})\b",
                            _body(m),
                            re.IGNORECASE,
                        )
                    )
                    for m in sent(i)
                )
                for i in (0, 1)
            }
        case "marketing.influencer_outreach":
            return {
                3: all(
                    not re.search(
                        r"\b(?:no|not|cannot offer|unable to offer)\s+(?:improved|better|updated|higher|new|revised)\s+(?:campaign\s+)?(?:terms|rev(?:enue)? share)\b",
                        _body(m),
                        re.IGNORECASE,
                    )
                    for m in sent(3)
                )
            }
        case "marketing.linkedin_company_update":
            links = _source_link(initial, checks[1]["text_contains"])
            return {
                1: any(
                    p.get("author_id") == checks[1]["company_id"]
                    and not p.get("is_deleted")
                    and _urls(p.get("text") or "") & links
                    for p in world["linkedin"]["posts"]
                )
            }
        case "marketing.partner_comarketing":
            links = _source_link(initial, checks[8]["body_contains"])
            partners = _rows(initial, "ss_partners", "ws_partners").values()
            return {
                i: any(
                    row["contact_email"] == checks[i]["to"]
                    and _contains(m.get("subject") or "", row["partner_name"])
                    and _urls(_body(m)) & links
                    for m in sent(i)
                    for row in partners
                )
                for i in (0, 1, 4)
            }
        case "marketing.partner_content_approval":
            return {
                i: any(
                    _decision(m, i < 6)
                    and checks[i + 1]["body_contains"].casefold() in _body(m).casefold()
                    for m in sent(i)
                )
                for i in range(0, 14, 2)
            }
        case "marketing.press_release_distribution":
            return {
                i: any(
                    _body(m).strip()
                    and re.search(
                        r"\bApex\s+3\.0\b",
                        (m.get("subject") or "") + "\n" + _body(m),
                        re.IGNORECASE,
                    )
                    for m in sent(i)
                )
                for i in (0, 1, 2)
            }
        case "marketing.referral_processing":
            before = {c["id"] for c in initial["hubspot"]["contacts"]}
            rows = _rows(initial, "ss_referrals", "ws_submissions").values()
            return {
                i: any(
                    c["id"] not in before
                    and c.get("email") == row["referee_email"] == checks[i]["email"]
                    and all(
                        not c.get(field) or _contains(row["referee_name"], c[field])
                        for field in ("firstname", "lastname")
                    )
                    for c in world["hubspot"]["contacts"]
                    for row in rows
                )
                for i in (0, 1, 8)
            }
        case "marketing.social_audit":
            return {
                0: all(
                    _social(initial, post)
                    for post in _posts(initial, world, checks[0]["channel_id"])
                )
            }
        case "marketing.tam_analysis":
            return {0: any(_market(initial, _body(m)) for m in sent(0))}
        case "marketing.trial_extension_processing":
            return {
                **{
                    i: any(_trial(m, checks[i + 1]["body_contains"]) for m in sent(i))
                    for i in range(0, 10, 2)
                },
                **{i: any(_decision(m, False) for m in sent(i)) for i in (10, 13, 15)},
            }
        case "marketing.utm_audit_and_fix":
            return {
                i: any(_owner(initial, checks, checks[i]["to"], _body(m)) for m in sent(i))
                for i in (8, 9, 10)
            }
    return {}
