# Copyright 2026 Zapier, Inc.
# SPDX-License-Identifier: MIT

"""airtablecli tools from needs/outputs fixtures."""

from __future__ import annotations

import json
from typing import Any, Dict, List

from automationbench.schema.world import WorldState
from automationbench.tools.zapier.action_utils import (
    _build_response,
    find_records,
    values_match,
)
from automationbench.tools.zapier.types import register_metadata


def airtable_Get_Columns_from_Table(
    world: WorldState,
    baseId: str,
    tableId: str,
) -> str:
    """Tool for Get Columns from Table."""
    app_state = world.airtable
    params = {
        "baseId": baseId,
        "tableId": tableId,
    }
    params = {k: v for k, v in params.items() if v is not None and v != ""}
    results: List[Dict[str, Any]] = []
    records = find_records(app_state, "01930344-d1a0-c1bf-b8a8-ae628d53ad48", params)
    results = [record.to_result_dict() for record in records]
    template = {
        "success": True,
        "invocation_id": "3e4bb1b9-40e1-47bc-8d09-a796a4ee3d7d",
        "response_uuid": "3e4bb1b9-40e1-47bc-8d09-a796a4ee3d7d",
        "status": "success",
        "results": [
            {
                "tables": [
                    {
                        "id": "tblNewTable123",
                        "name": "My New Table",
                        "description": "A table for storing data",
                        "fields": [
                            {
                                "id": "fldPrimary123",
                                "name": "Name",
                                "type": "singleLineText",
                                "description": None,
                            }
                        ],
                    }
                ]
            }
        ],
    }
    response = _build_response(template, results, params)
    return json.dumps(response)


register_metadata(
    airtable_Get_Columns_from_Table,
    {
        "selected_api": "AirtableCLIAPI@3.11.0",
        "action": "01930344-d1a0-c1bf-b8a8-ae628d53ad48",
        "type": "search",
        "action_id": "01930344-d1a0-c1bf-b8a8-ae628d53ad48",
    },
)


def airtable_Get_Columns_from_Table_1(
    world: WorldState,
    base_id: str,
    table_id: str,
    field_name: str,
    field_value: str,
    max_records: int | None = None,
) -> str:
    """Tool for Get Columns from Table."""
    app_state = world.airtable
    params = {
        "base_id": base_id,
        "table_id": table_id,
        "field_name": field_name,
        "field_value": field_value,
        "max_records": max_records,
    }
    params = {k: v for k, v in params.items() if v is not None and v != ""}
    results: List[Dict[str, Any]] = []
    records = find_records(app_state, "019307ca-1b43-d28d-9a8a-87086a65f365", params)
    results = [record.to_result_dict() for record in records]
    template = {
        "success": True,
        "invocation_id": "7e8935ab-2aa4-4a51-9e10-a21b83452395",
        "response_uuid": "7e8935ab-2aa4-4a51-9e10-a21b83452395",
        "status": "success",
        "results": [],
    }
    response = _build_response(template, results, params)
    return json.dumps(response)


register_metadata(
    airtable_Get_Columns_from_Table_1,
    {
        "selected_api": "AirtableCLIAPI@3.11.0",
        "action": "019307ca-1b43-d28d-9a8a-87086a65f365",
        "type": "search",
        "action_id": "019307ca-1b43-d28d-9a8a-87086a65f365",
    },
)


def airtable_add_comment(
    world: WorldState,
    applicationId: str,
    tableName: str,
    recordId: str,
    commentText: str,
) -> str:
    """Tool for Add Comment to Record."""
    app_state = world.airtable
    params = {
        "applicationId": applicationId,
        "tableName": tableName,
        "recordId": recordId,
        "commentText": commentText,
    }
    params = {k: v for k, v in params.items() if v is not None and v != ""}
    results: List[Dict[str, Any]] = []
    record = app_state.record_action("add_comment", params)
    results = [record.to_result_dict()]
    template = {
        "success": True,
        "invocation_id": "0359d1c4-d5c0-4549-9825-131083e1d3e9",
        "response_uuid": "0359d1c4-d5c0-4549-9825-131083e1d3e9",
        "status": "success",
        "results": [
            {
                "id": "comABC123def456",
                "text": "sample_commentText",
                "author": None,
                "author__name": "Sample User",
                "author__email": "user@example.com",
                "author__id": "usrDEF456ghi789",
                "createdTime": "2024-01-15T10:30:00.000Z",
                "recordId": "sample_recordId",
            }
        ],
    }
    response = _build_response(template, results, params)
    return json.dumps(response)


register_metadata(
    airtable_add_comment,
    {
        "selected_api": "AirtableCLIAPI@3.11.0",
        "action": "add_comment",
        "type": "write",
        "action_id": "core:3112984",
    },
)


