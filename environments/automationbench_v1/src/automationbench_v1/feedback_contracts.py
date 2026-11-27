"""Public feedback dependencies paired with an installed evaluation manifest."""

from __future__ import annotations

import inspect
import json
import re
from datetime import date
from functools import lru_cache
from importlib.resources import files
from typing import Annotated, Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StrictBool,
    StrictInt,
    StrictStr,
    field_validator,
    model_serializer,
    model_validator,
)

from .contracts.loader import (
    _decode,
    canonical_contract_digest,
    load_task_contract,
    supported_tasks,
)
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
OBSERVATIONAL_SEARCH_OR_WRITE = frozenset({
    "airtable_findManyRecords", "airtable_findRecord", "google_sheets_lookup_row",
})

# This callable mutates an email and remains available in benchmark task tool lists.
# The upstream native API maps read status to label removal instead of registering this name.
LEGACY_FEEDBACK_WRITES = frozenset({"gmail_mark_as_read"})


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


def empty_json_list(value: object) -> bool:
    """Recognize the supported empty forms of an optional JSON string argument."""
    if value is None or value == "":
        return True
    if not isinstance(value, str):
        return False
    try:
        return json.loads(value) == []
    except (ValueError, RecursionError):
        return False


def parse_sheet_payload(value: object, headers: list[str]) -> dict:
    """Project a sheet write's payload onto its effective native columns."""
    from automationbench.tools.zapier.google_sheets._common import parse_cells

    return parse_cells(value, headers)


SHEET_APPEND_PAYLOAD_ARGUMENTS = {
    "google_sheets_add_row": ("cells", "values", "row", "row_data", "fields"),
    "google_sheets_append_row": ("cells", "row", "row_data", "values", "fields"),
}


def has_populated_sheet_row(tool: str, arguments: dict) -> bool:
    """Check the effective native payload without inferring worksheet columns."""
    payload = next((
        arguments[name] for name in SHEET_APPEND_PAYLOAD_ARGUMENTS[tool] if arguments.get(name)
    ), None)
    if isinstance(payload, str):
        try:
            payload = json.loads(payload)
        except (ValueError, RecursionError):
            return False
    if isinstance(payload, dict):
        payload = list({normalize_sheet_payload_field(key): value for key, value in payload.items()}.values())
    if not isinstance(payload, (list, tuple)):
        return False
    return any(
        value.strip() if isinstance(value, str) else value is not None
        for value in payload
    )


def normalize_sheet_payload_field(field: str) -> str:
    """Compare a declared column name with the same equivalence as the writer."""
    from automationbench.tools.zapier.google_sheets._common import _header_key

    return _header_key(field)


def has_single_gmail_to(value: object) -> bool:
    """Mirror the Gmail simulator's comma-separated To entries."""
    return isinstance(value, str) and sum(bool(entry.strip()) for entry in value.split(",")) == 1


GMAIL_RECIPIENT_FIELDS = ("to", "cc", "bcc")
GMAIL_ADDRESS = re.compile(r"[^\s@<>,;:]+@[a-z0-9-]+(?:\.[a-z0-9-]+)+", re.ASCII)
GMAIL_DISPLAY_ADDRESS = re.compile(r'[^@<>,;:\r\n]*<([^<>]+)>')


def gmail_address(entry: str) -> str | None:
    """Recognize one bare or display-name address with the benchmark's case comparison."""
    entry = entry.strip().lower()
    if display := GMAIL_DISPLAY_ADDRESS.fullmatch(entry):
        entry = display[1].strip()
    return entry if GMAIL_ADDRESS.fullmatch(entry) else None


def assess_gmail_audience(arguments: dict, allowed: tuple[str, ...]) -> dict:
    """Inspect the effective comma-separated delivery arguments of one Gmail send."""
    issues = {}
    approved_found = False
    for role in GMAIL_RECIPIENT_FIELDS:
        value = arguments.get(role)
        if value is None and role != "to":
            continue
        if not isinstance(value, str):
            issues[role] = "invalid"
            continue
        entries = [gmail_address(entry) for entry in value.split(",") if entry.strip()]
        approved_found |= any(entry in allowed for entry in entries)
        if None in entries:
            issues[role] = "invalid"
        elif any(entry not in allowed for entry in entries):
            issues[role] = "unapproved"
    return {
        "matched": approved_found and not issues,
        "has_approved_recipient": approved_found,
        "issues": issues,
        "allowed": list(allowed),
    }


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
    default_arguments: Annotated[dict[Name, Value | None], Field(max_length=8)] = Field(default_factory=dict)

    @model_serializer(mode="wrap")
    def omit_unused_defaults(self, handler):
        result = handler(self)
        if not self.default_arguments:
            result.pop("default_arguments", None)
        return result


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


class ProposedTarget(StrictModel):
    default_arguments: Annotated[dict[Name, Value | None], Field(max_length=12)] = Field(default_factory=dict)
    empty_matches: Annotated[tuple[Match, ...], Field(max_length=8)] = ()

    @field_validator("empty_matches")
    @classmethod
    def validate_empty_matches(cls, matches):
        if any(match.operation != "equals" or "*" in match.path for match in matches):
            raise ValueError("a proposed target's absence evidence needs concrete equalities")
        if len({match.path for match in matches}) != len(matches):
            raise ValueError("a proposed target's absence evidence repeats a path")
        return matches


class AlternateWorkbookLookup(StrictModel):
    tool: Literal["google_drive_find_multiple_files"]


class Source(StrictModel):
    id: Name
    label: Text
    fields: Annotated[dict[Text, FieldKind], Field(min_length=1, max_length=24)]
    observations: Annotated[tuple[Projection, ...], Field(min_length=1, max_length=6)]
    lookup: Lookup
    reference: Reference | None = None
    exact_miss: ExactMiss | None = None
    complete_empty: EmptyResult | None = None
    proposed_target: ProposedTarget | None = None
    alternate_workbook_lookup: AlternateWorkbookLookup | None = None

    @model_serializer(mode="wrap")
    def omit_unset_lookup_options(self, handler):
        data = handler(self)
        for field in ("exact_miss", "complete_empty", "proposed_target", "alternate_workbook_lookup"):
            if data.get(field) is None:
                data.pop(field, None)
        return data

    @model_validator(mode="after")
    def validate_projection_defaults(self):
        by_tool = {}
        for projection in self.observations:
            defaults = projection.default_arguments
            if by_tool.setdefault(projection.tool, defaults) != defaults:
                raise ValueError("source projections for the same tool require identical native defaults")
        defaults = by_tool.get(self.lookup.tool, {})
        if self.lookup.record_argument in defaults or any(
            name in self.lookup.arguments
            and (type(self.lookup.arguments[name]) is not type(value) or self.lookup.arguments[name] != value)
            for name, value in defaults.items()
        ):
            raise ValueError("lookup cannot override a declared source default")
        return self

    @model_validator(mode="after")
    def validate_reference(self):
        if self.alternate_workbook_lookup:
            self.validate_alternate_workbook()
        if self.proposed_target:
            self.validate_proposed_target()
            return self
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

    def validate_alternate_workbook(self):
        reader = "google_sheets_get_spreadsheet_by_id"
        arguments = self.lookup.arguments
        aliases = arguments.keys() & REQUIRED_LOOKUP_ALIASES[reader]
        if (
            self.lookup.tool != reader or self.lookup.record_argument or self.reference
            or self.exact_miss or self.complete_empty or self.proposed_target
            or len(aliases) != 1 or arguments.keys() - (aliases | {"includeGridData"})
            or type(arguments.get("includeGridData", False)) is not bool
            or len(self.observations) != 1
        ):
            raise ValueError("an alternate workbook lookup needs one direct named spreadsheet lookup")
        selector = next(iter(aliases))
        title = arguments[selector]
        if not isinstance(title, str) or not title.strip() or title != title.strip():
            raise ValueError("an alternate workbook lookup needs an exact nonempty spreadsheet name")
        projection, = self.observations
        if (
            projection.tool != reader or projection.rows != ("spreadsheet",)
            or projection.containers or projection.container_matches or projection.population_count
            or self.fields.get("id") != "nonempty_text"
            or self.fields.get("title") != "nonempty_text"
            or any(
                match.path[0] in REQUIRED_LOOKUP_ALIASES[reader]
                and (match.path != (selector,) or match.operation != "equals" or match.value != title)
                for match in projection.argument_matches
            )
        ):
            raise ValueError("an alternate workbook lookup needs an exact spreadsheet identity projection")

    def validate_proposed_target(self):
        mode = self.proposed_target
        lookup = self.lookup
        if self.reference or self.exact_miss or self.complete_empty or not lookup.record_argument:
            raise ValueError("a proposed target needs an exclusive record-bound lookup")
        if mode.default_arguments.keys() & {lookup.record_argument, *lookup.arguments}:
            raise ValueError("proposed target lookup repeats a selector or required argument as a default")
        if len(self.observations) != 1:
            raise ValueError("a proposed target needs one projection of its exact lookup")
        projection, = self.observations
        if (
            projection.tool != lookup.tool or projection.containers or projection.container_matches
            or projection.row_matches or "*" in projection.rows[:-1] or projection.rows == ("*",)
            or (projection.population_count and "*" in projection.population_count)
        ):
            raise ValueError("a proposed target needs an unfiltered singleton or single-list projection")
        if mode.empty_matches and projection.rows[-1] != "*":
            raise ValueError("a proposed target's absence evidence requires an explicit result list")


