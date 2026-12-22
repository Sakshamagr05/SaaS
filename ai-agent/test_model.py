from models.approval import MappingApproval

approval = MappingApproval(
    account_id="019b1234-5678-7abc-8def-123456789012",
    import_batch_id="019b1234-5678-7abc-8def-123456789013",
    file_profile={"filename": "orders.xlsx"},
)

print("Approval ID:", approval.id)
print("Account ID:", approval.account_id)
print("Status:", approval.approval_status)