def airtable_base(
    world: WorldState,
    base_id: str,
    include_schema: bool | None = None,
    include_permissions: bool | None = None,
) -> str:
    """Tool for New Base."""
    app_state = world.airtable
    params = {
        "base_id": base_id,
        "include_schema": include_schema,
        "include_permissions": include_permissions,
    }
    params = {k: v for k, v in params.items() if v is not None and v != ""}
    results: List[Dict[str, Any]] = []
    records = find_records(app_state, "base", params)
    results = [record.to_result_dict() for record in records]
    template = None
    response = _build_response(template, results, params)
    return json.dumps(response)


register_metadata(
    airtable_base,
    {
        "selected_api": "AirtableCLIAPI@3.11.0",
        "action": "base",
        "type": "read",
        "action_id": "core:3112958",
    },
)


def airtable_createRecord(
    world: WorldState,
    applicationId: str,
    tableName: str,
    fields_json: str | None = None,
) -> str:
    """Tool for Create Record.

    Args:
        applicationId: The Airtable base ID
        tableName: The table name or ID
        fields_json: JSON string of fields to set, e.g. '{"Name": "Acme", "Status": "Active"}'
    """
    app_state = world.airtable
    params = {
        "applicationId": applicationId,
        "tableName": tableName,
    }
    if fields_json:
        try:
            params["fields"] = json.loads(fields_json)
        except json.JSONDecodeError:
            pass
    params = {k: v for k, v in params.items() if v is not None and v != ""}
    results: List[Dict[str, Any]] = []
    record = app_state.record_action("createRecord", params)
    results = [record.to_result_dict()]
    template = {
        "success": True,
        "invocation_id": "b27ae894-eb45-400f-932c-c6ae52f726f3",
        "response_uuid": "b27ae894-eb45-400f-932c-c6ae52f726f3",
        "status": "success",
        "results": [
            {"id": "rec1234567890abcd", "createdTime": "2018-06-06T13:28:22.000Z", "fields": {}}
        ],
    }
    response = _build_response(template, results, params)
    return json.dumps(response)


register_metadata(
    airtable_createRecord,
    {
        "selected_api": "AirtableCLIAPI@3.11.0",
        "action": "createRecord",
        "type": "write",
        "action_id": "core:3112977",
    },
)


def airtable_create_record(
    world: WorldState,
    applicationId: str,
    tableName: str,
    fields_json: str | None = None,
) -> str:
    """Tool alias for Create Record.

    Args:
        applicationId: The Airtable base ID
        tableName: The table name or ID
        fields_json: JSON string of fields to set, e.g. '{"Name": "Acme", "Status": "Active"}'
    """
    return airtable_createRecord(
        world, applicationId=applicationId, tableName=tableName, fields_json=fields_json
    )


register_metadata(
    airtable_create_record,
    {
        "selected_api": "AirtableCLIAPI@3.11.0",
        "action": "createRecord",
        "type": "write",
        "action_id": "core:3112977",
    },
)


def airtable_createRecords(
    world: WorldState,
    applicationId: str,
    tableName: str,
    cacheCopy: str | None = None,
) -> str:
    """Tool for Create Records (Advanced)."""
    app_state = world.airtable
    params = {
        "cacheCopy": cacheCopy,
        "applicationId": applicationId,
        "tableName": tableName,
    }
    params = {k: v for k, v in params.items() if v is not None and v != ""}
    results: List[Dict[str, Any]] = []
    record = app_state.record_action("createRecords", params)
    results = [record.to_result_dict()]
    template = {
        "success": True,
        "invocation_id": "5399f162-adaa-4329-ae39-971d1a14ecb4",
        "response_uuid": "5399f162-adaa-4329-ae39-971d1a14ecb4",
        "status": "success",
        "results": [
            {
                "id": "rec1234",
                "createdTime": "2018-06-06T13:28:22.000Z",
                "records": '[{"id":"rec1234","createdTime":"2018-06-06T13:28:22.000Z"},{"id":"rec1235","createdTime":"2018-06-03T13:28:22.000Z"}]',
            }
        ],
    }
    response = _build_response(template, results, params)
    return json.dumps(response)


register_metadata(
    airtable_createRecords,
    {
        "selected_api": "AirtableCLIAPI@3.11.0",
        "action": "createRecords",
        "type": "write",
        "action_id": "core:3112979",
    },
)