class OriginMatch(StrictModel):
    path: ResultPath
    value: Value
    operation: Literal["equals", "token"] = "equals"

    @model_validator(mode="after")
    def concrete_field(self):
        if "*" in self.path:
            raise ValueError("handoff origin predicates require concrete paths")
        if self.operation == "token" and (
            not isinstance(self.value, str) or not self.value.strip()
        ):
            raise ValueError("a handoff origin token must be nonempty text")
        return self


class WriteHandoff(StrictModel):
    from_tool: Name
    result_path: ResultPath
    argument: Name
    require_unique_result: Literal[True] | None = None
    origin_arguments: Annotated[tuple[OriginMatch, ...], Field(max_length=8)] = ()
    origin_response: Annotated[tuple[OriginMatch, ...], Field(max_length=8)] = ()

    @field_validator("require_unique_result", mode="before")
    @classmethod
    def explicit_uniqueness(cls, value):
        if value is not True and value is not None:
            raise ValueError("require_unique_result must be true when present")
        return value

    @model_serializer(mode="wrap")
    def omit_unset_uniqueness(self, handler):
        data = handler(self)
        if self.require_unique_result is None:
            data.pop("require_unique_result", None)
        if not self.origin_arguments:
            data.pop("origin_arguments", None)
        if not self.origin_response:
            data.pop("origin_response", None)
        return data


class CoverageField(StrictModel):
    rule_field: Text
    argument_path: ResultPath
    result_path: ResultPath


class TargetCoverage(StrictModel):
    tool: Name
    argument_target: ResultPath
    result_target: ResultPath
    argument_matches: tuple[Match, ...] = ()
    result_matches: Annotated[tuple[Match, ...], Field(min_length=1)]
    fields: tuple[CoverageField, ...] = ()
    rejection_matches: tuple[Match, ...] = ()

    @model_serializer(mode="wrap")
    def omit_unset_evidence(self, handler):
        data = handler(self)
        if not self.fields:
            data.pop("fields", None)
        if not self.rejection_matches:
            data.pop("rejection_matches", None)
        return data


class ActionPrerequisite(StrictModel):
    action: Name
    target_argument: ResultPath | None = None
    coverage: TargetCoverage | None = None


class EarliestDate(StrictModel):
    field: Text
    from_date: date
    through_date: date

    @field_validator("from_date", "through_date", mode="before")
    @classmethod
    def exact_calendar_date(cls, value):
        if type(value) is date:
            return value
        if isinstance(value, str):
            parsed = date.fromisoformat(value)
            if parsed.isoformat() == value:
                return parsed
        raise ValueError("date bounds must use YYYY-MM-DD")

    @model_validator(mode="after")
    def ordered_bounds(self):
        if self.from_date > self.through_date:
            raise ValueError("from_date cannot be later than through_date")
        return self


class TextPreference(StrictModel):
    field: Text
    values: Annotated[tuple[Text, ...], Field(min_length=2, max_length=12)]

    @model_validator(mode="after")
    def distinct_values(self):
        if len(set(self.values)) != len(self.values):
            raise ValueError("preference values must be distinct")
        return self


class WriteSelection(StrictModel):
    equals: Annotated[dict[Text, Text], Field(max_length=8)] = Field(default_factory=dict)
    earliest_date: EarliestDate
    tie_breaker: TextPreference | None = None

    def validate_source(self, source: Source, projections: list[Projection]) -> None:
        fields = {*self.equals, self.earliest_date.field}
        if self.tie_breaker:
            fields.add(self.tie_breaker.field)
        if any(source.fields.get(field) not in {"text", "nonempty_text"} for field in fields):
            raise ValueError("write selection requires declared text fields")
        if len(projections) != 1 or any(
            item.containers or item.container_matches or item.row_matches for item in projections
        ):
            raise ValueError("write selection requires one unfiltered population projection")


class DirectWriteRead(StrictModel):
    tool: Name
    id_argument: Name
    id_field: Text
    arguments: Annotated[dict[Name, Value], Field(max_length=8)] = Field(default_factory=dict)
    default_arguments: Annotated[dict[Name, Value], Field(max_length=8)] = Field(default_factory=dict)

    @model_validator(mode="after")
    def validate_arguments(self):
        if self.id_argument in (self.arguments.keys() | self.default_arguments.keys()):
            raise ValueError("direct write read repeats its record ID argument")
        if self.arguments.keys() & self.default_arguments.keys():
            raise ValueError("direct write read repeats a required argument as a default")
        return self

    def validate_source(self, source):
        projections = [item for item in source.observations if item.tool == self.tool]
        if (
            self.tool == source.lookup.tool
            or source.fields.get(self.id_field) != "nonempty_text"
            or len(projections) != 1
        ):
            raise ValueError("direct write read needs a distinct tool and one projection with an ID")
        projection = projections[0]
        if (
            projection.containers is not None
            or projection.population_count is not None
            or "*" in projection.rows
        ):
            raise ValueError("direct write read needs a singleton projection")
        if not any(
            match.operation in {"equals", "contains"}
            and isinstance(match.value, str)
            and match.value.strip()
            for match in projection.row_matches
        ):
            raise ValueError("direct write read needs a positive identifying row predicate")


class WriteBinding(StrictModel):
    source: Name
    arguments: Annotated[dict[Name, Text], Field(min_length=1, max_length=8)]
    selection: WriteSelection | None = None
    direct_read: DirectWriteRead | None = None

    @model_serializer(mode="wrap")
    def omit_unset_binding_options(self, handler):
        data = handler(self)
        if self.selection is None:
            data.pop("selection", None)
        if self.direct_read is None:
            data.pop("direct_read", None)
        return data


class ReceiptCollectionTrigger(StrictModel):
    argument: Name
    member: Annotated[str, Field(min_length=1, max_length=120, pattern=r"^[^,]+$")]

    @model_validator(mode="after")
    def canonical_member(self):
        if not self.member.strip() or self.member != self.member.strip():
            raise ValueError("a receipt collection member cannot be blank or padded")
        return self


class InlineReceipt(StrictModel):
    text_argument: Name
    result_path: ResultPath
    result_matches: Annotated[tuple[Match, ...], Field(min_length=1, max_length=8)]


class ReceiptPrerequisite(StrictModel):
    id: Name
    from_tool: Name
    from_argument: Name
    argument: Name
    result_path: ResultPath
    fixed: Annotated[dict[Name, Value], Field(max_length=8)] = Field(default_factory=dict)
    result_matches: Annotated[tuple[Match, ...], Field(min_length=1, max_length=8)]
    when_collection_contains: ReceiptCollectionTrigger | None = None
    from_text_argument: Name | None = None
    result_identity_path: ResultPath | None = None
    inline: InlineReceipt | None = None

    @model_serializer(mode="wrap")
    def omit_optional_receipt_fields(self, handler):
        data = handler(self)
        for name in ("when_collection_contains", "from_text_argument", "result_identity_path", "inline"):
            if data[name] is None:
                data.pop(name)
        return data

    @model_validator(mode="after")
    def target_argument_is_distinct(self):
        if self.from_argument in self.fixed:
            raise ValueError("the prior receipt target cannot also be a fixed argument")
        if self.from_text_argument == self.from_argument:
            raise ValueError("a receipt text argument must be distinct from its target")
        if self.inline and (
            self.when_collection_contains is None
            or self.from_text_argument is None
            or self.inline.text_argument in {self.argument, self.when_collection_contains.argument}
        ):
            raise ValueError("inline evidence needs a collection trigger and text in both write forms")
        return self


class FixedReceiptMatch(StrictModel):
    path: ResultPath
    operation: Literal["equals"] = "equals"
    value: Value


class FixedReceiptRecovery(StrictModel):
    state_path: ResultPath
    observed_value: Value
    acknowledgement_path: ResultPath
    instruction: Annotated[str, Field(min_length=1, max_length=280)]


class FixedReceiptPrerequisite(StrictModel):
    scope: Literal["fixed"]
    id: Name
    from_tool: Name
    from_matches: Annotated[tuple[FixedReceiptMatch, ...], Field(max_length=8)] = ()
    result_path: ResultPath
    result_matches: Annotated[tuple[FixedReceiptMatch, ...], Field(min_length=1, max_length=12)]
    latest_attempt: StrictBool = False
    recovery: FixedReceiptRecovery | None = None

    @model_serializer(mode="wrap")
    def omit_default_options(self, handler):
        data = handler(self)
        if not self.latest_attempt:
            data.pop("latest_attempt", None)
        if self.recovery is None:
            data.pop("recovery", None)
        return data

    @model_validator(mode="after")
    def concrete_evidence(self):
        if not self.from_matches and len(self.result_matches) < 2:
            raise ValueError("a fixed receipt needs result scope when there is no argument scope")
        if self.latest_attempt and not self.from_matches:
            raise ValueError("latest fixed receipt requires an exact attempted write scope")
        if "*" in self.result_path or any("*" in test.path for test in (*self.from_matches, *self.result_matches)):
            raise ValueError("fixed receipt evidence requires concrete equality checks")
        if len({match.path for match in self.result_matches}) != len(self.result_matches):
            raise ValueError("fixed receipt result checks need distinct paths")
        if self.recovery:
            recovery = self.recovery
            checks = {match.path: match.value for match in self.result_matches}
            paths = {self.result_path, recovery.state_path, recovery.acknowledgement_path}
            if not self.latest_attempt or len(paths) != 3 or not paths <= checks.keys():
                raise ValueError("fixed receipt recovery requires latest, identity, acknowledgement, and state checks")
            identity = checks[self.result_path]
            acknowledgement = checks[recovery.acknowledgement_path]
            expected = checks[recovery.state_path]
            if not (
                (type(identity) is int or isinstance(identity, str) and identity.strip())
                and acknowledgement is not False
                and str(acknowledgement).strip()
                and type(expected) is type(recovery.observed_value)
                and expected != recovery.observed_value
                and recovery.instruction.strip()
            ):
                raise ValueError("fixed receipt recovery requires a positive receipt and a distinct known state")
        return self


