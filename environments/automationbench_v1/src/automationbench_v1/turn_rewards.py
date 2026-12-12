"""Per-turn AutomationBench rewards for SAMPO, measured on the live world.

Record IDs are generated with ``uuid4``, so replaying a finished episode's tool
calls does not rebuild its world: a later call that names an ID created earlier
would fail. Progress is therefore measured during the rollout. Before every
model call the task scores the live world and appends the result to
``trace.info[PROGRESS_KEY]``; ``finalize`` adds the final state and turns the
record into Posttrain's turn evidence (projection ``assistant-turns@1``).

The reward for assistant turn *k* is the change in partial credit its tool calls
caused, minus ``tool_failure_penalty`` for each of its tool calls that was a
mistake (see ``tool_mistakes``): rejected arguments, an unknown tool or an ID
that was never returned. A search that finds nothing is not penalized. Summed
over an episode it equals the final partial credit minus the partial credit of
the untouched world, minus the penalties.
"""

from __future__ import annotations

import hashlib
import json
from collections import Counter
from collections.abc import Callable, Mapping, Sequence
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from .tool_mistakes import classify_tool_result, is_mistake

PROGRESS_KEY = "automationbench_turn_progress"
TURN_EVIDENCE_KEY = "posttrain_turn_rewards"
TURN_PROJECTION = "assistant-turns@1"
TURN_REWARD = "turn_reward"


class AutomationBenchTurnRewardConfig(BaseModel):
    """Selects per-turn rewards; the digest identifies the scoring rule."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    tool_failure_penalty: float = Field(default=0.05, ge=0.0, le=1.0)
    # Manifest step credit (manifest_step_credit.py); both None keeps version 2.
    manifest_goal_share: float | None = Field(default=None, ge=0.0, le=1.0)
    manifest_harm_penalty: float | None = Field(default=None, ge=0.0, le=1.0)
    manifest_harm_cap: float = Field(default=0.3, ge=0.0, le=1.0)
    # turn_reward: goal credit and harm debit are added to each turn's reward.
    # group_relative: they are reported per turn as goal and harm components and kept out
    # of turn_reward, so a trainer can weigh each goal against the group's attempts.
    manifest_goal_channel: Literal["turn_reward", "group_relative"] = "turn_reward"
    # Report, per turn, a state key (goals achieved so far, the world before the turn and the
    # bucketed count of distinct successful reads) under turn evidence "turn_state_keys", so a
    # trainer can compare turns from attempts that reached the same point by different routes.
    anchor_state_keys: bool = False

    @model_validator(mode="after")
    def manifest_weights_together(self):
        if (self.manifest_goal_share is None) != (self.manifest_harm_penalty is None):
            raise ValueError("manifest_goal_share and manifest_harm_penalty are selected together")
        if self.manifest_goal_channel != "turn_reward" and self.manifest_goal_share is None:
            raise ValueError("manifest_goal_channel requires manifest weights")
        if self.anchor_state_keys and self.manifest_goal_share is None:
            raise ValueError("anchor_state_keys requires manifest weights")
        return self

    @property
    def manifest_enabled(self) -> bool:
        return self.manifest_goal_share is not None

    @property
    def scorer_digest(self) -> str:
        identity: dict[str, Any] = {
            "scorer": "automationbench-turn-progress",
            # 2: only mistakes are penalized; empty searches no longer are.
            "version": 2,
            "tool_reply_scope": "assistant_turn",
            "tool_failure_penalty": self.tool_failure_penalty,
        }
        if self.manifest_enabled:
            # 3: manifest goal credit and harm debit on the issuing step.
            # 4: record goals count as required goals.
            identity |= {
                "version": 4,
                "manifest_clean_edit": "changed_action_without_turn_harm",
                "sheet_read_binding": "includeGridData_boolean",
                "manifest_goal_share": self.manifest_goal_share,
                "manifest_harm_penalty": self.manifest_harm_penalty,
                "manifest_harm_cap": self.manifest_harm_cap,
            }
            if self.manifest_goal_channel != "turn_reward":
                # 5: goal and harm credit as per-turn components, outside turn_reward.
                identity |= {"version": 5, "manifest_goal_channel": self.manifest_goal_channel}
            if self.anchor_state_keys:
                # 6: per-turn state keys for anchor fallback.
                identity |= {"version": 6, "anchor_state_keys": True}
        encoded = json.dumps(identity, sort_keys=True, separators=(",", ":"))
        return hashlib.sha256(encoded.encode()).hexdigest()


def record_progress(
    info: dict[str, Any],
    after_turn: int,
    measure: Callable[[], float],
) -> None:
    """Append the live world's partial credit after ``after_turn`` turns, once."""

    progress = info.setdefault(PROGRESS_KEY, [])
    if progress and progress[-1]["after_turn"] >= after_turn:
        return
    try:
        entry: dict[str, Any] = {"after_turn": after_turn, "partial_credit": float(measure())}
    except Exception as error:  # noqa: BLE001 - strict assertions can reject an odd mid-episode world
        entry = {"after_turn": after_turn, "error": f"{type(error).__name__}: {error}"[:500]}
    progress.append(entry)