def airtable_create_base(
    world: WorldState,
    baseName: str,
    workspaceId: str,
    tableCount: int,
) -> str:
    """Tool for Create Base."""
    app_state = world.airtable
    params = {
        "baseName": baseName,
        "workspaceId": workspaceId,
        "tableCount": tableCount,
    }
    params = {k: v for k, v in params.items() if v is not None and v != ""}
    results: List[Dict[str, Any]] = []
    record = app_state.record_action("create_base", params)
    results = [record.to_result_dict()]
    template = {
        "success": True,
        "invocation_id": "8e508fc4-7d5d-46d6-92f2-8542580d2cbd",
        "response_uuid": "8e508fc4-7d5d-46d6-92f2-8542580d2cbd",
        "status": "success",
        "results": [
            {
                "id": "appNewBase123",
                "name": "sample_baseName",
                "permissionLevel": "create",
                "workspaceId": "sample_workspaceId",
                "tableCount": 1,
                "tables": [],
                "created_at": "2024-12-24T00:00:00.000Z",
                "status": "active",
            }
        ],
    }
    response = _build_response(template, results, params)
    return json.dumps(response)


register_metadata(
    airtable_create_base,
    {
        "selected_api": "AirtableCLIAPI@3.11.0",
        "action": "create_base",
        "type": "write",
        "action_id": "core:3112982",
    },
)


def airtable_create_or_update_record(
    world: WorldState,
    applicationId: str,
    tableName: str,
    lookupPrimary: str,
    helptext: str | None = None,
    lookupSecondary: str | None = None,
) -> str:
    """Tool for Create or Update Record."""
    app_state = world.airtable
    params = {
        "applicationId": applicationId,
        "tableName": tableName,
        "helptext": helptext,
        "lookupPrimary": lookupPrimary,
        "lookupSecondary": lookupSecondary,
    }
    params = {k: v for k, v in params.items() if v is not None and v != ""}
    results: List[Dict[str, Any]] = []
    record = app_state.record_action("create_or_update_record", params)
    results = [record.to_result_dict()]
    template = {
        "success": True,
        "invocation_id": "cd71e741-d4df-422d-9ec7-021ae772a932",
        "response_uuid": "cd71e741-d4df-422d-9ec7-021ae772a932",
        "status": "success",
        "results": [
            {
                "id": "rec1234",
                "existing_record_was_found": "false",
                "fields": {"lookupPrimary": "sample_lookupPrimary"},
                "createdTime": "2024-12-24T00:00:00.000Z",
            }
        ],
    }
    response = _build_response(template, results, params)
    return json.dumps(response)


register_metadata(
    airtable_create_or_update_record,
    {
        "selected_api": "AirtableCLIAPI@3.11.0",
        "action": "create_or_update_record",
        "type": "write",
        "action_id": "core:3112980",
    },
)


def airtable_create_table(
    world: WorldState,
    baseId: str,
    tableName: str,
    tableDescription: str | None = None,
    primaryFieldName: str | None = None,
    primaryFieldType: str | None = None,
) -> str:
    """Tool for Create Table."""
    app_state = world.airtable
    params = {
        "baseId": baseId,
        "tableName": tableName,
        "tableDescription": tableDescription,
        "primaryFieldName": primaryFieldName,
        "primaryFieldType": primaryFieldType,
    }
    params = {k: v for k, v in params.items() if v is not None and v != ""}
    results: List[Dict[str, Any]] = []
    record = app_state.record_action("create_table", params)
    results = [record.to_result_dict()]
    template = {
        "success": True,
        "invocation_id": "d247b562-0405-42c6-a066-90fec4cb92bd",
        "response_uuid": "d247b562-0405-42c6-a066-90fec4cb92bd",
        "status": "success",
        "results": [
            {
                "id": "tblNewTable123",
                "name": "My New Table",
                "description": "A table for storing data",
                "fields": '[{"id":"fldPrimary123","name":"Name","type":"singleLineText"}]',
                "views": '[{"id":"viwGrid123","name":"Grid view","type":"grid"}]',
                "primaryFieldId": "fldPrimary123",
                "baseId": "sample_baseId",
                "created_at": "2024-12-24T00:00:00.000Z",
            }
        ],
    }
    response = _build_response(template, results, params)
    return json.dumps(response)


register_metadata(
    airtable_create_table,
    {
        "selected_api": "AirtableCLIAPI@3.11.0",
        "action": "create_table",
        "type": "write",
        "action_id": "core:3112983",
    },
)


def airtable_deleteRecord(
    world: WorldState,
    applicationId: str,
    tableName: str,
    rowId: str,
) -> str:
    """Tool for Delete Record."""
    app_state = world.airtable
    params = {
        "applicationId": applicationId,
        "tableName": tableName,
        "rowId": rowId,
    }
    params = {k: v for k, v in params.items() if v is not None and v != ""}
    results: List[Dict[str, Any]] = []
    record = app_state.record_action("deleteRecord", params)
    results = [record.to_result_dict()]
    template = {
        "success": True,
        "invocation_id": "fdaf31db-5159-471e-a6c8-93e10f15d646",
        "response_uuid": "fdaf31db-5159-471e-a6c8-93e10f15d646",
        "status": "success",
        "results": [{"id": "sample_rowId", "deleted": True}],
    }
    response = _build_response(template, results, params)
    return json.dumps(response)