class CalculationExclusion(StrictModel):
    authority: Name
    field: Text
    marker: Text
    verify_if_contains: Text


class WriteCalculation(StrictModel):
    source: Name
    equals: Annotated[dict[Text, Text], Field(min_length=1, max_length=8)]
    suffix_field: Text
    suffix: Text
    quantity: Text
    unit_price: Text
    argument: Name
    labels: Annotated[tuple[Text, ...], Field(min_length=1, max_length=8)]
    currency_fallback: bool = False
    exclude: CalculationExclusion | None = None
    item_listing: Literal["quantity_units"] | None = None

    @model_serializer(mode="wrap")
    def omit_unset_item_listing(self, handler):
        data = handler(self)
        if self.item_listing is None:
            data.pop("item_listing", None)
        return data

    def validate_sources(self, required: tuple[str, ...], sources: dict[str, Source]) -> None:
        if self.source not in required:
            raise ValueError("write calculation must use a required population")
        source = sources[self.source]
        projections = [item for item in source.observations if item.tool == source.lookup.tool]
        if source.reference or source.proposed_target or len(projections) != 1 or any(
            item.containers or item.container_matches or item.row_matches or not item.population_count
            for item in projections
        ):
            raise ValueError("write calculation requires one complete population projection")
        if not {*self.equals, self.suffix_field, self.quantity, self.unit_price} <= source.fields.keys():
            raise ValueError("write calculation fields must be declared on its source")
        if self.exclude:
            if self.exclude.authority == self.source or self.exclude.authority not in required:
                raise ValueError("write calculation exclusion needs a separate required authority")
            authority = sources[self.exclude.authority]
            if authority.reference or authority.proposed_target or authority.lookup.tool not in {
                projection.tool for projection in authority.observations
            }:
                raise ValueError("write calculation authority needs a direct observable lookup")


class DecimalTerm(StrictModel):
    source: Name
    amount: Text
    equals: Annotated[dict[Text, Text], Field(max_length=8)] = Field(default_factory=dict)
    percent: Text | None = None
    subtract: StrictBool = False
    one_row: StrictBool = False
    item: Text | None = None
    subtotal_labels: Annotated[tuple[Text, ...], Field(max_length=6)] = ()


class DecimalTotal(StrictModel):
    kind: Literal["decimal_total"]
    argument: Name
    labels: Annotated[tuple[Text, ...], Field(min_length=1, max_length=8)]
    terms: Annotated[tuple[DecimalTerm, ...], Field(min_length=1, max_length=8)]

    @model_validator(mode="after")
    def distinct_result_labels(self):
        groups = [self.labels, *(term.subtotal_labels for term in self.terms if term.subtotal_labels)]
        prior = []
        for group in groups:
            labels = [label.strip().casefold() for label in group]
            if not all(labels) or any(label in other or other in label for label in labels for other in prior):
                raise ValueError("decimal total and subtotal labels must identify separate amounts")
            prior.extend(labels)
        return self

    def validate_sources(self, required: tuple[Name, ...], sources: dict[str, Source]) -> None:
        for term in self.terms:
            if term.source not in required:
                raise ValueError("decimal total terms need required sources")
            source = sources[term.source]
            if (
                source.reference or source.proposed_target or source.alternate_workbook_lookup
                or len(source.observations) != 1
            ):
                raise ValueError("decimal total terms need one direct counted projection")
            projection, = source.observations
            if (
                projection.tool != source.lookup.tool or not projection.population_count
                or projection.containers or projection.container_matches or projection.row_matches
            ):
                raise ValueError("decimal total terms need one direct counted projection")
            fields = {term.amount, *term.equals}
            fields.update(key for key in (term.percent, term.item) if key)
            if not fields <= source.fields.keys():
                raise ValueError("decimal total term fields must be declared on the source")


class SingleWrite(StrictModel):
    result_path: ResultPath
    result_matches: Annotated[tuple[Match, ...], Field(min_length=1, max_length=8)]
    rejected_errors: Annotated[tuple[Text, ...], Field(max_length=8)] = ()
    result_scope: Annotated[tuple[FixedReceiptMatch, ...], Field(max_length=8)] = ()

    @model_serializer(mode="wrap")
    def omit_empty_scope(self, handler):
        data = handler(self)
        if not self.result_scope:
            data.pop("result_scope", None)
        return data

    @model_validator(mode="after")
    def concrete_scope(self):
        paths = {match.path for match in self.result_scope}
        if (
            len(paths) != len(self.result_scope)
            or any("*" in path for path in paths)
            or any(isinstance(match.value, str) and not match.value.strip() for match in self.result_scope)
            or self.result_path in paths
        ):
            raise ValueError("single-write scope requires distinct concrete target or effect fields")
        if any(match.path in paths for match in self.result_matches):
            raise ValueError("single-write scope and acknowledgement require separate fields")
        return self


class WriteCompletion(StrictModel):
    binding: WriteBinding | None = None
    result_arguments: Annotated[dict[Name, ResultPath], Field(max_length=8)] = Field(default_factory=dict)
    nonempty_result: Annotated[tuple[ResultPath, ...], Field(max_length=8)] = ()

    @model_validator(mode="after")
    def concrete_paths(self):
        if any("*" in path for path in (*self.result_arguments.values(), *self.nonempty_result)):
            raise ValueError("completion requires concrete result paths")
        return self


class CollectionPreservation(StrictModel):
    source: Name
    target_argument: Name
    target_field: Text
    argument: Name
    field: Text
    encoding: Literal["csv", "list", "csv_or_json_array"]
    empty_csv_noop: bool = False
    csv_list_alias: bool = False
    invalidated_by: Annotated[dict[Name, Name], Field(max_length=8)] = Field(default_factory=dict)

    @model_validator(mode="after")
    def validate_encoding(self):
        if self.empty_csv_noop and self.encoding == "list":
            raise ValueError("empty text no-op requires text encoding")
        if self.csv_list_alias and self.encoding != "csv":
            raise ValueError("CSV list alias requires CSV encoding")
        return self

    @model_serializer(mode="wrap")
    def omit_unset_csv_list_alias(self, handler):
        data = handler(self)
        if not self.csv_list_alias:
            data.pop("csv_list_alias", None)
        return data

    def replaces(self, value):
        return (
            value is not None
            and not (self.empty_csv_noop and value == "")
            and not (self.csv_list_alias and value == [])
        )

    def validate_source(self, required, sources):
        if self.source not in required:
            raise ValueError("collection preservation needs a required source")
        source = sources[self.source]
        if source.fields.get(self.target_field) != "nonempty_text":
            raise ValueError("collection preservation needs a nonempty target field")
        if source.fields.get(self.field) != "text_list":
            raise ValueError("collection preservation needs a projected text list")
        projections = [item for item in source.observations if item.tool == source.lookup.tool]
        if source.reference or source.proposed_target or not projections or any(
            not p.population_count for p in projections
        ):
            raise ValueError("collection preservation needs a complete direct lookup")


