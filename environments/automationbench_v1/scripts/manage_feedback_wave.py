"""Claim and record distinct assignments in a pinned ten-task wave."""

import argparse
import json
from dataclasses import asdict
from pathlib import Path

from automationbench_v1.calibration import feedback_wave


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", type=Path, required=True)
    modes = parser.add_subparsers(dest="mode", required=True)
    init = modes.add_parser("init")
    init.add_argument("--inventory", type=Path, required=True)
    init.add_argument("--batch", type=int, required=True)
    claim = modes.add_parser("claim")
    claim.add_argument("--worker", required=True)
    claim.add_argument("--task")
    claim.add_argument("--output", type=Path)
    record = modes.add_parser("record")
    record.add_argument("--worker", required=True)
    record.add_argument("--claim", required=True)
    record.add_argument("--evidence", type=Path, required=True)
    release = modes.add_parser("release")
    release.add_argument("--worker", required=True)
    release.add_argument("--claim", required=True)
    release.add_argument("--task", required=True)
    release.add_argument("--reason", required=True)
    modes.add_parser("show")
    args = parser.parse_args()
    match args.mode:
        case "init":
            feedback_wave.initialize(args.db, json.loads(args.inventory.read_text()), args.batch)
        case "claim":
            assignment = feedback_wave.claim(args.db, args.worker, args.task)
            report = json.dumps(asdict(assignment) if assignment else None, indent=2) + "\n"
            if args.output:
                args.output.write_text(report)
            else:
                print(report, end="")
        case "record":
            feedback_wave.record(
                args.db, args.worker, args.claim, json.loads(args.evidence.read_text())
            )
        case "release":
            feedback_wave.release(args.db, args.worker, args.claim, args.task, args.reason)
        case "show":
            print(json.dumps(feedback_wave.status(args.db), indent=2))


if __name__ == "__main__":
    main()