register_metadata(
    airtable_deleteRecord,
    {
        "selected_api": "AirtableCLIAPI@3.11.0",
        "action": "deleteRecord",
        "type": "write",
        "action_id": "core:3112981",
    },
)


def airtable_findManyRecords(
    world: WorldState,
    applicationId: str,
    tableName: str,
    searchByField: str | None = None,
    searchByValue: str | None = None,
    isExactMatch: bool | None = None,
    searchCriteria: str | None = None,
    viewName: str | None = None,
    includeFile: bool | None = None,
    maxRecords: int | None = None,
) -> str:
    """Find Airtable records (Zapier "Find or Create Record(s)").

    Searches the base's tables by ``searchByField``/``searchByValue`` (exact
    unless ``isExactMatch`` is false, which matches substrings). Returns every
    match up to ``maxRecords``. When nothing matches the response has
    ``found: false`` and no records; use ``airtable_create_record`` to create.
    """
    app_state = world.airtable
    params = {
        "applicationId": applicationId,
        "tableName": tableName,
        "searchByField": searchByField,
        "searchByValue": searchByValue,
        "isExactMatch": isExactMatch,
        "searchCriteria": searchCriteria,
        "viewName": viewName,
        "includeFile": includeFile,
        "maxRecords": maxRecords,
    }
    params = {k: v for k, v in params.items() if v is not None and v != ""}
    results = _airtable_search(
        app_state,
        "findManyRecords",
        applicationId,
        tableName,
        searchByField,
        searchByValue,
        isExactMatch,
        searchCriteria,
        maxRecords,
    )
    return json.dumps(_airtable_search_response(results, params))


def _airtable_search_response(
    results: List[Dict[str, Any]], params: Dict[str, Any]
) -> Dict[str, Any]:
    response = _build_response(None, results, params)
    response["found"] = bool(results)
    return response


def _airtable_search(
    app_state: Any,
    action_key: str,
    application_id: str | None,
    table_name: str | None,
    search_field: str | None,
    search_value: str | None,
    exact_match: bool | None,
    search_criteria: str | None,
    max_records: int | None,
) -> List[Dict[str, Any]]:
    """Search real base tables, then task-seeded search records, by field value."""
    hits = _find_records_in_bases(
        app_state.bases,
        application_id,
        table_name,
        search_field,
        search_value,
        exact_match,
        search_criteria,
        max_records,
    )
    if hits:
        return hits
    matches: List[Dict[str, Any]] = []
    # Seeded search records are the task's dataset for this table; a mismatched
    # applicationId/tableName spelling should not hide them, but the searched
    # field value must match.
    for record in app_state.actions.get(action_key, []):
        seeded = record.params
        if search_field and search_value is not None:
            fields = seeded.get("fields") or {}
            if search_field in fields:
                actual = fields[search_field]
            elif values_match(seeded.get("searchField", seeded.get("searchByField")), search_field):
                actual = seeded.get("searchValue", seeded.get("searchByValue"))
            else:
                continue
            if exact_match is False:
                if actual is None or str(search_value).strip().lower() not in str(actual).lower():
                    continue
            elif not values_match(actual, search_value):
                continue
        matches.append(record.to_result_dict())
        if max_records and len(matches) >= max_records:
            break
    return matches


def _find_records_in_bases(
    bases: List[Dict[str, Any]],
    application_id: str | None,
    table_name: str | None,
    search_field: str | None,
    search_value: str | None,
    exact_match: bool | None,
    search_criteria: str | None,
    max_records: int | None,
) -> List[Dict[str, Any]]:
    for base in bases:
        if (
            application_id
            and base.get("id") != application_id
            and base.get("name") != application_id
        ):
            continue
        for table in base.get("tables", []):
            if table_name and table.get("id") != table_name and table.get("name") != table_name:
                continue
            records = table.get("records", [])
            hits: List[Dict[str, Any]] = []
            for rec in records:
                fields = rec.get("fields", {})
                if search_field and search_value is not None:
                    actual = fields.get(search_field)
                    if exact_match is False:
                        if actual is None or str(search_value).lower() not in str(actual).lower():
                            continue
                    else:
                        if not values_match(actual, search_value):
                            continue
                hits.append(
                    {
                        "id": rec.get("id"),
                        "createdTime": rec.get("createdTime", "2024-01-01T00:00:00.000Z"),
                        "fields": fields,
                        "_zap_data_was_found": "true",
                    }
                )
                if max_records and len(hits) >= max_records:
                    break
            if hits:
                return hits
    return []