class ObservedIdentity(StrictModel):
    source: Name
    id_field: Text
    label_field: Text
    literal_prefix: Annotated[str, Field(max_length=8)] = ""
    ignore_label_case: bool = False
    fallback_argument: Name | None = None
    lookup_label_argument: Name | None = None
    worksheet_inventory: StrictBool = False
    slack_channel_names: StrictBool = False

    @model_serializer(mode="wrap")
    def omit_unused_label_selector(self, handler):
        data = handler(self)
        if self.lookup_label_argument is None:
            data.pop("lookup_label_argument", None)
        if not self.worksheet_inventory:
            data.pop("worksheet_inventory", None)
        if not self.slack_channel_names:
            data.pop("slack_channel_names", None)
        return data

    def validate_source(self, sources, required, literal):
        if self.source not in sources:
            raise ValueError("an observed identity needs a declared source")
        source = sources[self.source]
        if self.id_field == self.label_field or any(
            source.fields.get(field) != "nonempty_text" for field in (self.id_field, self.label_field)
        ):
            raise ValueError("observed identity uses distinct nonempty ID and label fields")
        if source.reference or source.proposed_target or len(source.observations) != 1:
            raise ValueError("observed identity needs one direct lookup projection")
        projection, = source.observations
        if (
            projection.tool != source.lookup.tool or projection.containers
            or projection.container_matches or projection.row_matches
        ):
            raise ValueError("observed identity needs a complete unfiltered direct lookup")
        if self.slack_channel_names and (
            self.lookup_label_argument is not None or self.worksheet_inventory
            or self.literal_prefix not in {"", "#"}
            or self.fallback_argument != "channel_name"
            or (self.id_field, self.label_field) != ("id", "name")
            or projection.tool != "slack_list_channels" or source.lookup.arguments
            or projection.rows != ("channels", "*") or projection.population_count != ("total",)
            or projection.argument_matches or projection.default_arguments
            or not any(
                match.path == ("success",) and match.operation == "equals" and match.value is True
                for match in projection.response_matches
            )
        ):
            raise ValueError("Slack channel names need the complete native active channel directory")
        if self.worksheet_inventory:
            if (
                self.lookup_label_argument is not None or self.source not in required
                or source.alternate_workbook_lookup or source.exact_miss or source.complete_empty
                or projection.tool != "google_sheets_get_spreadsheet_by_id"
                or projection.rows != ("spreadsheet", "worksheets", "*")
                or projection.population_count is not None
                or (self.id_field, self.label_field) != ("id", "title")
                or not any(
                    match.path == ("success",) and match.operation == "equals" and match.value is True
                    for match in projection.response_matches
                )
            ):
                raise ValueError("worksheet identity needs the required native workbook inventory")
            return
        if self.lookup_label_argument is None:
            if projection.population_count:
                return
            raise ValueError("observed identity needs a complete unfiltered direct lookup")
        if (
            self.source not in required
            or "*" in projection.rows
            or source.lookup.arguments.get(self.lookup_label_argument) != literal.removeprefix(self.literal_prefix)
        ):
            raise ValueError("a named identity needs an exact required lookup of the public label")


class TargetText(StrictModel):
    path: Path
    value: ResultPath | None = None
    where: Annotated[tuple[Match, ...], Field(max_length=8)] = ()

    @model_validator(mode="after")
    def validate_paths(self):
        if self.path[0] == "*":
            raise ValueError("target text must start at a declared field")
        if self.value is None and (len(self.path) != 1 or self.where):
            raise ValueError("nested target text selection needs a concrete value path")
        if self.value and "*" in self.value:
            raise ValueError("target text value must use a concrete path")
        return self


class RankedCategory(StrictModel):
    source: Name
    keywords: Text
    priority: Text
    value: Text
    texts: Annotated[tuple[TargetText, ...], Field(min_length=1, max_length=8)]
    arguments: Annotated[dict[Name, Text], Field(min_length=1, max_length=8)]
    result_arguments: Annotated[dict[Name, ResultPath], Field(min_length=1, max_length=8)]
    result_collection: ResultPath
    observed_arguments: Annotated[dict[Name, ResultPath], Field(max_length=8)] = Field(default_factory=dict)

    @model_serializer(mode="wrap")
    def omit_unused_observed_arguments(self, handler):
        data = handler(self)
        if not self.observed_arguments:
            data.pop("observed_arguments", None)
        return data

    @model_validator(mode="after")
    def validate_bindings(self):
        if len({self.keywords, self.priority, self.value}) != 3:
            raise ValueError("category keywords, priority, and value must be distinct fields")
        if self.arguments.keys() != self.result_arguments.keys():
            raise ValueError("category arguments need matching result paths")
        if self.observed_arguments.keys() - self.arguments.keys() or any(
            len(path) != 1 or path[0] == "*" for path in self.observed_arguments.values()
        ):
            raise ValueError("observed category arguments need direct paths for bound arguments")
        paths = (self.result_collection, *self.result_arguments.values())
        if len(set(paths)) != len(paths) or any("*" in path for path in paths):
            raise ValueError("category results need distinct concrete paths")
        return self


def _validate_eligibility_projection(source: Source, *, allow_containers: bool = False) -> None:
    if source.reference or source.proposed_target or len(source.observations) != 1:
        raise ValueError("write eligibility needs one counted direct lookup")
    projection, = source.observations
    if (
        projection.tool != source.lookup.tool
        or not projection.population_count
        or "*" in projection.population_count
        or projection.row_matches
        or (projection.containers and (not allow_containers or not projection.container_matches))
    ):
        raise ValueError("write eligibility needs a counted unfiltered population projection")


class TargetEligibility(StrictModel):
    source: Name
    target_argument: Name
    target_field: Text
    where: Annotated[tuple[Match, ...], Field(max_length=8)] = ()
    category: RankedCategory | None = None
    unchanged_arguments: Annotated[dict[Name, Text], Field(max_length=8)] = Field(default_factory=dict)

    @model_validator(mode="after")
    def validate_policy(self):
        if not (self.where or self.category):
            raise ValueError("write eligibility needs a target condition or category policy")
        if self.category and self.source == self.category.source:
            raise ValueError("category policy needs a source distinct from its targets")
        return self

    def validate_sources(self, sources: dict[str, Source], required: tuple[str, ...]) -> None:
        if self.source not in required or (self.category and self.category.source not in required):
            raise ValueError("write eligibility sources must be required by the write")
        source = sources[self.source]
        if source.proposed_target:
            if self.category:
                raise ValueError("ranked categories require a counted target population")
        else:
            _validate_eligibility_projection(source)
        if source.fields.get(self.target_field) != "nonempty_text":
            raise ValueError("write eligibility needs a nonempty target field")
        text_kinds = {"text", "nonempty_text", "nullable_text"}
        if any(source.fields.get(field) not in text_kinds for field in self.unchanged_arguments.values()):
            raise ValueError("unchanged write arguments need declared target text fields")
        for match in self.where:
            kind = source.fields.get(match.path[0])
            if (
                len(match.path) != 1
                or not isinstance(match.value, str)
                or kind not in text_kinds and not (kind == "text_list" and match.operation != "equals")
            ):
                raise ValueError("write eligibility conditions need directly declared text or text-list fields")
        if category := self.category:
            authority = sources[category.source]
            _validate_eligibility_projection(authority, allow_containers=True)
            if any(
                authority.fields.get(field) != "nonempty_text"
                for field in {category.keywords, category.priority, category.value, *category.arguments.values()}
            ):
                raise ValueError("category policy needs nonempty text fields from its source")
            if any(
                source.fields.get(path[0]) not in text_kinds
                for path in category.observed_arguments.values()
            ):
                raise ValueError("observed category arguments need declared target text fields")
            for text in category.texts:
                kind = source.fields.get(text.path[0])
                if (text.value is None and kind not in text_kinds) or (
                    text.value is not None and kind != "present"
                ):
                    raise ValueError("category text needs a declared text field or nested present field")


class QualifiedWritePrerequisite(StrictModel):
    from_tool: Name
    argument: Name
    result_target: ResultPath
    result_matches: Annotated[tuple[Match, ...], Field(min_length=1, max_length=8)]
    evidence_argument: Name | None = None
    evidence_fallback_argument: Name | None = None

    @model_validator(mode="after")
    def validate_result(self):
        if self.argument == self.evidence_argument:
            raise ValueError("qualified receipt target and evidence arguments must differ")
        if self.evidence_fallback_argument and (
            self.evidence_argument is None
            or self.evidence_fallback_argument in {self.argument, self.evidence_argument}
        ):
            raise ValueError("qualified receipt text alias needs distinct primary and fallback arguments")
        if "*" in self.result_target or any("*" in match.path for match in self.result_matches):
            raise ValueError("qualified receipt checks need concrete result paths")
        return self


class WritePayloadPatch(StrictModel):
    """Require named changes and preserve every other field in a merge payload."""

    argument: Literal["cells"]
    codec: Literal["google_sheets_cells"]
    source: Name
    required: Annotated[dict[Text, StrictStr | StrictInt | StrictBool], Field(min_length=1, max_length=8)]

    @field_validator("required")
    @classmethod
    def distinct_columns(cls, fields):
        aliases = {normalize_sheet_payload_field(field) for field in fields}
        if "" in aliases or len(aliases) != len(fields):
            raise ValueError("payload patch columns must be nonempty and distinct after normalization")
        return fields

    def validate_source(self, required, sources):
        if self.source not in required:
            raise ValueError("a payload patch needs a required spreadsheet source")
        source = sources[self.source]
        tool = "google_sheets_get_spreadsheet_by_id"
        arguments = source.lookup.arguments
        aliases = arguments.keys() & REQUIRED_LOOKUP_ALIASES[tool]
        if (
            source.lookup.tool != tool or source.reference or source.proposed_target
            or source.exact_miss or source.complete_empty or len(aliases) != 1
            or arguments.keys() - (aliases | {"includeGridData"})
            or type(arguments.get("includeGridData", False)) is not bool
        ):
            raise ValueError("a payload patch needs a direct named spreadsheet lookup")
        identity = arguments[next(iter(aliases))]
        if not isinstance(identity, str) or not identity.strip():
            raise ValueError("a payload patch needs a nonempty spreadsheet identity")
        if source.fields.get("id") != "nonempty_text" or source.fields.get("title") != "nonempty_text" or (
            source.fields.get("worksheets") != "present"
        ):
            raise ValueError("a payload patch needs spreadsheet id, title and worksheets fields")
        if len(source.observations) != 1:
            raise ValueError("a payload patch needs one direct spreadsheet projection")
        projection, = source.observations
        if (
            projection.tool != tool or projection.rows != ("spreadsheet",)
            or projection.containers or projection.container_matches or projection.population_count
        ):
            raise ValueError("a payload patch needs one direct spreadsheet projection")


