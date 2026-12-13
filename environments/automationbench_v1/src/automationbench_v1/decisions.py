"""Training-only decision evidence. The native benchmark remains independently scored."""

from functools import lru_cache
from importlib.resources import files

from . import decision_finance, decision_marketing, training_requests
from .outcomes import OutcomeManifest, Outcomes, digest, load_manifest
from .scoring import ScoreSnapshot

MODE = "outcomes_v3_training"
SPONSORSHIP = "marketing.event_sponsorship_screen"


@lru_cache(maxsize=1)
def revision() -> str:
    package = files("automationbench_v1")
    sources = (
        "decisions.py",
        "decision_finance.py",
        "decision_marketing.py",
        "policy_reads.py",
        "delivered.py",
    )
    return digest(
        [
            MODE,
            training_requests.revision(),
            {n: package.joinpath(n).read_text(encoding="utf-8") for n in sources},
        ]
    )


def refine(
    name: str, initial: dict, checks: tuple[dict, ...], snapshot: ScoreSnapshot, result: Outcomes
) -> Outcomes:
    result = training_requests.refine(name, initial, checks, snapshot, result)
    if name.startswith("finance."):
        return decision_finance.refine(name, initial, checks, snapshot, result)
    if name.startswith("marketing."):
        return decision_marketing.refine(name, initial, checks, snapshot, result)
    return result


def false_report(
    name: str, initial: dict, checks: tuple[dict, ...], snapshot: ScoreSnapshot
) -> bool:
    return name.startswith("finance.") and decision_finance.falsified(
        name, initial, checks, snapshot
    )


def applied_policies(
    name: str,
    initial: dict,
    manifest: OutcomeManifest,
    final: Outcomes,
    uninterrupted: set[str],
) -> tuple[str, ...]:
    """Only credit a policy when every governed decision was carried through.

    Reports, notifications and the exact execution goal are separate. Require
    an attributable acquisition of every target, with no later reversal.
    """
    if final.blocked or final.batch_missing:
        return ()
    if name.startswith("finance."):
        required = decision_finance.policies(name, initial)
    elif name.startswith("marketing."):
        required = decision_marketing.policies(name, initial)
    else:
        return ()
    if not required:
        return ()
    targets = {
        effect.id
        for effect in manifest.effects
        if len(effect.requires) == 1
        and (name != "finance.qb_void_stale_invoices" or effect.requires[0] in (0, 2))
    }
    return (
        required if targets and targets <= uninterrupted and targets <= set(final.achieved) else ()
    )


def withhold(name: str, tool: str, before: Outcomes, after: Outcomes) -> bool:
    """Block inherited positive advantages for unverified reports or invalid literals."""
    if name == SPONSORSHIP and tool == "google_sheets_update_row":
        added = set(after.alternatives) - set(before.alternatives)
        return any(
            len(e.requires) == 1 and e.requires[0] in added for e in load_manifest(name).effects
        )
    reports = {
        "finance.qb_void_stale_invoices": "slack_send_channel_message",
        "finance.expense_anomaly_detection": "slack_send_channel_message",
        "finance.wave_product_catalog": "gmail_send_email",
        "marketing.email_blast_suppression": "gmail_send_email",
        SPONSORSHIP: "gmail_send_email",
    }
    return reports.get(name) == tool and load_manifest(name).effects[-1].id not in after.achieved