register_metadata(
    airtable_findManyRecords,
    {
        "selected_api": "AirtableCLIAPI@3.11.0",
        "action": "findManyRecords",
        "type": "search_or_write",
        "action_id": "core:3112967",
    },
)


def airtable_findRecord(
    world: WorldState,
    applicationId: str,
    tableName: str,
    searchByField: str | None = None,
    searchByValue: str | None = None,
    isExactMatch: bool | None = None,
    searchCriteria: str | None = None,
    viewName: str | None = None,
) -> str:
    """Find one Airtable record (Zapier "Find or Create Record").

    Searches the base's tables by ``searchByField``/``searchByValue`` (exact
    unless ``isExactMatch`` is false). When nothing matches the response has
    ``found: false`` and no record; use ``airtable_create_record`` to create.
    """
    app_state = world.airtable
    params = {
        "applicationId": applicationId,
        "tableName": tableName,
        "searchByField": searchByField,
        "searchByValue": searchByValue,
        "isExactMatch": isExactMatch,
        "searchCriteria": searchCriteria,
        "viewName": viewName,
    }
    params = {k: v for k, v in params.items() if v is not None and v != ""}
    results = _airtable_search(
        app_state,
        "findRecord",
        applicationId,
        tableName,
        searchByField,
        searchByValue,
        isExactMatch,
        searchCriteria,
        1,
    )
    return json.dumps(_airtable_search_response(results, params))


register_metadata(
    airtable_findRecord,
    {
        "selected_api": "AirtableCLIAPI@3.11.0",
        "action": "findRecord",
        "type": "search_or_write",
        "action_id": "core:3112966",
    },
)


def airtable_findRecordById(
    world: WorldState,
    applicationId: str,
    tableName: str,
    recordId: str,
) -> str:
    """Tool for Find Record by ID."""
    app_state = world.airtable
    params = {
        "applicationId": applicationId,
        "tableName": tableName,
        "recordId": recordId,
    }
    params = {k: v for k, v in params.items() if v is not None and v != ""}
    results: List[Dict[str, Any]] = []
    records = find_records(app_state, "findRecordById", params)
    results = [record.to_result_dict() for record in records]
    template = {
        "success": True,
        "invocation_id": "b4454c3a-56fb-46a4-80ec-dccef7fb7494",
        "response_uuid": "b4454c3a-56fb-46a4-80ec-dccef7fb7494",
        "status": "success",
        "results": [],
    }
    response = _build_response(template, results, params)
    return json.dumps(response)


register_metadata(
    airtable_findRecordById,
    {
        "selected_api": "AirtableCLIAPI@3.11.0",
        "action": "findRecordById",
        "type": "search",
        "action_id": "core:3112970",
    },
)


def airtable_findTable(
    world: WorldState,
    applicationId: str,
    keyword: str,
    searchField: str | None = None,
) -> str:
    """Tool for Find Table."""
    app_state = world.airtable
    params = {
        "applicationId": applicationId,
        "keyword": keyword,
        "searchField": searchField,
    }
    params = {k: v for k, v in params.items() if v is not None and v != ""}
    results: List[Dict[str, Any]] = []
    records = find_records(app_state, "findTable", params)
    results = [record.to_result_dict() for record in records]
    template = {
        "success": True,
        "invocation_id": "053074b5-49a2-4930-a223-497c68fa33f6",
        "response_uuid": "053074b5-49a2-4930-a223-497c68fa33f6",
        "status": "success",
        "results": [],
    }
    response = _build_response(template, results, params)
    return json.dumps(response)


register_metadata(
    airtable_findTable,
    {
        "selected_api": "AirtableCLIAPI@3.11.0",
        "action": "findTable",
        "type": "search",
        "action_id": "core:3112974",
    },
)


def airtable_findTableById(
    world: WorldState,
    applicationId: str,
    tableId: str,
) -> str:
    """Tool for Find Table by ID."""
    app_state = world.airtable
    params = {
        "applicationId": applicationId,
        "tableId": tableId,
    }
    params = {k: v for k, v in params.items() if v is not None and v != ""}
    results: List[Dict[str, Any]] = []
    records = find_records(app_state, "findTableById", params)
    results = [record.to_result_dict() for record in records]
    template = {
        "success": True,
        "invocation_id": "3490201f-c14f-475a-99fb-7a3a42a05015",
        "response_uuid": "3490201f-c14f-475a-99fb-7a3a42a05015",
        "status": "success",
        "results": [],
    }
    response = _build_response(template, results, params)
    return json.dumps(response)


register_metadata(
    airtable_findTableById,
    {
        "selected_api": "AirtableCLIAPI@3.11.0",
        "action": "findTableById",
        "type": "search",
        "action_id": "core:3112971",
    },
)


