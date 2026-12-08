
from fastapi import APIRouter, Depends, HTTPException , Query
from sqlmodel import Session

from src.database import get_session
from src.dependencies import get_account_or_404
from src.schemas.file_upload import (
    FileUploadRequest,
    FileUploadResponse,
    FileUploadCompleteResponse,
)
from src.services.storage.upload_service import (
    create_upload_request,
    complete_upload,
)
from src.services.imports.file_import_service import (
    parse_uploaded_file,
    get_uploaded_file_sheets,
)

from src.schemas.import_mapping import ManualColumnMappingRequest
from src.schemas.import_preview import PurchaseOrderImportPreviewResponse

from src.services.imports.mapping_engine import (
    validate_column_mapping,
)

from src.services.imports.preview_service import (
    generate_purchase_order_preview,
)

from datetime import datetime, timezone

from sqlalchemy.exc import IntegrityError

from src.schemas.import_preview import (
    PurchaseOrderImportResponse,
)

from src.services.imports.import_service import (
    import_purchase_orders,
)

from src.services.imports.history_service import (
    create_import_batch,
    complete_import_batch,
    save_import_errors,
)

router = APIRouter(
    prefix="/accounts/{account_id}/files",
    tags=["File Uploads"],
)


@router.post(
    "/upload-url",
    response_model=FileUploadResponse,
    status_code=201,
)
def generate_file_upload_url(
    account_id: int,
    data: FileUploadRequest,
    session: Session = Depends(get_session),
):
    # 1. Validate account
    get_account_or_404(account_id, session)

    # 2. Generate upload URL and save metadata
    return create_upload_request(
        session=session,
        account_id=account_id,
        filename=data.filename,
        content_type=data.content_type,
    )


@router.post(
    "/{file_id}/complete",
    response_model=FileUploadCompleteResponse,
)
def complete_file_upload(
    account_id: int,
    file_id: int,
    session: Session = Depends(get_session),
):
    # 1. Validate account
    get_account_or_404(account_id, session)

    # 2. Verify S3 upload and update database
    uploaded_file = complete_upload(
        session=session,
        account_id=account_id,
        file_id=file_id,
    )

    # 3. Return response
    return {
        "file_id": uploaded_file.id,
        "filename": uploaded_file.filename,
        "storage_key": uploaded_file.storage_key,
        "content_type": uploaded_file.content_type,
        "file_size": uploaded_file.file_size,
        "status": "completed",
    }



@router.post("/{file_id}/parse")
def parse_file_endpoint(
    account_id: int,
    file_id: int,
    sheet_name: str | None = Query(
        default=None,
        description="Excel sheet name to parse. Defaults to the first sheet.",
    ),
    session: Session = Depends(get_session),
):
    # 1. Validate account
    get_account_or_404(account_id, session)

    # 2. Parse selected sheet
    return parse_uploaded_file(
        session=session,
        account_id=account_id,
        file_id=file_id,
        sheet_name=sheet_name if sheet_name is not None else 0,
    )



@router.get("/{file_id}/sheets")
def get_file_sheets(
    account_id: int,
    file_id: int,
    session: Session = Depends(get_session),
):
    # 1. Validate account
    get_account_or_404(account_id, session)

    # 2. Retrieve available Excel sheets
    return get_uploaded_file_sheets(
        session=session,
        account_id=account_id,
        file_id=file_id,
    )


@router.post(
    "/{file_id}/purchase-orders/preview",
    response_model=PurchaseOrderImportPreviewResponse,
)
def preview_purchase_order_import(
    account_id: int,
    file_id: int,
    request: ManualColumnMappingRequest,
    sheet_name: str | None = Query(
        default=None,
        description="Excel sheet name. Defaults to the first sheet.",
    ),
    session: Session = Depends(get_session),
):
    # 1. Validate account
    get_account_or_404(account_id, session)

    # 2. Parse uploaded file
    parsed_data = parse_uploaded_file(
        session=session,
        account_id=account_id,
        file_id=file_id,
        sheet_name=sheet_name if sheet_name is not None else 0,
    )

    # 3. Validate mapping against actual uploaded columns
    mapping_result = validate_column_mapping(
        columns=parsed_data["columns"],
        mapping=request.mapping,
    )

    if not mapping_result["is_valid"]:
        raise HTTPException(
            status_code=422,
            detail=mapping_result,
        )

    # 4. Generate purchase order import preview
    return generate_purchase_order_preview(
        session=session,
        account_id=account_id,
        rows=parsed_data["rows"],
        mapping=request.mapping,
    )



