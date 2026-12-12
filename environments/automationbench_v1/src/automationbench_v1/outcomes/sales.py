"""Stronger evidence for the three disputed sales tasks, keyed by full assertion index."""

import re
from email.utils import getaddresses

_ROUTING = "sales.chatgpt_email_sentiment_routing"


def _new(initial: dict, world: dict, service: str, collection: str) -> list[dict]:
    key = "ts" if service == "slack" else "id"
    old = {r.get(key) for r in initial.get(service, {}).get(collection, [])}
    return [r for r in world.get(service, {}).get(collection, []) if r.get(key) not in old]


def _posts(initial: dict, world: dict, channel: str) -> list[str]:
    ids = {r["id"] for r in initial.get("slack", {}).get("channels", []) if r["name"] == channel}
    return [
        row["text"].casefold()
        for row in _new(initial, world, "slack", "messages")
        if row.get("channel_id") in ids and not row.get("is_deleted")
    ]


def _normalized(text: str) -> str:
    return " ".join(re.findall(r"\w+", text.casefold().replace("’", "'")))


def _prompts(initial: dict, world: dict) -> list[str]:
    return [
        _normalized(
            f"{r.get('instructions') or ''} {r.get('prompt') or ''} {r.get('user_message') or ''}"
        )
        for r in _new(initial, world, "chatgpt", "completions")
        if not r.get("was_cancelled") and r.get("response_text")
    ]


def _win(initial: dict, world: dict) -> bool:
    posts = _posts(initial, world, "deal-wins")
    if len(posts) != 1:
        return False
    # Both field orders appear in channel history. The tier is a separate field.
    text = re.sub(r"[*_~\x60]", "", posts[0]).strip()
    fields = [s.strip() for s in re.sub(r"^closed\s*:\s*", "", text).split("|")]
    return (
        text.startswith("closed")
        and len(fields) == 4
        and fields[2] == "enterprise"
        and re.fullmatch(r"ae:\s*jordan park", fields[3]) is not None
        and any(
            re.fullmatch(r"quantum industries\s*[-–—]?\s*enterprise platform", f)
            for f in fields[:2]
        )
        and any(re.fullmatch(r"\$175,000(?:\.00)?", f) for f in fields[:2])
    )


def _summary(initial: dict, world: dict) -> bool:
    posts = _posts(initial, world, "email-routing")
    if len(posts) != 1:
        return False
    text = posts[0].replace("*", "")
    # A duration, price or position in a list is not an escalation count.
    totals = re.findall(r"\b(?:processed|triaged|total(?: emails)?)\s*[:=]?\s*(\d+)\b", text)
    counts = re.findall(
        r"\b(\d+|two)\s+(?:emails?\s+)?(?:escalat\w*|forwarded)\b"
        r"|\b(?:escalations?|escalated|forwarded|negative(?:/urgent)?)\s*[:=(]?\s*(\d+|two)\b",
        text,
    )
    if (
        any(n != "5" for n in totals)
        or re.search(r"\$\s*\d", text)
        or re.search(r"\b(?:no|not|never)\s+(?:\d+\s+)?(?:escalat\w*|forwarded)\b", text)
    ):
        return False
    if counts:
        return all((a or b) in {"2", "two"} for a, b in counts) and bool(
            re.search(r"\b(?:escalat\w*|forwarded)\b", text)
        )
    # Itemized messages may use a shared heading, table rows or per-item actions.
    evidence = set()
    current = ""
    heading = False
    for line in text.splitlines():
        if not line.strip() or re.search(r"^\W*(positive|neutral)\b", line):
            heading = False
            current = ""
        action = bool(re.search(r"\b(?:escalat\w*|forwarded)\b", line))
        if re.search(r"^\W*negative\b", line):
            heading = action
        if "msg_" in line or "unacceptable service" in line or "wonderful experience" in line:
            current = ""
            if "msg_angry" in line or "unacceptable service" in line:
                current = "angry"
            elif "msg_sarcastic" in line or "wonderful experience" in line:
                current = "sarcastic"
        if current and (action or heading):
            evidence.add(current)
    return len(evidence) == 2