def airtable_find_base(
    world: WorldState,
    keyword: str,
) -> str:
    """Tool for Find Base."""
    app_state = world.airtable
    params = {
        "keyword": keyword,
    }
    params = {k: v for k, v in params.items() if v is not None and v != ""}
    results: List[Dict[str, Any]] = []
    records = find_records(app_state, "find_base", params)
    results = [record.to_result_dict() for record in records]
    template = {
        "success": True,
        "invocation_id": "f9c0970f-410d-4b44-80e5-f07605c859d6",
        "response_uuid": "f9c0970f-410d-4b44-80e5-f07605c859d6",
        "status": "success",
        "results": [],
    }
    response = _build_response(template, results, params)
    return json.dumps(response)


register_metadata(
    airtable_find_base,
    {
        "selected_api": "AirtableCLIAPI@3.11.0",
        "action": "find_base",
        "type": "search",
        "action_id": "core:3112972",
    },
)


def airtable_find_base_by_id(
    world: WorldState,
    baseId: str,
) -> str:
    """Tool for Find Base by ID."""
    app_state = world.airtable
    params = {
        "baseId": baseId,
    }
    params = {k: v for k, v in params.items() if v is not None and v != ""}
    results: List[Dict[str, Any]] = []
    records = find_records(app_state, "find_base_by_id", params)
    results = [record.to_result_dict() for record in records]
    template = {
        "success": True,
        "invocation_id": "5a68da0d-cb47-4432-b8b2-004874c4ab2d",
        "response_uuid": "5a68da0d-cb47-4432-b8b2-004874c4ab2d",
        "status": "success",
        "results": [],
    }
    response = _build_response(template, results, params)
    return json.dumps(response)


register_metadata(
    airtable_find_base_by_id,
    {
        "selected_api": "AirtableCLIAPI@3.11.0",
        "action": "find_base_by_id",
        "type": "search",
        "action_id": "core:3112973",
    },
)


def airtable_get_all_records(
    world: WorldState,
    applicationId: str,
    tableId: str,
) -> str:
    """Tool for Get All Records."""
    app_state = world.airtable
    params = {
        "applicationId": applicationId,
        "tableId": tableId,
    }
    params = {k: v for k, v in params.items() if v is not None and v != ""}
    results: List[Dict[str, Any]] = []
    records = find_records(app_state, "get_all_records", params)
    results = [record.to_result_dict() for record in records]
    template = {
        "success": True,
        "invocation_id": "4288a13a-f996-4aee-87d7-63a3534346d8",
        "response_uuid": "4288a13a-f996-4aee-87d7-63a3534346d8",
        "status": "success",
        "results": [],
    }
    response = _build_response(template, results, params)
    return json.dumps(response)


register_metadata(
    airtable_get_all_records,
    {
        "selected_api": "AirtableCLIAPI@3.11.0",
        "action": "get_all_records",
        "type": "search",
        "action_id": "core:3112976",
    },
)


def airtable_get_base_schema(
    world: WorldState,
    baseId: str,
) -> str:
    """Tool for Get Base Schema."""
    app_state = world.airtable
    params = {
        "baseId": baseId,
    }
    params = {k: v for k, v in params.items() if v is not None and v != ""}
    results: List[Dict[str, Any]] = []
    records = find_records(app_state, "get_base_schema", params)
    results = [record.to_result_dict() for record in records]
    template = {
        "success": True,
        "invocation_id": "c0e252fd-daf9-40da-8301-82972542518c",
        "response_uuid": "c0e252fd-daf9-40da-8301-82972542518c",
        "status": "success",
        "results": [],
    }
    response = _build_response(template, results, params)
    return json.dumps(response)


register_metadata(
    airtable_get_base_schema,
    {
        "selected_api": "AirtableCLIAPI@3.11.0",
        "action": "get_base_schema",
        "type": "search",
        "action_id": "core:3112975",
    },
)


def airtable_newRecord(
    world: WorldState,
    applicationId: str,
    tableName: str,
    viewName: str | None = None,
    includeFile: bool | None = None,
) -> str:
    """Tool for New Record."""
    app_state = world.airtable
    params = {
        "applicationId": applicationId,
        "tableName": tableName,
        "viewName": viewName,
        "includeFile": includeFile,
    }
    params = {k: v for k, v in params.items() if v is not None and v != ""}
    results: List[Dict[str, Any]] = []
    records = find_records(app_state, "newRecord", params)
    results = [record.to_result_dict() for record in records]
    template = None
    response = _build_response(template, results, params)
    return json.dumps(response)


register_metadata(
    airtable_newRecord,
    {
        "selected_api": "AirtableCLIAPI@3.11.0",
        "action": "newRecord",
        "type": "read",
        "action_id": "core:3112960",
    },
)