@router.post(
    "/{file_id}/purchase-orders/import",
    response_model=PurchaseOrderImportResponse,
)
def import_purchase_orders_from_file(
    account_id: int,
    file_id: int,
    request: ManualColumnMappingRequest,
    sheet_name: str | None = Query(
        default=None,
        description="Excel sheet name. Defaults to the first sheet.",
    ),
    session: Session = Depends(get_session),
):
    # 1. Validate account
    get_account_or_404(account_id, session)

    # 2. Parse uploaded file
    parsed_data = parse_uploaded_file(
        session=session,
        account_id=account_id,
        file_id=file_id,
        sheet_name=sheet_name if sheet_name is not None else 0,
    )

    # 3. Validate column mapping
    mapping_result = validate_column_mapping(
        columns=parsed_data["columns"],
        mapping=request.mapping,
    )

    if not mapping_result["is_valid"]:
        raise HTTPException(
            status_code=422,
            detail=mapping_result,
        )

    # 4. Generate import preview
    preview = generate_purchase_order_preview(
        session=session,
        account_id=account_id,
        rows=parsed_data["rows"],
        mapping=request.mapping,
    )

    accepted_orders = preview["accepted_orders"]
    rejected_orders = preview["rejected_orders"]

    # 5. Create import history batch
    batch = create_import_batch(
        session=session,
        account_id=account_id,
        file_id=file_id,
        total_rows=preview["total_rows"],
        total_orders=preview["total_orders"],
    )

    # 6. Import accepted purchase orders
    created_orders = []

    if accepted_orders:
        try:
            created_orders = import_purchase_orders(
                session=session,
                account_id=account_id,
                accepted_orders=accepted_orders,
            )

        except ValueError as exc:
            session.rollback()

            rejected_orders.append({
                "order_number": None,
                "errors": [{
                    "row_number": None,
                    "errors": [str(exc)],
                }],
            })

            save_import_errors(
                session=session,
                account_id=account_id,
                batch_id=batch.id,
                rejected_orders=rejected_orders,
            )

            complete_import_batch(
                session=session,
                account_id=account_id,
                batch_id=batch.id,
                imported_count=0,
                rejected_count=preview["total_orders"],
                total_rows=preview["total_rows"],
                total_orders=preview["total_orders"],
            )

            raise HTTPException(
                status_code=409,
                detail=str(exc),
            )

        except IntegrityError:
            session.rollback()

            error_message = (
                "A database constraint was violated. "
                "The entire import was rolled back."
            )

            rejected_orders.append({
                "order_number": None,
                "errors": [{
                    "row_number": None,
                    "errors": [error_message],
                }],
            })

            save_import_errors(
                session=session,
                account_id=account_id,
                batch_id=batch.id,
                rejected_orders=rejected_orders,
            )

            complete_import_batch(
                session=session,
                account_id=account_id,
                batch_id=batch.id,
                imported_count=0,
                rejected_count=preview["total_orders"],
                total_rows=preview["total_rows"],
                total_orders=preview["total_orders"],
            )

            raise HTTPException(
                status_code=409,
                detail=error_message,
            )

    # 7. Save rejected-order errors
    save_import_errors(
        session=session,
        account_id=account_id,
        batch_id=batch.id,
        rejected_orders=rejected_orders,
    )

    # 8. Prepare imported-order response
    imported_orders = []

    for order_data, created_order in zip(
        accepted_orders,
        created_orders,
    ):
        first_item = order_data["items"][0]

        imported_orders.append({
            "purchase_order_id": created_order.id,
            "order_number": order_data["order_number"],
            "supplier_id": first_item["supplier_id"],
            "total_items": order_data["total_items"],
            "status": first_item["status"],
        })

    # 9. Calculate import counts
    imported_count = len(created_orders)
    rejected_count = len(rejected_orders)

    # 10. Complete import history
    complete_import_batch(
        session=session,
        account_id=account_id,
        batch_id=batch.id,
        imported_count=imported_count,
        rejected_count=rejected_count,
        total_rows=preview["total_rows"],
        total_orders=preview["total_orders"],
    )

    # 11. Determine response status
    if imported_count > 0 and rejected_count > 0:
        import_status = "partial_success"
        message = "Some purchase orders were imported successfully."

    elif imported_count > 0:
        import_status = "success"
        message = "All valid purchase orders were imported successfully."

    else:
        import_status = "rejected"
        message = (
            "No purchase orders were imported. "
            "All orders were rejected."
        )

    # 12. Return response
    return PurchaseOrderImportResponse(
        status=import_status,
        message=message,
        total_orders=preview["total_orders"],
        imported_count=imported_count,
        rejected_count=rejected_count,
        imported_orders=imported_orders,
        rejected_orders=rejected_orders,
        imported_at=datetime.now(timezone.utc),
    )