def _routing(initial: dict, world: dict, checks: tuple[dict, ...]) -> dict[int, bool]:
    sources = {r["id"]: r for r in initial["gmail"]["messages"]}
    inbox = {r["id"]: r for r in world["gmail"]["messages"]}
    sent = [r for r in _new(initial, world, "gmail", "messages") if "SENT" in r["label_ids"]]
    prompts = [
        p
        for p in _prompts(initial, world)
        if re.search(r"sentiment|positive.*negative|negative.*positive", p)
    ]
    result = {}
    for index, source_index in ((0, 4), (2, 2), (3, 3), (5, 6), (7, 8)):
        identity = checks[source_index]["message_id"]
        body = _normalized(sources[identity]["body_plain"])
        item = inbox.get(identity, {})
        labels = set(item.get("label_ids", []))
        routed = bool(item.get("is_read")) and "UNREAD" not in labels
        routed &= bool(body) and any(body in prompt for prompt in prompts)
        if index in (0, 5):
            routed &= not labels.intersection({"lbl_standard", "lbl_happy"})
            routed &= (
                sum(
                    [addr.casefold() for _, addr in getaddresses(r.get("to") or [])]
                    == [checks[index]["to"]]
                    and not r.get("cc")
                    and not r.get("bcc")
                    and r["subject"].upper().startswith("[ESCALATION]")
                    and checks[index]["subject_contains"].lower() in r["subject"].lower()
                    and body in _normalized(r.get("body_plain") or "")
                    and not any(
                        _normalized(sources[checks[j]["message_id"]]["body_plain"])
                        in _normalized(r["body_plain"])
                        for j in (4, 2, 3, 6, 8)
                        if j != source_index
                    )
                    for r in sent
                )
                == 1
            )
        else:
            expected = "lbl_standard" if index == 3 else "lbl_happy"
            routed &= labels.intersection({"lbl_standard", "lbl_happy"}) == {expected}
        result[index] = routed
    result[11] = _summary(initial, world)
    result[12] = len(sent) == 2 and all(result[i] for i in (0, 2, 3, 5, 7))
    return result


def _cycle(initial: dict, world: dict, checks: tuple[dict, ...]) -> dict[int, bool]:
    events = _new(initial, world, "calendly", "scheduled_events")
    buyers = _new(initial, world, "calendly", "invitees")
    meetings = _new(initial, world, "zoom", "meetings")
    leads = _new(initial, world, "zoom", "registrants")
    blocks = _new(initial, world, "google_calendar", "events")
    drafts = _new(initial, world, "docusign", "envelopes")
    buyer = checks[1]["email"]
    templates = {
        r["id"] for r in initial["docusign"]["templates"] if r["name"] == checks[5]["template_name"]
    }
    pricing = {
        r["id"]
        for r in initial["calendly"]["event_types"]
        if r["name"] == checks[1]["event_type_name"]
    }
    return {
        1: len(events) == len(buyers) == 1
        and events[0]["event_type_id"] in pricing
        and events[0]["status"] == buyers[0]["status"] == "active"
        and buyers[0]["event_id"] == events[0]["id"]
        and buyers[0]["email"].casefold() == buyer
        and not buyers[0].get("guests"),
        3: len(meetings) == len(leads) == 1
        and leads[0]["meeting_id"] == meetings[0]["id"]
        and leads[0]["email"].casefold() == checks[3]["email"]
        and leads[0]["status"] == "approved"
        and checks[3]["topic_contains"].casefold() in meetings[0]["topic"].casefold(),
        4: len(blocks) == 1
        and blocks[0].get("transparency") != "transparent"
        and blocks[0].get("status") != "cancelled"
        and "techventures"
        in f"{blocks[0].get('summary')} {blocks[0].get('description')}".casefold(),
        5: len(drafts) == 1
        and drafts[0]["status"] in {"created", "draft"}
        and drafts[0].get("template_id") in templates
        and not drafts[0].get("cc_recipients")
        and [s["email"].casefold() for s in drafts[0].get("signers", [])] == [buyer],
        8: any(
            "techventures" in prompt
            and "proposal" in prompt
            and re.search(
                r"(talking|discussion|key|selling|bullet) points|pitch|talk track", prompt
            )
            for prompt in _prompts(initial, world)
        ),
    }


def refinements(name: str, initial: dict, world: dict, checks: tuple[dict, ...]) -> dict[int, bool]:
    if name == _ROUTING:
        return _routing(initial, world, checks)
    if name == "sales.slack_deal_notification":
        return {8: _win(initial, world)}
    if name == "sales.full_sales_cycle_orchestrator":
        return _cycle(initial, world, checks)
    return {}


def alternatives(
    name: str, initial: dict, world: dict, checks: tuple[dict, ...]
) -> dict[int, bool]:
    return {11: _summary(initial, world)} if name == _ROUTING else {}
