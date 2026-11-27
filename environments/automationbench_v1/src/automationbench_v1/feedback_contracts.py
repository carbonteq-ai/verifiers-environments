"""Public feedback dependencies paired with an installed evaluation manifest."""

from __future__ import annotations

import inspect
import re
from functools import lru_cache
from importlib.resources import files
from typing import Annotated, Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_serializer,
    model_validator,
)

from .contracts.loader import _decode, canonical_contract_digest, load_task_contract
from .feedback_identity import ResultPath

Name = Annotated[str, Field(pattern=r"^[A-Za-z_][A-Za-z_0-9]*$")]
TaskName = Annotated[str, Field(pattern=r"^[a-z][a-z0-9_]*\.[a-z][a-z0-9_]*$")]
Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
Text = Annotated[str, Field(min_length=1, max_length=700)]
Path = Annotated[tuple[Text, ...], Field(min_length=1, max_length=8)]
Value = str | int | bool
FieldKind = Literal["text", "nonempty_text", "nullable_text", "text_list", "present"]

# This handler expresses the required identity as three optional Python aliases.
REQUIRED_LOOKUP_ALIASES = {
    "google_sheets_get_spreadsheet_by_id": frozenset({"spreadsheet", "spreadsheet_id", "id"}),
}

# These native handlers only search records and record tool usage.
OBSERVATIONAL_SEARCH_OR_WRITE = frozenset({"airtable_findManyRecords", "airtable_findRecord"})


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class Match(StrictModel):
    path: Path
    operation: Literal["equals", "contains", "not_contains"] = "equals"
    value: Value

    @model_validator(mode="after")
    def validate_contains(self):
        if self.operation != "equals" and not isinstance(self.value, str):
            raise ValueError("contains requires text")
        return self


class Projection(StrictModel):
    tool: Name
    rows: Path
    containers: Path | None = None
    population_count: Path | None = None
    argument_matches: Annotated[tuple[Match, ...], Field(max_length=8)] = ()
    response_matches: Annotated[tuple[Match, ...], Field(max_length=8)] = ()
    container_matches: Annotated[tuple[Match, ...], Field(max_length=8)] = ()
    row_matches: Annotated[tuple[Match, ...], Field(max_length=8)] = ()


class EmptyResult(StrictModel):
    collection: Path
    count: Path
    response_matches: Annotated[tuple[Match, ...], Field(min_length=1, max_length=8)]

    @field_validator("collection", "count")
    @classmethod
    def validate_path(cls, path):
        if "*" in path:
            raise ValueError("empty result collection and count paths cannot contain wildcards")
        return path

    @field_validator("response_matches")
    @classmethod
    def validate_response_matches(cls, matches):
        if any(match.operation != "equals" for match in matches):
            raise ValueError("empty result response matches must use equality")
        return matches

    @model_validator(mode="after")
    def validate_collection_count(self):
        if self.collection[:-1] != self.count[:-1]:
            raise ValueError("empty result collection and count must share a parent")
        return self


class ExactMiss(EmptyResult):
    """A required record was absent from its exact lookup."""


class Lookup(StrictModel):
    tool: Name
    arguments: Annotated[dict[Name, Value], Field(max_length=12)] = Field(default_factory=dict)
    record_argument: Name | None = None

    @model_validator(mode="after")
    def distinct_arguments(self):
        if self.record_argument in self.arguments:
            raise ValueError("lookup repeats its record argument")
        return self


class Condition(StrictModel):
    source: Name
    match: Match


class Reference(StrictModel):
    source: Name
    field: Text
    result_key: Text
    when: Condition | None = None