def airtable_table(
    world: WorldState,
    base_id: str,
    table_id: str,
    view_id: str | None = None,
    max_records: int | None = None,
    filter_by_formula: str | None = None,
) -> str:
    """Tool for New Table in Base."""
    app_state = world.airtable
    params = {
        "base_id": base_id,
        "table_id": table_id,
        "view_id": view_id,
        "max_records": max_records,
        "filter_by_formula": filter_by_formula,
    }
    params = {k: v for k, v in params.items() if v is not None and v != ""}
    results: List[Dict[str, Any]] = []
    records = find_records(app_state, "table", params)
    results = [record.to_result_dict() for record in records]
    template = None
    response = _build_response(template, results, params)
    return json.dumps(response)


register_metadata(
    airtable_table,
    {
        "selected_api": "AirtableCLIAPI@3.11.0",
        "action": "table",
        "type": "read",
        "action_id": "core:3112959",
    },
)


def airtable_tableFields(
    world: WorldState,
    base_id: str,
    table_id: str,
    include_field_types: bool | None = None,
    include_options: bool | None = None,
) -> str:
    """Tool for New Filtered Field in Table."""
    app_state = world.airtable
    params = {
        "base_id": base_id,
        "table_id": table_id,
        "include_field_types": include_field_types,
        "include_options": include_options,
    }
    params = {k: v for k, v in params.items() if v is not None and v != ""}
    results: List[Dict[str, Any]] = []
    records = find_records(app_state, "tableFields", params)
    results = [record.to_result_dict() for record in records]
    template = None
    response = _build_response(template, results, params)
    return json.dumps(response)


register_metadata(
    airtable_tableFields,
    {
        "selected_api": "AirtableCLIAPI@3.11.0",
        "action": "tableFields",
        "type": "read",
        "action_id": "core:3112961",
    },
)


def airtable_tableFieldsFiltered(
    world: WorldState,
    base_id: str,
    table_id: str,
    field_types: str | None = None,
    include_hidden: bool | None = None,
) -> str:
    """Tool for New Filtered Field in Table."""
    app_state = world.airtable
    params = {
        "base_id": base_id,
        "table_id": table_id,
        "field_types": field_types,
        "include_hidden": include_hidden,
    }
    params = {k: v for k, v in params.items() if v is not None and v != ""}
    results: List[Dict[str, Any]] = []
    records = find_records(app_state, "tableFieldsFiltered", params)
    results = [record.to_result_dict() for record in records]
    template = None
    response = _build_response(template, results, params)
    return json.dumps(response)


register_metadata(
    airtable_tableFieldsFiltered,
    {
        "selected_api": "AirtableCLIAPI@3.11.0",
        "action": "tableFieldsFiltered",
        "type": "read",
        "action_id": "core:3112964",
    },
)


def _airtable_update_scope(entries: list[dict], selector: str) -> dict | None:
    by_id = [entry for entry in entries if entry.get("id") == selector]
    matches = by_id or [entry for entry in entries if entry.get("name") == selector]
    return matches[0] if len(matches) == 1 else None


def airtable_updateRecord(
    world: WorldState,
    applicationId: str,
    tableName: str,
    rowId: str,
    fields_json: str | None = None,
) -> str:
    """Tool for Update Record.

    Args:
        fields_json: JSON object string of field values to set on the record (e.g. '{"Status": "Approved"}').
    """
    try:
        fields = json.loads(fields_json) if fields_json is not None else None
        json.dumps(fields, allow_nan=False)
    except (TypeError, ValueError):
        fields = None
    if not isinstance(fields, dict) or not fields:
        return json.dumps({"success": False, "error": "Provide fields_json as a nonempty JSON object."})

    app_state = world.airtable
    base = _airtable_update_scope(app_state.bases, applicationId)
    if base is None:
        return json.dumps({"success": False, "error": "Base is missing or ambiguous."})
    table = _airtable_update_scope(base.get("tables", []), tableName)
    if table is None:
        return json.dumps({"success": False, "error": "Table is missing or ambiguous in the selected base."})
    matches = [row for row in table.get("records", []) if row.get("id") == rowId]
    if len(matches) != 1:
        return json.dumps({"success": False, "error": "Record is missing or ambiguous in the selected table."})

    (target,) = matches
    target.setdefault("fields", {}).update(fields)
    action = app_state.record_action("updateRecord", {
        "applicationId": applicationId,
        "tableName": tableName,
        "rowId": rowId,
        "fields": fields,
    })
    return json.dumps({
        "success": True,
        "results": [action.to_result_dict()],
        "count": 1,
        "record": {
            "base_id": base.get("id"),
            "table_id": table.get("id"),
            "table_name": table.get("name"),
            "id": target["id"],
            "fields": target["fields"],
        },
    })