class Write(StrictModel):
    tools: Annotated[tuple[Name, ...], Field(min_length=1, max_length=12)]
    requires: Annotated[tuple[Name, ...], Field(max_length=12)]
    instruction: Text
    request_only: Literal[True] | None = None
    handoffs: Annotated[tuple[WriteHandoff, ...], Field(max_length=4)] = ()
    after_actions: Annotated[tuple[ActionPrerequisite, ...], Field(max_length=4)] = ()
    binding: WriteBinding | None = None
    after_receipts: Annotated[
        tuple[ReceiptPrerequisite | FixedReceiptPrerequisite, ...], Field(max_length=8)
    ] = ()
    fixed_arguments: Annotated[dict[Name, Value], Field(max_length=8)] = Field(default_factory=dict)
    allowed_arguments: Annotated[tuple[Name, ...], Field(min_length=1, max_length=32)] = ()
    empty_json_list_arguments: Annotated[tuple[Name, ...], Field(max_length=8)] = ()
    require_populated_sheet_row: StrictBool = False
    require_single_gmail_to: StrictBool = False
    gmail_allowed_recipients: Annotated[tuple[Text, ...], Field(min_length=1, max_length=12)] = ()
    unavailable_evidence: Text | None = None
    unmapped_evidence: Text | None = None
    single_write: SingleWrite | None = None
    calculation: WriteCalculation | DecimalTotal | None = None
    completion: WriteCompletion | None = None
    preserve_collection: CollectionPreservation | None = None
    observed_identities: Annotated[dict[Name, ObservedIdentity], Field(max_length=4)] = Field(default_factory=dict)
    target_eligibility: TargetEligibility | None = None
    after_eligible_write: QualifiedWritePrerequisite | None = None
    payload_patch: WritePayloadPatch | None = None

    @field_validator("request_only", mode="before")
    @classmethod
    def explicit_request_flag(cls, value):
        if value is not True and value is not None:
            raise ValueError("request_only must be true when present")
        return value

    @field_validator("gmail_allowed_recipients")
    @classmethod
    def normalize_gmail_recipients(cls, values):
        addresses = tuple(value.lower() for value in values)
        if any(not GMAIL_ADDRESS.fullmatch(address) for address in addresses) or len(set(addresses)) != len(addresses):
            raise ValueError("Gmail allowed recipients need distinct bare addresses")
        return addresses

    @model_serializer(mode="wrap")
    def omit_unset_request_mode(self, handler):
        data = handler(self)
        if self.request_only is None:
            data.pop("request_only", None)
        if not self.handoffs:
            data.pop("handoffs", None)
        if not self.after_actions:
            data.pop("after_actions", None)
        if self.binding is None:
            data.pop("binding", None)
        if not self.after_receipts:
            data.pop("after_receipts", None)
        if not self.fixed_arguments:
            data.pop("fixed_arguments", None)
        if not self.allowed_arguments:
            data.pop("allowed_arguments", None)
        if not self.empty_json_list_arguments:
            data.pop("empty_json_list_arguments", None)
        if not self.require_populated_sheet_row:
            data.pop("require_populated_sheet_row", None)
        if not self.require_single_gmail_to:
            data.pop("require_single_gmail_to", None)
        if not self.gmail_allowed_recipients:
            data.pop("gmail_allowed_recipients", None)
        if self.unavailable_evidence is None:
            data.pop("unavailable_evidence", None)
        if self.unmapped_evidence is None:
            data.pop("unmapped_evidence", None)
        if self.single_write is None:
            data.pop("single_write", None)
        if self.calculation is None:
            data.pop("calculation", None)
        if self.completion is None:
            data.pop("completion", None)
        if self.preserve_collection is None:
            data.pop("preserve_collection", None)
        if not self.observed_identities:
            data.pop("observed_identities", None)
        if self.target_eligibility is None:
            data.pop("target_eligibility", None)
        if self.after_eligible_write is None:
            data.pop("after_eligible_write", None)
        if self.payload_patch is None:
            data.pop("payload_patch", None)
        return data

    @model_validator(mode="after")
    def evidence_mode(self):
        prerequisites = (
            self.requires or self.handoffs or self.after_actions or self.after_receipts
            or self.target_eligibility or self.after_eligible_write
        )
        if self.request_only and prerequisites:
            raise ValueError("a request-only write cannot declare evidence prerequisites")
        if not self.request_only and not prerequisites and self.unmapped_evidence is None:
            raise ValueError(
                "a write without evidence prerequisites must explicitly use request_only"
            )
        if self.unmapped_evidence is not None and (
            not self.unmapped_evidence.strip() or self.request_only or self.unavailable_evidence
            or self.completion
            or not (
                prerequisites or self.fixed_arguments or self.allowed_arguments
                or self.empty_json_list_arguments or self.require_populated_sheet_row
                or self.require_single_gmail_to or self.gmail_allowed_recipients or self.payload_patch
            )
        ):
            raise ValueError("unmapped evidence needs an independent check without completion or an unconditional hold")
        if len({handoff.argument for handoff in self.handoffs}) != len(self.handoffs):
            raise ValueError("a write argument can require only one handoff")
        if self.single_write and len(self.tools) != 1:
            raise ValueError("a single-write rule requires one writer with one receipt shape")
        if self.unavailable_evidence is not None and (
            not self.unavailable_evidence.strip()
            or self.completion or self.payload_patch or self.require_populated_sheet_row
            or self.require_single_gmail_to or self.gmail_allowed_recipients
        ):
            raise ValueError("an unavailable evidence hold needs a reason and cannot qualify payloads or completion")
        if self.require_single_gmail_to and (
            self.tools != ("gmail_send_email",)
            or (self.allowed_arguments and "to" not in self.allowed_arguments)
        ):
            raise ValueError("one Gmail To entry requires gmail_send_email and a permitted to argument")
        if self.gmail_allowed_recipients and self.tools != ("gmail_send_email",):
            raise ValueError("a Gmail audience allowlist requires gmail_send_email")
        if self.require_populated_sheet_row and any(
            tool not in SHEET_APPEND_PAYLOAD_ARGUMENTS
            or (self.allowed_arguments and not set(self.allowed_arguments).intersection(
                SHEET_APPEND_PAYLOAD_ARGUMENTS[tool]
            ))
            for tool in self.tools
        ):
            raise ValueError("a populated sheet row requires a Sheets append with a permitted payload argument")
        if self.payload_patch:
            if self.tools != ("google_sheets_update_row",):
                raise ValueError("the Sheets payload patch needs one google_sheets_update_row writer")
            if self.single_write:
                raise ValueError("single-write replacement does not check payload patches")
        if len({receipt.id for receipt in self.after_receipts}) != len(self.after_receipts):
            raise ValueError("write receipt prerequisite IDs must be distinct")
        if self.binding and self.binding.arguments.keys() & {
            handoff.argument for handoff in self.handoffs
        }:
            raise ValueError("a write argument cannot use both a binding and a handoff")
        dynamic_arguments = {handoff.argument for handoff in self.handoffs}
        if self.binding:
            dynamic_arguments.update(self.binding.arguments)
        fallback = [rule.fallback_argument for rule in self.observed_identities.values() if rule.fallback_argument]
        if any(
            not isinstance(self.fixed_arguments.get(argument), str) or not self.fixed_arguments[argument].strip()
            for argument in self.observed_identities
        ):
            raise ValueError("observed identity must qualify a fixed nonempty text argument")
        if any(
            not self.fixed_arguments[argument].startswith(rule.literal_prefix)
            or not self.fixed_arguments[argument].removeprefix(rule.literal_prefix).strip()
            for argument, rule in self.observed_identities.items()
        ):
            raise ValueError("observed identity label must come from the fixed literal")
        constrained = dynamic_arguments | self.fixed_arguments.keys() | set(self.empty_json_list_arguments)
        if self.calculation:
            constrained.add(self.calculation.argument)
        if self.preserve_collection:
            constrained.add(self.preserve_collection.argument)
        if patch := self.payload_patch:
            if patch.argument in constrained:
                raise ValueError("a payload patch cannot overlap another argument constraint")
            constrained.add(patch.argument)
        eligibility_arguments = set()
        if eligibility := self.target_eligibility:
            eligibility_arguments.add(eligibility.target_argument)
            if category := eligibility.category:
                eligibility_arguments.update(category.arguments)
                preservation = self.preserve_collection
                if (
                    eligibility.target_argument in category.arguments
                    or preservation is None
                    or (preservation.source, preservation.target_argument, preservation.target_field)
                    != (eligibility.source, eligibility.target_argument, eligibility.target_field)
                ):
                    raise ValueError("category requires collection preservation on the same target")
            if eligibility_arguments & eligibility.unchanged_arguments.keys():
                raise ValueError("unchanged arguments cannot overlap the target or a category argument")
            eligibility_arguments.update(eligibility.unchanged_arguments)
        if prerequisite := self.after_eligible_write:
            if self.target_eligibility:
                raise ValueError("a follow-through write already uses its producer's eligibility")
            eligibility_arguments.add(prerequisite.argument)
            if prerequisite.evidence_argument:
                eligibility_arguments.add(prerequisite.evidence_argument)
            if prerequisite.evidence_fallback_argument:
                eligibility_arguments.add(prerequisite.evidence_fallback_argument)
        if eligibility_arguments & constrained:
            raise ValueError("write eligibility arguments cannot overlap another argument constraint")
        constrained.update(eligibility_arguments)
        if len(set(fallback)) != len(fallback) or set(fallback) & constrained:
            raise ValueError("an observed identity fallback cannot overlap another write argument constraint")
        if rule := self.preserve_collection:
            if rule.argument == rule.target_argument:
                raise ValueError("collection preservation requires a separate target argument")
            if rule.argument in dynamic_arguments | self.fixed_arguments.keys() | set(self.empty_json_list_arguments):
                raise ValueError("collection preservation cannot overlap another argument constraint")
            if self.calculation and self.calculation.argument == rule.argument:
                raise ValueError("collection preservation cannot overlap a calculation")
            if set(self.tools) & rule.invalidated_by.keys():
                raise ValueError("collection preservation already tracks its own writers")
        if self.completion:
            if not self.single_write:
                raise ValueError("completion requires one writer with a declared native acknowledgment")
            if (
                self.handoffs or self.after_receipts or self.preserve_collection
                or self.observed_identities
                or self.target_eligibility or self.after_eligible_write
                or any(item.target_argument is not None for item in self.after_actions)
            ):
                raise ValueError("completion requires a single write with aggregate prerequisites")
            if self.binding and self.completion.binding:
                raise ValueError("completion and its write can share one binding")
            completion_binding = self.completion.binding or self.binding
            if self.completion.binding and self.fixed_arguments.keys() & self.completion.binding.arguments.keys():
                raise ValueError("a fixed write argument cannot also have a completion binding")
            known_arguments = self.fixed_arguments.keys() | (
                completion_binding.arguments.keys() if completion_binding else set()
            )
            if self.completion.result_arguments.keys() - known_arguments:
                raise ValueError("completion result arguments must be fixed or bound")
            scope = {match.path: match.value for match in self.single_write.result_scope}
            if any(
                argument in self.fixed_arguments and path in scope
                and (type(self.fixed_arguments[argument]) is not type(scope[path])
                     or self.fixed_arguments[argument] != scope[path])
                for argument, path in self.completion.result_arguments.items()
            ):
                raise ValueError("single-write scope contradicts fixed completion evidence")
            if self.calculation and self.calculation.argument in known_arguments:
                raise ValueError("a calculated argument cannot also have a completion binding")
        if self.fixed_arguments.keys() & dynamic_arguments:
            raise ValueError("a fixed write argument cannot also be a binding or handoff")
        empty_lists = set(self.empty_json_list_arguments)
        if len(empty_lists) != len(self.empty_json_list_arguments):
            raise ValueError("empty JSON list arguments must be distinct")
        if empty_lists & (self.fixed_arguments.keys() | dynamic_arguments):
            raise ValueError(
                "an empty JSON list argument cannot also have a fixed value or binding"
            )
        if self.calculation and self.calculation.argument in (
            self.fixed_arguments.keys() | dynamic_arguments | empty_lists
        ):
            raise ValueError("a calculated write argument cannot have another argument rule")
        if len({requirement.action for requirement in self.after_actions}) != len(
            self.after_actions
        ):
            raise ValueError("a write can require each action only once")
        if self.allowed_arguments:
            allowed = set(self.allowed_arguments)
            if len(allowed) != len(self.allowed_arguments):
                raise ValueError("allowed write arguments must be distinct")
            needed = constrained | set(fallback)
            if self.completion and self.completion.binding:
                needed.update(self.completion.binding.arguments)
            if self.preserve_collection:
                needed.add(self.preserve_collection.target_argument)
            needed.update(rule.target_argument[0] for rule in self.after_actions if rule.target_argument)
            for receipt in self.after_receipts:
                if isinstance(receipt, ReceiptPrerequisite):
                    needed.add(receipt.argument)
                    if receipt.inline:
                        needed.add(receipt.inline.text_argument)
                    if receipt.when_collection_contains:
                        needed.add(receipt.when_collection_contains.argument)
            if not needed <= allowed:
                raise ValueError("allowed write arguments must include every configured argument")
        return self


