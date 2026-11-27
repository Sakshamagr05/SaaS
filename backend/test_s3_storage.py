
import urllib.request
import urllib.error

from src.services.storage.s3_storage import S3Storage

storage = S3Storage()

storage_key = "test-uploads/test-file.txt"
content_type = "text/plain"

try:
    # 1. Generate presigned URL
    upload_url = storage.generate_upload_url(
        storage_key=storage_key,
        content_type=content_type
    )
    print("1. Upload URL generated successfully")
    print("Generated URL host:", upload_url.split("/")[2])

    # 2. Upload file
    file_content = b"Hello from ProcureWise S3!"

    request = urllib.request.Request(
        upload_url,
        data=file_content,
        headers={"Content-Type": content_type},
        method="PUT"
    )

    with urllib.request.urlopen(request) as response:
        print("2. Upload status:", response.status)

    # 3. Verify file exists
    if storage.file_exists(storage_key):
        print("3. File exists in S3")

    # 4. Delete only after successful upload
    storage.delete_file(storage_key)
    print("4. Test file deleted")

except urllib.error.HTTPError as error:
    print("Upload failed!")
    print("HTTP status:", error.code)
    print("Redirect location:", error.headers.get("Location"))
    print("Response:", error.read().decode())

except Exception as error:
    print("Error:", error)