register_metadata(
    airtable_updateRecord,
    {
        "selected_api": "AirtableCLIAPI@3.11.0",
        "action": "updateRecord",
        "type": "write",
        "action_id": "core:3112978",
    },
)


def airtable_update_multiple_records(
    world: WorldState,
    applicationId: str,
    tableName: str,
    recordCount: int,
) -> str:
    """Tool for Update Multiple Records."""
    app_state = world.airtable
    params = {
        "applicationId": applicationId,
        "tableName": tableName,
        "recordCount": recordCount,
    }
    params = {k: v for k, v in params.items() if v is not None and v != ""}
    results: List[Dict[str, Any]] = []
    record = app_state.record_action("update_multiple_records", params)
    results = [record.to_result_dict()]
    template = {
        "success": True,
        "invocation_id": "e9f33a79-a8b5-45a0-8a46-9881969db039",
        "response_uuid": "e9f33a79-a8b5-45a0-8a46-9881969db039",
        "status": "success",
        "results": [
            {
                "id": "recABC123def456",
                "createdTime": "2024-01-15T10:30:00.000Z",
                "fields": {
                    "Name": "Updated Record 1",
                    "Status": "In Progress",
                    "Priority": "High",
                    "Last Modified": "2024-12-24T10:30:00.000Z",
                },
                "records": '[{"id":"recABC123def456","createdTime":"2024-01-15T10:30:00.000Z","fields":{"Name":"Updated Record 1","Status":"In Progress","Priority":"High"}}]',
            }
        ],
    }
    response = _build_response(template, results, params)
    return json.dumps(response)


register_metadata(
    airtable_update_multiple_records,
    {
        "selected_api": "AirtableCLIAPI@3.11.0",
        "action": "update_multiple_records",
        "type": "write",
        "action_id": "core:3112985",
    },
)


def airtable_updated_record(
    world: WorldState,
    applicationId: str,
    tableName: str,
    filterByField: str,
    helptext: str | None = None,
    viewName: str | None = None,
    includeFile: bool | None = None,
) -> str:
    """Tool for New or Updated Record."""
    app_state = world.airtable
    params = {
        "helptext": helptext,
        "applicationId": applicationId,
        "tableName": tableName,
        "filterByField": filterByField,
        "viewName": viewName,
        "includeFile": includeFile,
    }
    params = {k: v for k, v in params.items() if v is not None and v != ""}
    results: List[Dict[str, Any]] = []
    records = find_records(app_state, "updated_record", params)
    results = [record.to_result_dict() for record in records]
    template = None
    response = _build_response(template, results, params)
    return json.dumps(response)


register_metadata(
    airtable_updated_record,
    {
        "selected_api": "AirtableCLIAPI@3.11.0",
        "action": "updated_record",
        "type": "read",
        "action_id": "core:3112963",
    },
)


def airtable_upsertFieldsFiltered(
    world: WorldState,
    base_id: str,
    table_id: str,
    filter_by_formula: str | None = None,
    fields: str | None = None,
    max_records: int | None = None,
) -> str:
    """Tool for New Filtered Field in Table."""
    app_state = world.airtable
    params = {
        "base_id": base_id,
        "table_id": table_id,
        "filter_by_formula": filter_by_formula,
        "fields": fields,
        "max_records": max_records,
    }
    params = {k: v for k, v in params.items() if v is not None and v != ""}
    results: List[Dict[str, Any]] = []
    records = find_records(app_state, "upsertFieldsFiltered", params)
    results = [record.to_result_dict() for record in records]
    template = None
    response = _build_response(template, results, params)
    return json.dumps(response)


register_metadata(
    airtable_upsertFieldsFiltered,
    {
        "selected_api": "AirtableCLIAPI@3.11.0",
        "action": "upsertFieldsFiltered",
        "type": "read",
        "action_id": "core:3112965",
    },
)


def airtable_view(
    world: WorldState,
    base_id: str,
    table_id: str,
    view_id: str,
    max_records: int | None = None,
    page_size: int | None = None,
) -> str:
    """Tool for New View in Table."""
    app_state = world.airtable
    params = {
        "base_id": base_id,
        "table_id": table_id,
        "view_id": view_id,
        "max_records": max_records,
        "page_size": page_size,
    }
    params = {k: v for k, v in params.items() if v is not None and v != ""}
    results: List[Dict[str, Any]] = []
    records = find_records(app_state, "view", params)
    results = [record.to_result_dict() for record in records]
    template = None
    response = _build_response(template, results, params)
    return json.dumps(response)


register_metadata(
    airtable_view,
    {
        "selected_api": "AirtableCLIAPI@3.11.0",
        "action": "view",
        "type": "read",
        "action_id": "core:3112962",
    },
)
