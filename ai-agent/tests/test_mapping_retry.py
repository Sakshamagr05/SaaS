
from unittest.mock import patch

from schemas.mapping import (
    MappingResult,
    EntityMapping,
    FieldMapping,
    SourceColumnRef,
)
from services.profiling_service import FileProfilingService
from services.schema_provider import SchemaProvider
from graph.workflow import mapping_graph


file_profile = FileProfilingService.profile_file(
    "tests/sample_data.csv"
)

target_schema = SchemaProvider.get_procurement_schema()


def create_initial_state():
    return {
        "file_profile": file_profile,
        "target_schema": target_schema,
        "mapping_result": None,
        "validation_errors": [],
        "is_valid": False,
        "quality_report": {},
        "retry_count": 0,
        "max_retries": 2,
        "error": None,
        "status": "started",
    }


def create_valid_mapping():
    return MappingResult(
        entity_mappings=[
            EntityMapping(
                target_entity="purchase_order_item",
                field_mappings=[
                    FieldMapping(
                        source_column=SourceColumnRef(
                            sheet_name=None,
                            column_id="column_0",
                            column_name="Material",
                            column_position=0,
                        ),
                        target_entity="purchase_order_item",
                        target_field="invalid_field",
                        confidence=0.95,
                        reasoning="Initial invalid mapping",
                        status="mapped",
                    )
                ],
            )
        ]
    )


def create_corrected_mapping():
    return MappingResult(
        entity_mappings=[
            EntityMapping(
                target_entity="purchase_order_item",
                field_mappings=[
                    FieldMapping(
                        source_column=SourceColumnRef(
                            sheet_name=None,
                            column_id="column_0",
                            column_name="Material",
                            column_position=0,
                        ),
                        target_entity="purchase_order_item",
                        target_field="material_id",
                        confidence=0.95,
                        reasoning="Corrected mapping",
                        status="mapped",
                        lookup={
                            "lookup_entity": "material",
                            "lookup_field": "material_name",
                            "lookup_return_field": "id",
                        },
                    )
                ],
            )
        ]
    )


def create_invalid_supplier_mapping():
    return MappingResult(
        entity_mappings=[
            EntityMapping(
                target_entity="purchase_order",
                field_mappings=[
                    FieldMapping(
                        source_column=SourceColumnRef(
                            sheet_name=None,
                            column_id="column_0",
                            column_name="Vendor",
                            column_position=0,
                        ),
                        target_entity="purchase_order",
                        target_field="supplier_id",
                        confidence=0.95,
                        reasoning="Vendor lookup",
                        status="mapped",
                        lookup={
                            "lookup_entity": "vendor",
                            "lookup_field": "name",
                            "lookup_return_field": "id",
                        },
                    )
                ],
            )
        ]
    )


def create_valid_supplier_mapping():
    return MappingResult(
        entity_mappings=[
            EntityMapping(
                target_entity="purchase_order",
                field_mappings=[
                    FieldMapping(
                        source_column=SourceColumnRef(
                            sheet_name=None,
                            column_id="column_0",
                            column_name="Vendor",
                            column_position=0,
                        ),
                        target_entity="purchase_order",
                        target_field="supplier_id",
                        confidence=0.98,
                        reasoning="Correct supplier lookup",
                        status="mapped",
                        lookup={
                            "lookup_entity": "supplier",
                            "lookup_field": "supplier_name",
                            "lookup_return_field": "id",
                        },
                    )
                ],
            )
        ]
    )

# Test 1: First attempt succeeds.
print("\n========== SUCCESS WITHOUT RETRY ==========")

with patch(
    "graph.mapping_node.MappingService.generate_mapping",
    return_value=create_corrected_mapping(),
) as mocked_mapping:

    result = mapping_graph.invoke(create_initial_state())

    assert result["is_valid"] is True
    assert result["retry_count"] == 0
    assert mocked_mapping.call_count == 1

print("Initial mapping successful: PASSED")
print("No retry required: PASSED")


# Test 2: First attempt fails, second succeeds.
print("\n========== RETRY THEN SUCCESS ==========")

with patch(
    "graph.mapping_node.MappingService.generate_mapping",
    side_effect=[
        create_valid_mapping(),
        create_corrected_mapping(),
    ],
) as mocked_mapping:

    result = mapping_graph.invoke(create_initial_state())

    assert result["is_valid"] is True
    assert result["retry_count"] == 1
    assert mocked_mapping.call_count == 2

print("First validation failed: PASSED")
print("Retry executed: PASSED")
print("Corrected mapping accepted: PASSED")


# Test 3: All attempts fail.
print("\n========== MAXIMUM RETRIES ==========")

with patch(
    "graph.mapping_node.MappingService.generate_mapping",
    return_value=create_valid_mapping(),
) as mocked_mapping:

    result = mapping_graph.invoke(create_initial_state())

    assert result["is_valid"] is False
    assert result["retry_count"] == 2
    assert mocked_mapping.call_count == 3
    assert result["status"] == "validation_failed"

print("Maximum retries respected: PASSED")
print("Workflow stopped after retries: PASSED")

print("\nAll retry workflow tests passed!")


from graph.decision_node import (
    mapping_complete_node,
    human_review_node,
)


def test_quality_decisions():
    complete_state = {
        "quality_report": {"is_complete": True}
    }

    review_state = {
        "quality_report": {"is_complete": False}
    }

    assert mapping_complete_node(complete_state)["status"] == "completed"
    assert human_review_node(review_state)["status"] == "needs_review"

    print("Complete mapping decision: PASSED")
    print("Human review decision: PASSED")



def test_invalid_supplier_lookup_retry():

    print("\n========== SUPPLIER LOOKUP CORRECTION ==========")

    state = create_initial_state()

    # Use a source profile containing the Vendor column.
    state["file_profile"] = {
        "sheet_name": None,
        "columns": [
            {
                "column_id": "column_0",
                "column_name": "Vendor",
                "column_position": 0,
            }
        ],
    }

    with patch(
        "graph.mapping_node.MappingService.generate_mapping",
        side_effect=[
            create_invalid_supplier_mapping(),
            create_valid_supplier_mapping(),
        ],
    ) as mocked_mapping:

        result = mapping_graph.invoke(state)

        # First mapping should fail validation.
        assert result["is_valid"] is True
        assert result["retry_count"] == 1
        assert mocked_mapping.call_count == 2

        # Verify the retry received validation errors.
        retry_errors = mocked_mapping.call_args_list[1].kwargs[
            "validation_errors"
        ]

        assert retry_errors
        assert any(
            "Incorrect lookup entity" in error
            for error in retry_errors
        )

        # Verify the corrected lookup.
        mapping = result["mapping_result"].entity_mappings[0].field_mappings[0]

        assert mapping.lookup.lookup_entity == "supplier"
        assert mapping.lookup.lookup_field == "supplier_name"
        assert mapping.lookup.lookup_return_field == "id"

    print("Invalid supplier lookup rejected: PASSED")
    print("Validation errors passed to retry: PASSED")
    print("Correct supplier lookup accepted: PASSED")

if __name__ == "__main__":
    test_quality_decisions()