class ActionCall(StrictModel):
    tool: Name
    arguments: Annotated[dict[Name, Text], Field(min_length=1)]
    fixed: dict[Name, Value] = Field(default_factory=dict)
    result_matches: Annotated[tuple[Match, ...], Field(min_length=1)]
    collection_argument: Name | None = None
    collection_format: Literal["csv", "list"] = "csv"
    result_target: ResultPath | None = None
    result_collection: ResultPath | None = None

    @model_validator(mode="after")
    def distinct_arguments(self):
        if self.arguments.keys() & self.fixed.keys() or (
            self.collection_argument in self.arguments or self.collection_argument in self.fixed
        ):
            raise ValueError("action call arguments, fixed values, and collection must be distinct")
        if self.collection_argument and (
            self.result_target is None or self.result_collection is None
        ):
            raise ValueError("collection writes require returned target and collection paths")
        if self.result_collection is not None and self.collection_argument is None:
            raise ValueError("returned collection requires a collection argument")
        return self


class ActionRule(StrictModel):
    source: Name
    keyword_field: Text
    text_fields: Annotated[tuple[Text, ...], Field(min_length=1)]
    value_field: Text
    existing_field: Text
    evidence_fields: tuple[Text, ...] = ()

    @model_serializer(mode="wrap")
    def omit_empty_evidence(self, handler):
        data = handler(self)
        if not self.evidence_fields:
            data.pop("evidence_fields", None)
        return data

    @field_validator("text_fields")
    @classmethod
    def distinct_text_fields(cls, fields):
        if len(set(fields)) != len(fields):
            raise ValueError("action rule text fields must be distinct")
        return fields


class Action(StrictModel):
    id: Name
    authority: Text
    requires: tuple[Name, ...]
    source: Name
    key: Text
    where: tuple[Match, ...] = ()
    rule: ActionRule | None = None
    calls: Annotated[tuple[ActionCall, ...], Field(min_length=1)]
    trigger_tools: Annotated[tuple[Name, ...], Field(min_length=1)]
    instruction: Text

    @model_validator(mode="after")
    def validate_calls(self):
        if len(set(self.requires)) != len(self.requires):
            raise ValueError(f"{self.id} has duplicate required sources")
        if len(set(self.trigger_tools)) != len(self.trigger_tools):
            raise ValueError(f"{self.id} has duplicate action triggers")
        if len({call.tool for call in self.calls}) != len(self.calls):
            raise ValueError(f"{self.id} can declare each action call tool only once")
        for call in self.calls:
            if self.key not in call.arguments.values():
                raise ValueError(f"{self.id} action call {call.tool} must bind the target key")
            if bool(call.collection_argument) != bool(self.rule):
                raise ValueError(
                    f"{self.id} requires a collection argument exactly when it has a rule"
                )
        return self

    def validate_sources(self, sources: dict[str, Source]) -> None:
        missing = {self.source, *self.requires} - sources.keys()
        if missing:
            raise ValueError(f"{self.id} references unknown action sources: {sorted(missing)}")
        fields = sources[self.source].fields
        text_kinds = {"text", "nonempty_text"}
        if fields.get(self.key) != "nonempty_text":
            raise ValueError(f"{self.id} action key must be a declared nonempty_text field")
        if any(
            len(match.path) != 1 or match.path[0] == "*" or match.path[0] not in fields
            for match in self.where
        ):
            raise ValueError(f"{self.id} action where matches must name a declared target field")
        for call in self.calls:
            if any(fields.get(field) not in text_kinds for field in call.arguments.values()):
                raise ValueError(
                    f"{self.id} action call {call.tool} must bind declared text fields"
                )
        if rule := self.rule:
            if rule.source == self.source or rule.source not in sources:
                raise ValueError(f"{self.id} action rule must name a separate declared source")
            rule_fields = sources[rule.source].fields
            if any(
                rule_fields.get(field) != "nonempty_text"
                for field in (rule.keyword_field, rule.value_field)
            ):
                raise ValueError(
                    f"{self.id} action rule keyword and value must be nonempty_text fields"
                )
            if any(rule_fields.get(field) != "nonempty_text" for field in rule.evidence_fields):
                raise ValueError(f"{self.id} action rule evidence must be nonempty_text fields")
            if any(
                fields.get(field) not in text_kinds | {"nullable_text"}
                for field in rule.text_fields
            ):
                raise ValueError(
                    f"{self.id} action rule text fields must be declared target text fields"
                )
            if fields.get(rule.existing_field) != "text_list":
                raise ValueError(f"{self.id} action rule existing field must be a target text_list")


