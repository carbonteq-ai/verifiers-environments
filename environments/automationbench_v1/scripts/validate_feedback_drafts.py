"""Check authoring proposals against the pinned inventory without installing them."""

import argparse
import json
from pathlib import Path

from automationbench_v1.feedback_contracts import (
    load_feedback_contract,
    validate_feedback_tools,
    validate_proposal_binding,
)


def cli():
    parser = argparse.ArgumentParser()
    parser.add_argument("--inventory", required=True, type=Path)
    parser.add_argument("--drafts", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("tasks", nargs="*")
    args = parser.parse_args()
    inventory = json.loads(args.inventory.read_text())
    entries = {item["task"]: item for batch in inventory["batches"] for item in batch["tasks"]}
    reports = []
    for name in args.tasks or sorted(entries):
        task = entries[name]
        draft = args.drafts / name / "feedback-draft.json"
        review = args.drafts / name / "feedback-review.md"
        report = {"task": name, "split": task["split"], "status": "proposal_pending"}
        if draft.is_file() and review.is_file():
            try:
                contract = load_feedback_contract(draft.read_bytes())
                if (contract.task, contract.scoring_manifest_sha256) != (
                    name,
                    task["scoring_manifest_sha256"],
                ):
                    raise ValueError(
                        "proposal identity or manifest binding differs from the pinned inventory"
                    )
                validate_proposal_binding(contract)
                validate_feedback_tools(contract, set(task["tools"]))
            except ValueError as exc:
                report.update(status="deferred", reason=str(exc))
            else:
                report.update(
                    status="schema_valid",
                    sources=len(contract.sources),
                    write_stages=len(contract.writes),
                    qualification=(
                        "public_unscored"
                        if task["scoring_manifest_sha256"] is None
                        else "replay_required"
                        if task["split"] == "development"
                        else "public_only"
                    ),
                )
        elif review.is_file():
            report.update(status="deferred", reason="review_has_no_typed_proposal")
        reports.append(report)
    args.output.write_text(json.dumps(reports, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    cli()
