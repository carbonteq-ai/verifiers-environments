"""Check the positive and negative expectations in a public native-effect suite."""

import argparse
import json
from pathlib import Path


def validate_expectations(before, cases):
    names = [name for name, _ in cases]
    if len(set(names)) != len(names):
        raise ValueError("effect case names must be unique")
    if any(expected.keys() != before.keys() for _, expected in cases):
        raise ValueError("each effect case must state every expected check")
    if any(type(value) is not bool for value in before.values()) or any(
        type(value) is not bool for _, expected in cases for value in expected.values()
    ):
        raise ValueError("effect expectations must be booleans")
    if {all(expected.values()) for _, expected in cases} != {True, False}:
        raise ValueError("effect controls require a positive and a negative on the same world")
    if all(before.values()):
        raise ValueError("at least one check must change in the positive case")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("suite", type=Path)
    args = parser.parse_args()
    try:
        data = json.loads(args.suite.read_bytes())
        before = {name: check["before"] for name, check in data["checks"].items()}
        cases = [(case["name"], case["expected"]) for case in data["cases"]]
        validate_expectations(before, cases)
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as error:
        parser.error(str(error))
    print(f"Validated expectations for {len(cases)} cases.")


if __name__ == "__main__":
    main()
