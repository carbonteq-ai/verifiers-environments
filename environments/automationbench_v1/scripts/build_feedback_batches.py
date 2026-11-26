"""Export an all-task feedback authoring queue and optional ten-task pilot."""

import argparse
import json
from pathlib import Path

from automationbench.domains import DOMAINS
from automationbench_v1.calibration.feedback_authoring import build_feedback_authoring_batches
from automationbench_v1.contracts import (
    canonical_contract_digest,
    load_task_contract,
    supported_tasks,
)


def cli():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--reserved", required=True, type=Path, help="Explicit reserved task inventory"
    )
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--development", nargs="*", default=[])
    parser.add_argument("--pilot", nargs="+")
    args = parser.parse_args()
    reserved = set(json.loads(args.reserved.read_text())["task_names"])
    development = set(args.development)
    if reserved & development:
        raise ValueError("a task cannot be both reserved and development")
    catalog = set(supported_tasks())
    entries = []
    for domain, load in DOMAINS.items():
        for row in load():
            task = row["task"]
            info = json.loads(row["info"]) if isinstance(row["info"], str) else row["info"]
            request = next(
                message["content"]
                for message in reversed(row["prompt"])
                if message["role"] == "user"
            )
            entries.append(
                {
                    "task": task,
                    "domain": domain,
                    "split": "reserved"
                    if task in reserved
                    else "development"
                    if task in development
                    else "unclassified",
                    "request": request,
                    "tools": info["zapier_tools"],
                    "scoring_manifest_sha256": canonical_contract_digest(load_task_contract(task))
                    if task in catalog
                    else None,
                }
            )
    names = {row["task"] for row in entries}
    if reserved - names or development - names:
        raise ValueError("supplied task identities are absent from this benchmark revision")
    batches = build_feedback_authoring_batches(entries)
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "inventory.json").write_text(
        json.dumps(
            {
                "benchmark_tasks": len(entries),
                "scoring_catalog_tasks": len(catalog),
                "benchmark_tasks_missing_scoring_manifest": sorted(names - catalog),
                "scoring_catalog_tasks_missing_benchmark_task": sorted(catalog - names),
                "reserved_tasks": len(reserved),
                "batches": batches,
            },
            indent=2,
        )
        + "\n"
    )
    if args.pilot:
        wanted = set(args.pilot)
        if len(wanted) != len(args.pilot) or len(wanted) > 10 or wanted - names:
            raise ValueError("pilot requires up to ten distinct task names in the pinned inventory")
        for row in entries:
            if row["task"] in wanted:
                (args.output / f"{row['task']}.json").write_text(json.dumps(row, indent=2) + "\n")


if __name__ == "__main__":
    cli()
