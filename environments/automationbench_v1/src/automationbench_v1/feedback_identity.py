"""Resolve an identifier from a concrete native tool response path."""

from typing import Annotated

from pydantic import Field, StrictInt

ResultPathElement = str | Annotated[StrictInt, Field(ge=0)]
ResultPath = Annotated[tuple[ResultPathElement, ...], Field(min_length=1, max_length=8)]


def result_value(payload: object, path: tuple[ResultPathElement, ...]) -> object:
    value = payload
    for segment in path:
        array_index = type(segment) is int and isinstance(value, list) and 0 <= segment < len(value)
        object_field = isinstance(segment, str) and isinstance(value, dict) and segment in value
        if not (array_index or object_field):
            return None
        value = value[segment]
    return value


def result_identity(payload: object, path: tuple[ResultPathElement, ...]) -> str | int | None:
    value = result_value(payload, path)
    if type(value) is int or isinstance(value, str) and value.strip():
        return value
    return None