class Source(StrictModel):
    id: Name
    label: Text
    fields: Annotated[dict[Text, FieldKind], Field(min_length=1, max_length=24)]
    observations: Annotated[tuple[Projection, ...], Field(min_length=1, max_length=6)]
    lookup: Lookup
    reference: Reference | None = None
    exact_miss: ExactMiss | None = None
    complete_empty: EmptyResult | None = None

    @model_serializer(mode="wrap")
    def omit_unset_empty_rules(self, handler):
        data = handler(self)
        for field in ("exact_miss", "complete_empty"):
            if data.get(field) is None:
                data.pop(field, None)
        return data

    @model_validator(mode="after")
    def validate_reference(self):
        if self.exact_miss and not (self.lookup.arguments or self.lookup.record_argument):
            raise ValueError("an exact miss requires a lookup selector")
        if self.complete_empty and (self.exact_miss or self.reference):
            raise ValueError("complete_empty requires a collection source without exact_miss")
        if bool(self.reference) != bool(self.lookup.record_argument):
            raise ValueError("a referenced source needs a record-bound lookup argument")
        if self.reference and self.fields.get(self.reference.result_key) not in {
            "text",
            "nonempty_text",
        }:
            raise ValueError("a referenced source needs a text result identity")
        if self.reference and self.lookup.tool not in {item.tool for item in self.observations}:
            raise ValueError("a referenced source needs a projection for its declared lookup")
        return self


class WriteHandoff(StrictModel):
    from_tool: Name
    result_path: ResultPath
    argument: Name


class Write(StrictModel):
    tools: Annotated[tuple[Name, ...], Field(min_length=1, max_length=12)]
    requires: Annotated[tuple[Name, ...], Field(max_length=12)]
    instruction: Text
    request_only: Literal[True] | None = None
    handoffs: Annotated[tuple[WriteHandoff, ...], Field(max_length=4)] = ()

    @field_validator("request_only", mode="before")
    @classmethod
    def explicit_request_flag(cls, value):
        if value is not True and value is not None:
            raise ValueError("request_only must be true when present")
        return value

    @model_serializer(mode="wrap")
    def omit_unset_request_mode(self, handler):
        data = handler(self)
        if self.request_only is None:
            data.pop("request_only", None)
        if not self.handoffs:
            data.pop("handoffs", None)
        return data

    @model_validator(mode="after")
    def evidence_mode(self):
        if self.request_only and (self.requires or self.handoffs):
            raise ValueError("a request-only write cannot declare evidence prerequisites")
        if not self.request_only and not (self.requires or self.handoffs):
            raise ValueError("a write without evidence prerequisites must explicitly use request_only")
        if len({handoff.argument for handoff in self.handoffs}) != len(self.handoffs):
            raise ValueError("a write argument can require only one handoff")
        return self


class FeedbackContract(StrictModel):
    schema_version: Literal[1]
    task: TaskName
    scoring_manifest_sha256: Digest
    sources: Annotated[tuple[Source, ...], Field(max_length=16)]
    writes: Annotated[tuple[Write, ...], Field(min_length=1, max_length=8)]

    @model_validator(mode="after")
    def cross_references(self):
        prior: dict[str, Source] = {}
        for source in self.sources:
            if source.id in prior:
                raise ValueError(f"duplicate feedback source {source.id}")
            if link := source.reference:
                if link.source not in prior or prior[link.source].fields.get(link.field) not in {
                    "text",
                    "nonempty_text",
                    "nullable_text",
                }:
                    raise ValueError(
                        f"{source.id} must reference a declared field on an earlier source"
                    )
                if predicate := link.when:
                    authority = prior.get(predicate.source)
                    path = predicate.match.path
                    if (
                        not authority
                        or len(path) != 1
                        or authority.fields.get(path[0])
                        not in {"text", "nonempty_text", "nullable_text"}
                    ):
                        raise ValueError(
                            f"{source.id} condition must reference a declared text field on an earlier source"
                        )
                    if not isinstance(predicate.match.value, str):
                        raise ValueError(f"{source.id} condition expects a text predicate value")
            prior[source.id] = source
        used_tools: set[str] = set()
        for write in self.writes:
            if (
                len(set(write.requires)) != len(write.requires)
                or set(write.requires) - prior.keys()
            ):
                raise ValueError(f"{write.tools} references unknown or duplicate sources")
            if len(set(write.tools)) != len(write.tools) or used_tools.intersection(write.tools):
                raise ValueError(f"write tools must belong to one feedback stage: {write.tools}")
            if any(handoff.from_tool not in used_tools for handoff in write.handoffs):
                raise ValueError(f"{write.tools} requires a handoff from an earlier write stage")
            used_tools.update(write.tools)
        return self


