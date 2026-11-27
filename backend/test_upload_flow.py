
import json
import urllib.request

# 1. Request an upload URL from FastAPI
api_url = "http://127.0.0.1:8000/accounts/1/files/upload-url"

payload = {
    "filename": "test_import.csv",
    "content_type": "text/csv"
}

request = urllib.request.Request(
    api_url,
    data=json.dumps(payload).encode("utf-8"),
    headers={"Content-Type": "application/json"},
    method="POST"
)

with urllib.request.urlopen(request) as response:
    result = json.loads(response.read().decode())

print("1. Upload URL generated")
print("File ID:", result["file_id"])

# 2. Prepare actual CSV content
csv_content = (
    "supplier_name,material_name,quantity\n"
    "ABC Suppliers,Steel,100\n"
    "XYZ Suppliers,Copper,200\n"
).encode("utf-8")

# 3. Upload directly to S3
upload_request = urllib.request.Request(
    result["upload_url"],
    data=csv_content,
    headers={"Content-Type": "text/csv"},
    method="PUT"
)

with urllib.request.urlopen(upload_request) as response:
    print("2. S3 upload status:", response.status)

print("3. File uploaded successfully!")
print("Storage key:", result["storage_key"])
