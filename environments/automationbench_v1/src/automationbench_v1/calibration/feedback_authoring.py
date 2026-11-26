"""Prepare safe feedback authoring packets from a pinned catalog for disjoint workers."""

from collections import defaultdict, deque
from hashlib import sha256
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

from ..capture import canonical_json

TaskIdentity = Annotated[str, Field(pattern=r"^[a-z][a-z0-9_]*\.[a-z][a-z0-9_]*$")]


class FeedbackAuthoringItem(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    task: TaskIdentity
    domain: Annotated[str, Field(min_length=1)]
    split: Literal["development", "reserved", "unclassified"]
    request: Annotated[str, Field(min_length=1)]
    tools: Annotated[tuple[str, ...], Field(min_length=1)]
    scoring_manifest_sha256: Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")] | None


def build_feedback_authoring_batches(
    entries: list[dict], *, batch_size: int = 10
) -> tuple[dict, ...]:
    """Batch task text and tool names, with no world, outcomes, or recorded traces."""
    if type(batch_size) is not int or not 1 <= batch_size <= 100:
        raise ValueError("feedback authoring requires a positive batch size up to 100")
    if not entries:
        raise ValueError("feedback authoring requires a nonempty catalog")
    parsed = sorted(
        (FeedbackAuthoringItem.model_validate(row) for row in entries),
        key=lambda row: (row.domain, row.task),
    )
    groups = defaultdict(deque)
    seen = set()
    for item in parsed:
        if item.task in seen:
            raise ValueError(f"duplicate feedback assignment {item.task}")
        seen.add(item.task)
        groups[item.domain].append(item.model_dump(mode="json"))
    inventory_sha = sha256(
        canonical_json([row.model_dump(mode="json") for row in parsed]).encode()
    ).hexdigest()
    ordered = []
    while any(groups.values()):
        for queue in groups.values():
            if queue:
                ordered.append(queue.popleft())
    return tuple(
        {
            "schema_version": 1,
            "batch": offset // batch_size + 1,
            "inventory_sha256": inventory_sha,
            "stage": "proposal",
            "tasks": ordered[offset : offset + batch_size],
        }
        for offset in range(0, len(ordered), batch_size)
    )
