
import json
import urllib.request

# Change this to your actual Excel file path
file_path = r"D:\SaaS\backend\sample_purchase_orders.xlsx"

account_id = 1

# Step 1: Generate a fresh upload URL
api_url = (
    f"http://127.0.0.1:8000/accounts/{account_id}/files/upload-url"
)

payload = {
    "filename": "sample_purchase_orders.xlsx",
    "content_type": (
        "application/vnd.openxmlformats-officedocument."
        "spreadsheetml.sheet"
    ),
}

request = urllib.request.Request(
    api_url,
    data=json.dumps(payload).encode("utf-8"),
    headers={"Content-Type": "application/json"},
    method="POST",
)

with urllib.request.urlopen(request) as response:
    result = json.loads(response.read().decode())

file_id = result["file_id"]
upload_url = result["upload_url"]

print("1. Upload URL generated")
print("File ID:", file_id)

# Step 2: Upload actual Excel file to S3
with open(file_path, "rb") as file:
    file_content = file.read()

upload_request = urllib.request.Request(
    upload_url,
    data=file_content,
    headers={
        "Content-Type": payload["content_type"]
    },
    method="PUT",
)

with urllib.request.urlopen(upload_request) as response:
    print("2. S3 upload status:", response.status)

# Step 3: Complete upload
complete_url = (
    f"http://127.0.0.1:8000/accounts/"
    f"{account_id}/files/{file_id}/complete"
)

complete_request = urllib.request.Request(
    complete_url,
    method="POST",
)

with urllib.request.urlopen(complete_request) as response:
    completed = json.loads(response.read().decode())

print("3. Upload completed successfully")
print(json.dumps(completed, indent=4))