def load_feedback_contract(raw: str | bytes) -> FeedbackContract:
    return FeedbackContract.model_validate(_decode(raw))


def validate_scoring_binding(contract: FeedbackContract) -> None:
    scoring = load_task_contract(contract.task)
    if canonical_contract_digest(scoring) != contract.scoring_manifest_sha256:
        raise ValueError(f"{contract.task} feedback is bound to a different scoring manifest")


def validate_feedback_tools(contract: FeedbackContract, allowed: set[str] | None = None) -> None:
    """Check read/write roles and the actual native callable's accepted arguments."""
    from automationbench.tools import TOOL_METADATA

    from .limited_tools import _ZAPIER_TOOLS

    def validate(tool: str, kinds: set[str]):
        action = _ZAPIER_TOOLS.get(tool)
        kind = TOOL_METADATA.get(action, {}).get("type")
        if kind == "search_or_write" and tool in OBSERVATIONAL_SEARCH_OR_WRITE:
            kind = "search"
        if action is None or kind not in kinds:
            raise ValueError(f"{tool} cannot be used for this feedback role")
        if allowed is not None and tool not in allowed:
            raise ValueError(f"{tool} is not visible to {contract.task}")
        return action

    read_kinds = {"read", "read_bulk", "search"}
    for source in contract.sources:
        lookup = source.lookup
        action = validate(lookup.tool, read_kinds)
        arguments = set(lookup.arguments)
        if lookup.record_argument:
            arguments.add(lookup.record_argument)
        parameters = inspect.signature(action).parameters
        if not arguments <= parameters.keys() - {"world"}:
            raise ValueError(f"{lookup.tool} declares unknown feedback lookup arguments")
        required = {
            name
            for name, argument in parameters.items()
            if name != "world"
            and argument.default is inspect.Parameter.empty
            and argument.kind
            not in (inspect.Parameter.VAR_POSITIONAL, inspect.Parameter.VAR_KEYWORD)
        }
        if not required <= arguments:
            raise ValueError(f"{lookup.tool} omits required feedback lookup arguments")
        if (aliases := REQUIRED_LOOKUP_ALIASES.get(lookup.tool)) and not arguments & aliases:
            raise ValueError(f"{lookup.tool} omits a required lookup identity")
        for projection in source.observations:
            validate(projection.tool, read_kinds)
    for step in contract.writes:
        for tool in step.tools:
            action = validate(tool, {"write", "write_bulk"})
            if step.handoffs:
                parameters = inspect.signature(action).parameters.keys() - {"world"}
                if any(handoff.argument not in parameters for handoff in step.handoffs):
                    raise ValueError(f"{tool} declares an unknown handoff argument")


@lru_cache(maxsize=128)
def task_feedback_contract(task: TaskName) -> FeedbackContract | None:
    """Load an optional task companion. The scoring manifest stays byte-identical."""
    if not isinstance(task, str) or not re.fullmatch(r"[a-z][a-z0-9_]*\.[a-z][a-z0-9_]*", task):
        raise ValueError("invalid task identity")
    path = files("automationbench_v1").joinpath("feedback_tasks", f"{task}.json")
    if not path.is_file():
        return None
    record = load_feedback_contract(path.read_bytes())
    if record.task != task:
        raise ValueError(f"{task} feedback companion has the wrong task identity")
    validate_scoring_binding(record)
    validate_feedback_tools(record)
    return record
