
import requests

file_path = r"D:\SaaS\backend\mixed_import_test.xlsx"

upload_url = "https://procurewise-file-storage-058802514829-ap-south-1-an.s3.ap-south-1.amazonaws.com/accounts/1/uploads/c338bb3c-7e3a-4d21-8a7a-469f15dc7c66.xlsx?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=AKIAQ3MHHFOGTRBFQBA4%2F20261118%2Fap-south-1%2Fs3%2Faws4_request&X-Amz-Date=20261118T194249Z&X-Amz-Expires=900&X-Amz-SignedHeaders=content-type%3Bhost&X-Amz-Signature=98102152aa50bd6557b46f8fea9f5bbe20727c7f338b93ca95bc7c36c958e2dc"

content_type = (
    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
)

with open(file_path, "rb") as file:
    response = requests.put(
        upload_url,
        data=file,
        headers={"Content-Type": content_type}
    )

print("Status:", response.status_code)
print("Upload successful!" if response.status_code == 200 else response.text)
