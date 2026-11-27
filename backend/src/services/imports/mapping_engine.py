
import re

from src.services.imports.mapping_config import (
    PURCHASE_ORDER_MAPPING,
    REQUIRED_PURCHASE_ORDER_FIELDS,
    REQUIRED_PURCHASE_ORDER_ITEM_FIELDS,
)


def normalize_column_name(name: str) -> str:
    """
    Normalize column names so that variations like
    'PO Number', 'po_number', and 'PO-Number'
    can be compared consistently.
    """
    name = str(name).strip().lower()

    # Replace punctuation and spaces with underscores
    name = re.sub(r"[^a-z0-9]+", "_", name)

    # Remove leading and trailing underscores
    return name.strip("_")



def suggest_column_mapping(columns: list[str]) -> dict:
    """
    Suggest canonical field mappings and provide
    confidence scores for each match.
    """

    alias_lookup = {}

    for canonical_field, aliases in PURCHASE_ORDER_MAPPING.items():
        for alias in aliases:
            normalized_alias = normalize_column_name(alias)

            alias_lookup[normalized_alias] = {
                "field": canonical_field,
                "alias": alias,
            }

    suggested_mapping = {}
    mapping_details = {}
    unmatched_columns = []
    ambiguous_columns = []

    for column in columns:
        normalized_column = normalize_column_name(column)

        match = alias_lookup.get(normalized_column)

        if match is None:
            unmatched_columns.append(column)
            continue

        canonical_field = match["field"]

        if canonical_field in suggested_mapping.values():
            ambiguous_columns.append(column)
            continue

        # Calculate confidence
        if str(column).strip().lower() == match["alias"].strip().lower():
            confidence = 1.0
            match_type = "exact"
        else:
            confidence = 0.95
            match_type = "normalized"

        suggested_mapping[column] = canonical_field

        mapping_details[column] = {
            "field": canonical_field,
            "matched_alias": match["alias"],
            "confidence": confidence,
            "match_type": match_type,
        }

    mapped_fields = set(suggested_mapping.values())

    required_fields = (
        REQUIRED_PURCHASE_ORDER_FIELDS
        + REQUIRED_PURCHASE_ORDER_ITEM_FIELDS
    )

    missing_required_fields = [
        field
        for field in required_fields
        if field not in mapped_fields
    ]

    return {
        "suggested_mapping": suggested_mapping,
        "mapping_details": mapping_details,
        "unmatched_columns": unmatched_columns,
        "ambiguous_columns": ambiguous_columns,
        "missing_required_fields": missing_required_fields,
        "is_valid": (
            len(missing_required_fields) == 0
            and len(ambiguous_columns) == 0
        ),
    }

def validate_column_mapping(
    columns: list[str],
    mapping: dict[str, str],
) -> dict:
    """
    Validate user-confirmed column mappings.

    mapping format:
    {
        "PO Reference": "order_number",
        "Vendor": "supplier",
        "Qty": "ordered_quantity"
    }
    """

    errors = []

    # All canonical fields supported by our importer
    allowed_fields = set(PURCHASE_ORDER_MAPPING.keys())

    # Check whether uploaded columns exist
    for column in mapping:
        if column not in columns:
            errors.append(
                f"Column '{column}' does not exist in uploaded file."
            )

    # Check whether canonical fields are supported
    for field in mapping.values():
        if field not in allowed_fields:
            errors.append(
                f"'{field}' is not a supported mapping field."
            )

    # Check duplicate canonical field mappings
    mapped_fields = list(mapping.values())

    duplicate_fields = {
        field
        for field in mapped_fields
        if mapped_fields.count(field) > 1
    }

    for field in duplicate_fields:
        errors.append(
            f"Multiple columns are mapped to '{field}'."
        )

    # Check required fields
    required_fields = (
        REQUIRED_PURCHASE_ORDER_FIELDS
        + REQUIRED_PURCHASE_ORDER_ITEM_FIELDS
    )

    missing_required_fields = [
        field
        for field in required_fields
        if field not in mapped_fields
    ]

    for field in missing_required_fields:
        errors.append(
            f"Required field '{field}' is missing."
        )

    return {
        "is_valid": len(errors) == 0,
        "mapping": mapping,
        "missing_required_fields": missing_required_fields,
        "errors": errors,
    }