def tool_result_failed(content: object) -> bool:
    """Whether a tool result reports a failure (tool error, raised call, harness error)."""

    text = _text(content).strip()
    if text.startswith(("error:", "Error executing tool")):
        return True
    try:
        payload = json.loads(text)
    except ValueError:
        return False
    return isinstance(payload, Mapping) and (
        bool(payload.get("error")) or payload.get("success") is False
    )


def turn_evidence(
    *,
    trace_id: str,
    turns: Sequence[Any],
    tool_results: Mapping[tuple[int, str], object] | Mapping[str, object],
    progress: Sequence[Mapping[str, Any]],
    config: AutomationBenchTurnRewardConfig,
) -> dict[str, Any]:
    """Build Posttrain's ``assistant-turns@1`` evidence for the sampled assistant turns.

    ``turns`` are the sampled assistant messages of the trained branch, in order;
    their IDs ``assistant-<index>`` match Posttrain's native turn map.
    Replies are keyed by (zero-based turn index, call ID). Older callers may
    supply bare IDs if each corresponding call is unique across the episode.
    A turn whose world could not be scored keeps the last scored credit, so its
    progress counts as zero rather than inventing a value.
    """

    results: dict[tuple[int, str], object] = {}
    if any(isinstance(key, str) for key in tool_results):
        counts = Counter(
            call.id for turn in turns for call in (getattr(turn, "tool_calls", None) or ())
        )
        for index, message in enumerate(turns):
            for call in getattr(message, "tool_calls", None) or ():
                if call.id in tool_results:
                    if counts[call.id] != 1:
                        raise ValueError("reused tool call IDs require turn-scoped results")
                    results[index, call.id] = tool_results[call.id]
    results.update({key: value for key, value in tool_results.items() if isinstance(key, tuple)})
    credit_after: dict[int, float] = {}
    last = 0.0
    for entry in sorted(progress, key=lambda item: item["after_turn"]):
        if "partial_credit" in entry:
            last = float(entry["partial_credit"])
        credit_after[int(entry["after_turn"])] = last
    assessments = []
    previous = credit_after.get(0, 0.0)
    for index, message in enumerate(turns):
        current = credit_after.get(index + 1, previous)
        calls = getattr(message, "tool_calls", None) or []
        answered = [
            (call, results[index, call.id]) for call in calls if (index, call.id) in results
        ]
        failures = sum(1 for _, result in answered if tool_result_failed(result))
        mistakes = sum(
            1
            for call, result in answered
            if is_mistake(classify_tool_result(getattr(call, "name", None), result))
        )
        progress_value = current - previous
        reward = progress_value - config.tool_failure_penalty * mistakes
        assessments.append(
            {
                "turn_id": f"assistant-{index}",
                "components": [
                    {"name": TURN_REWARD, "status": "valid", "value": reward},
                    {"name": "assertion_progress", "status": "valid", "value": progress_value},
                    {"name": "tool_failures", "status": "valid", "value": float(failures)},
                    {"name": "tool_mistakes", "status": "valid", "value": float(mistakes)},
                ],
                "evidence_ref": f"{trace_id}#{PROGRESS_KEY}/{index + 1}",
            }
        )
        previous = current
    return {
        "trace_id": trace_id,
        "branch_id": "0",
        "projection_id": TURN_PROJECTION,
        "scorer_digest": config.scorer_digest,
        "assessments": assessments,
    }


def _text(content: object) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, Sequence):
        parts = []
        for part in content:
            text = part.get("text") if isinstance(part, Mapping) else getattr(part, "text", None)
            if isinstance(text, str):
                parts.append(text)
        return "".join(parts)
    return ""


__all__ = [
    "PROGRESS_KEY",
    "TURN_EVIDENCE_KEY",
    "TURN_PROJECTION",
    "TURN_REWARD",
    "AutomationBenchTurnRewardConfig",
    "record_progress",
    "tool_result_failed",
    "turn_evidence",
]