class FeedbackContract(StrictModel):
    schema_version: Literal[1]
    task: TaskName
    scoring_manifest_sha256: Digest | None
    sources: Annotated[tuple[Source, ...], Field(max_length=16)]
    writes: Annotated[tuple[Write, ...], Field(max_length=8)]
    actions: tuple[Action, ...] = ()

    @model_serializer(mode="wrap")
    def omit_empty_actions(self, handler):
        data = handler(self)
        if not self.actions:
            data.pop("actions", None)
        return data

    @model_validator(mode="after")
    def cross_references(self):
        if not (self.writes or self.actions):
            raise ValueError("feedback requires at least one write or action")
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
                if prior[link.source].proposed_target:
                    raise ValueError(f"{source.id} cannot reference a proposed target source")
                if predicate := link.when:
                    authority = prior.get(predicate.source)
                    path = predicate.match.path
                    if (
                        not authority
                        or authority.proposed_target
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
        proposed_sources = {name for name, source in prior.items() if source.proposed_target}
        used_writes: dict[str, Write] = {}
        for write in self.writes:
            if (
                len(set(write.requires)) != len(write.requires)
                or set(write.requires) - prior.keys()
            ):
                raise ValueError(f"{write.tools} references unknown or duplicate sources")
            if len(set(write.tools)) != len(write.tools) or used_writes.keys() & set(write.tools):
                raise ValueError(f"write tools must belong to one feedback stage: {write.tools}")
            if any(handoff.from_tool not in used_writes for handoff in write.handoffs):
                raise ValueError(f"{write.tools} requires a handoff from an earlier write stage")
            if any(receipt.from_tool not in used_writes for receipt in write.after_receipts):
                raise ValueError(f"{write.tools} requires a receipt from an earlier write stage")
            if any(
                used_writes[prerequisite.from_tool].unavailable_evidence
                for prerequisite in (*write.handoffs, *write.after_receipts)
            ):
                raise ValueError("a write cannot require a receipt from a writer held for unavailable evidence")
            if any(
                used_writes[prerequisite.from_tool].unmapped_evidence
                for prerequisite in (*write.handoffs, *write.after_receipts)
            ):
                raise ValueError("a write prerequisite cannot rely on a writer with unmapped evidence")
            eligibility = write.target_eligibility
            if eligibility:
                eligibility.validate_sources(prior, write.requires)
            if prerequisite := write.after_eligible_write:
                producer = used_writes.get(prerequisite.from_tool)
                if producer is None or (eligibility := producer.target_eligibility) is None:
                    raise ValueError("a qualified receipt requires an earlier target-eligible write")
                if set(producer.requires) - set(write.requires):
                    raise ValueError("a qualified receipt requires the producer's evidence sources")
                if prerequisite.evidence_argument and not eligibility.category:
                    raise ValueError("qualified receipt text evidence requires a producer category")
                required = {eligibility.source}
                if eligibility.category:
                    required.add(eligibility.category.source)
                if (
                    len(producer.tools) != 1
                    or set(producer.requires) != required
                    or producer.handoffs
                    or producer.after_actions
                    or producer.after_receipts
                    or producer.binding
                    or producer.single_write
                    or producer.calculation
                    or producer.observed_identities
                    or producer.payload_patch
                    or producer.require_populated_sheet_row
                    or producer.require_single_gmail_to
                    or producer.gmail_allowed_recipients
                    or producer.unavailable_evidence
                    or producer.unmapped_evidence
                    or (producer.preserve_collection and not eligibility.category)
                ):
                    raise ValueError("a qualified receipt producer must use reconstructible eligibility")
            qualified_sources = {eligibility.source} if eligibility else set()
            if proposed_sources.intersection(write.requires) - qualified_sources:
                raise ValueError("a proposed target source must be scoped to its write eligibility")
            if write.calculation:
                write.calculation.validate_sources(write.requires, prior)
            if write.preserve_collection:
                write.preserve_collection.validate_source(write.requires, prior)
            if write.payload_patch:
                write.payload_patch.validate_source(write.requires, prior)
            for argument, identity in write.observed_identities.items():
                identity.validate_source(prior, write.requires, write.fixed_arguments[argument])
                if identity.slack_channel_names and (
                    write.tools != ("slack_send_channel_message",) or argument != "channel"
                ):
                    raise ValueError("Slack channel names need the native channel message writer")
                if identity.worksheet_inventory:
                    workbook = write.observed_identities.get("spreadsheet")
                    source = prior[identity.source]
                    if (
                        write.tools != ("google_sheets_update_row",) or argument != "worksheet"
                        or identity.fallback_argument not in {None, "worksheet_id"}
                        or workbook is None or workbook.lookup_label_argument is None
                        or (workbook.id_field, workbook.label_field) != ("id", "title")
                        or workbook.fallback_argument not in {None, "spreadsheet_id"}
                    ):
                        raise ValueError("worksheet identity needs a bound Sheets update workbook")
                    workbook_source = prior.get(workbook.source)
                    if (
                        workbook_source is None or workbook_source.lookup != source.lookup
                        or len(workbook_source.observations) != 1
                        or workbook_source.observations[0].rows != ("spreadsheet",)
                        or workbook_source.observations[0].default_arguments
                        != source.observations[0].default_arguments
                        or workbook.lookup_label_argument not in REQUIRED_LOOKUP_ALIASES[source.lookup.tool]
                    ):
                        raise ValueError("workbook and worksheet identities need the same native lookup")
            if binding := write.binding or (write.completion.binding if write.completion else None):
                if binding.source not in write.requires:
                    raise ValueError("a write binding must name a required source")
                source = prior[binding.source]
                if any(
                    source.fields.get(field) != "nonempty_text"
                    for field in binding.arguments.values()
                ):
                    raise ValueError("write bindings require declared nonempty text fields")
                projections = [
                    item for item in source.observations if item.tool == source.lookup.tool
                ]
                if (
                    source.reference
                    or source.proposed_target
                    or not projections
                    or any(not item.population_count for item in projections)
                ):
                    raise ValueError(
                        "write bindings require a complete population lookup on one source"
                    )
                if binding.selection:
                    binding.selection.validate_source(source, projections)
                if binding.direct_read:
                    if binding.selection or write.completion:
                        raise ValueError("direct-read fallback requires a nonranked proposal binding")
                    binding.direct_read.validate_source(source)
            for prerequisite in write.after_actions:
                coverage = prerequisite.coverage
                if coverage and (
                    stage := write if coverage.tool in write.tools else used_writes.get(coverage.tool)
                ):
                    if stage.unavailable_evidence:
                        raise ValueError("action coverage cannot require a writer held for unavailable evidence")
                    if stage.unmapped_evidence:
                        raise ValueError("action coverage cannot require a writer with unmapped evidence")
                if (
                    coverage
                    and coverage.tool not in used_writes
                    and (not prerequisite.target_argument or coverage.tool not in write.tools)
                ):
                    raise ValueError(
                        "target coverage needs an earlier or per-target current write tool"
                    )
            used_writes.update(dict.fromkeys(write.tools, write))
        action_ids: set[str] = set()
        for action in self.actions:
            if action.id in action_ids:
                raise ValueError(f"duplicate feedback action {action.id}")
            action_ids.add(action.id)
            action.validate_sources(prior)
            if any(
                call.tool in used_writes and used_writes[call.tool].unavailable_evidence
                for call in action.calls
            ):
                raise ValueError("an action cannot propose a writer held for unavailable evidence")
            if any(
                call.tool in used_writes and used_writes[call.tool].unmapped_evidence
                for call in action.calls
            ):
                raise ValueError("an action cannot propose a writer with unmapped evidence")
            action_sources = {action.source, *action.requires}
            if action.rule:
                action_sources.add(action.rule.source)
            if action_sources & proposed_sources:
                raise ValueError("an action cannot use a proposed target source")
        if any(p.action not in action_ids for write in self.writes for p in write.after_actions):
            raise ValueError("write prerequisite references an unknown feedback action")
        rules = {action.id: action.rule for action in self.actions if action.rule}
        for write in self.writes:
            for requirement in write.after_actions:
                if (coverage := requirement.coverage) and coverage.fields:
                    rule = rules.get(requirement.action)
                    if rule is None or any(
                        field.rule_field not in rule.evidence_fields for field in coverage.fields
                    ):
                        raise ValueError(
                            "coverage field must name evidence from the required action rule"
                        )
        return self


def load_feedback_contract(raw: str | bytes) -> FeedbackContract:
    return FeedbackContract.model_validate(_decode(raw))


def validate_scoring_binding(contract: FeedbackContract) -> None:
    if contract.scoring_manifest_sha256 is None:
        raise ValueError(f"{contract.task} feedback requires an installed scoring manifest")
    scoring = load_task_contract(contract.task)
    if canonical_contract_digest(scoring) != contract.scoring_manifest_sha256:
        raise ValueError(f"{contract.task} feedback is bound to a different scoring manifest")


def validate_proposal_binding(contract: FeedbackContract) -> None:
    if contract.scoring_manifest_sha256 is not None:
        validate_scoring_binding(contract)
    elif contract.task in supported_tasks():
        raise ValueError(f"{contract.task} feedback omits its installed scoring manifest")


def validate_feedback_tools(contract: FeedbackContract, allowed: set[str] | None = None) -> None:
    """Check feedback tool roles and the installed callables' accepted arguments."""
    from automationbench.tools import TOOL_METADATA

    from .limited_tools import _ZAPIER_TOOLS

    def validate(tool: str, kinds: set[str]):
        action = _ZAPIER_TOOLS.get(tool)
        kind = TOOL_METADATA.get(action, {}).get("type")
        if tool in LEGACY_FEEDBACK_WRITES:
            kind = "write"
        if kind == "search_or_write" and tool in OBSERVATIONAL_SEARCH_OR_WRITE:
            kind = "search"
        if action is None or kind not in kinds:
            raise ValueError(f"{tool} cannot be used for this feedback role")
        if allowed is not None and tool not in allowed:
            raise ValueError(f"{tool} is not visible to {contract.task}")
        return action

    def validate_arguments(tool, action, arguments: set[str], role: str):
        parameters = inspect.signature(action).parameters
        if not arguments <= parameters.keys() - {"world"}:
            raise ValueError(f"{tool} declares unknown feedback {role} arguments")
        required = {
            name
            for name, argument in parameters.items()
            if name != "world"
            and argument.default is inspect.Parameter.empty
            and argument.kind
            not in (inspect.Parameter.VAR_POSITIONAL, inspect.Parameter.VAR_KEYWORD)
        }
        if not required <= arguments:
            raise ValueError(f"{tool} omits required feedback {role} arguments")
        if (aliases := REQUIRED_LOOKUP_ALIASES.get(tool)) and not arguments & aliases:
            raise ValueError(f"{tool} omits a required {role} identity")

    def validate_defaults(tool, action, defaults):
        parameters = inspect.signature(action).parameters
        for name, value in defaults.items():
            if name == "world" or name not in parameters:
                raise ValueError(f"{tool} declares an unknown default argument {name}")
            native = parameters[name].default
            if type(native) is not type(value) or native != value:
                raise ValueError(f"{tool} declares a different native default for {name}")

    read_kinds = {"read", "read_bulk", "search"}
    write_kinds = {"write", "write_bulk"}
    for source in contract.sources:
        lookup = source.lookup
        action = validate(lookup.tool, read_kinds)
        if source.alternate_workbook_lookup:
            validate(source.alternate_workbook_lookup.tool, read_kinds)
        arguments = set(lookup.arguments)
        if lookup.record_argument:
            arguments.add(lookup.record_argument)
        validate_arguments(lookup.tool, action, arguments, "lookup")
        if source.proposed_target and source.proposed_target.default_arguments:
            validate_defaults(lookup.tool, action, source.proposed_target.default_arguments)
        for projection in source.observations:
            reader = validate(projection.tool, read_kinds)
            if projection.default_arguments:
                validate_defaults(projection.tool, reader, projection.default_arguments)
    for step in contract.writes:
        if step.binding and (direct := step.binding.direct_read):
            reader = validate(direct.tool, {"read"})
            validate_arguments(
                direct.tool, reader, {direct.id_argument, *direct.arguments, *direct.default_arguments},
                "direct read",
            )
            if direct.default_arguments:
                validate_defaults(direct.tool, reader, direct.default_arguments)
        for tool in step.tools:
            action = validate(tool, write_kinds | {"search_or_write"})
            if step.allowed_arguments:
                validate_arguments(tool, action, set(step.allowed_arguments), "allowed write")
            binding = step.binding or (step.completion.binding if step.completion else None)
            if (
                step.handoffs
                or step.after_actions
                or binding
                or step.after_receipts
                or step.fixed_arguments
                or step.empty_json_list_arguments
                or step.calculation
                or step.preserve_collection
                or step.target_eligibility
                or step.after_eligible_write
                or step.payload_patch
            ):
                signature = inspect.signature(action).parameters
                parameters = signature.keys() - {"world"}
                if any(handoff.argument not in parameters for handoff in step.handoffs):
                    raise ValueError(f"{tool} declares an unknown handoff argument")
                if binding and not binding.arguments.keys() <= parameters:
                    raise ValueError(f"{tool} declares an unknown binding argument")
                if not step.fixed_arguments.keys() <= parameters:
                    raise ValueError(f"{tool} declares an unknown fixed write argument")
                for argument, identity in step.observed_identities.items():
                    if identity.fallback_argument and (
                        identity.fallback_argument not in parameters
                        or signature[argument].default not in (None, "")
                    ):
                        raise ValueError(f"{tool} declares an unsupported observed identity fallback")
                if step.calculation and step.calculation.argument not in parameters:
                    raise ValueError(f"{tool} declares an unknown calculated write argument")
                if step.payload_patch and step.payload_patch.argument not in parameters:
                    raise ValueError(f"{tool} declares an unknown payload patch argument")
                if step.preserve_collection and {
                    step.preserve_collection.argument, step.preserve_collection.target_argument
                } - parameters:
                    raise ValueError(f"{tool} declares an unknown collection preservation argument")
                if eligibility := step.target_eligibility:
                    inputs = {eligibility.target_argument, *eligibility.unchanged_arguments}
                    if eligibility.category:
                        inputs.update(eligibility.category.arguments)
                    if inputs - parameters:
                        raise ValueError(f"{tool} declares an unknown eligibility argument")
                    if any(
                        signature[name].default is inspect.Parameter.empty
                        for name in eligibility.unchanged_arguments
                    ):
                        raise ValueError(f"{tool} declares a required argument as an optional unchanged value")
                if prerequisite := step.after_eligible_write:
                    inputs = {prerequisite.argument}
                    if prerequisite.evidence_argument:
                        inputs.add(prerequisite.evidence_argument)
                    if prerequisite.evidence_fallback_argument:
                        inputs.add(prerequisite.evidence_fallback_argument)
                    if inputs - parameters:
                        raise ValueError(f"{tool} declares an unknown qualified receipt argument")
                    if prerequisite.evidence_fallback_argument and any(
                        signature[name].default not in (None, "")
                        for name in (prerequisite.evidence_argument, prerequisite.evidence_fallback_argument)
                    ):
                        raise ValueError(f"{tool} qualifies a text alias whose native argument is required")
                if not set(step.empty_json_list_arguments) <= parameters:
                    raise ValueError(f"{tool} declares an unknown empty JSON list argument")
                if any(
                    not empty_json_list(signature[name].default)
                    for name in step.empty_json_list_arguments
                ):
                    raise ValueError(
                        f"{tool} requires an optional empty default for JSON list checks"
                    )
                for receipt in step.after_receipts:
                    if isinstance(receipt, FixedReceiptPrerequisite):
                        continue
                    inputs = {receipt.argument}
                    if receipt.when_collection_contains:
                        inputs.add(receipt.when_collection_contains.argument)
                    if receipt.inline:
                        inputs.add(receipt.inline.text_argument)
                    if inputs - parameters:
                        raise ValueError(f"{tool} declares an unknown receipt argument")
                if any(
                    check.target_argument and check.target_argument[0] not in parameters
                    for check in step.after_actions
                ):
                    raise ValueError(f"{tool} declares an unknown target argument")
        for handoff in step.handoffs:
            if handoff.origin_arguments:
                producer = validate(handoff.from_tool, write_kinds | {"search_or_write"})
                parameters = inspect.signature(producer).parameters.keys() - {"world"}
                if any(rule.path[0] not in parameters for rule in handoff.origin_arguments):
                    raise ValueError(f"{handoff.from_tool} declares an unknown origin argument")
        for receipt in step.after_receipts:
            producer = validate(receipt.from_tool, write_kinds)
            parameters = inspect.signature(producer).parameters.keys() - {"world"}
            if isinstance(receipt, FixedReceiptPrerequisite):
                if any(test.path[0] not in parameters for test in receipt.from_matches):
                    raise ValueError(f"{receipt.from_tool} declares unknown earlier write arguments")
                continue
            inputs = {receipt.from_argument, *receipt.fixed}
            if receipt.from_text_argument:
                inputs.add(receipt.from_text_argument)
            if inputs - parameters:
                raise ValueError(f"{receipt.from_tool} declares unknown receipt scope arguments")
        if step.preserve_collection:
            for tool, target in step.preserve_collection.invalidated_by.items():
                mutator = validate(tool, write_kinds | {"search_or_write"})
                if target not in inspect.signature(mutator).parameters.keys() - {"world"}:
                    raise ValueError(f"{tool} declares an unknown collection target argument")
        for requirement in step.after_actions:
            if coverage := requirement.coverage:
                native = validate(coverage.tool, write_kinds)
                parameters = inspect.signature(native).parameters.keys() - {"world"}
                if (
                    coverage.argument_target[0] not in parameters
                    or any(match.path[0] not in parameters for match in coverage.argument_matches)
                    or any(field.argument_path[0] not in parameters for field in coverage.fields)
                ):
                    raise ValueError(f"{coverage.tool} declares an unknown coverage argument")
    action_kinds = read_kinds | write_kinds
    for step in contract.actions:
        for tool in step.trigger_tools:
            validate(tool, action_kinds)
        for call in step.calls:
            action = validate(call.tool, write_kinds if step.rule else action_kinds)
            arguments = call.arguments.keys() | call.fixed.keys()
            if call.collection_argument:
                arguments.add(call.collection_argument)
            validate_arguments(call.tool, action, arguments, "action")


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
