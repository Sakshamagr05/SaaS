from botocore.exceptions import ClientError

from src.config.aws import s3_client, S3_BUCKET_NAME
from src.services.storage.base import BaseStorage


class S3Storage(BaseStorage):

    def __init__(self):
        self.client = s3_client
        self.bucket_name = S3_BUCKET_NAME

    # Generate temporary upload URL
    def generate_upload_url(
        self,
        storage_key: str,
        content_type: str,
        expires_in: int = 900
    ) -> str:

        return self.client.generate_presigned_url(
            ClientMethod="put_object",
            Params={
                "Bucket": self.bucket_name,
                "Key": storage_key,
                "ContentType": content_type
            },
            ExpiresIn=expires_in
        )

    # Generate temporary download URL
    def generate_download_url(
        self,
        storage_key: str,
        expires_in: int = 900
    ) -> str:

        return self.client.generate_presigned_url(
            ClientMethod="get_object",
            Params={
                "Bucket": self.bucket_name,
                "Key": storage_key
            },
            ExpiresIn=expires_in
        )

    # Delete file from S3
    def delete_file(
        self,
        storage_key: str
    ) -> None:

        self.client.delete_object(
            Bucket=self.bucket_name,
            Key=storage_key
        )

    # Check whether file exists
    def file_exists(
        self,
        storage_key: str
    ) -> bool:

        try:
            self.client.head_object(
                Bucket=self.bucket_name,
                Key=storage_key
            )

            return True

        except ClientError as error:

            error_code = error.response["Error"]["Code"]

            if error_code in ("404", "NoSuchKey", "NotFound"):
                return False

            raise

    def get_file_metadata(self, storage_key: str):
        try:
            response = self.client.head_object(
                Bucket=self.bucket_name,
                Key=storage_key,
            )

            return {
                "file_size": response["ContentLength"],
                "content_type": response.get("ContentType"),
                "last_modified": response.get("LastModified"),
                "etag": response.get("ETag"),
            }

        except ClientError as error:
            error_code = error.response["Error"]["Code"]

            if error_code in ("404", "NoSuchKey", "NotFound"):
                return None

            raise

    def download_file(self, storage_key: str, destination_path: str) -> None:
        self.client.download_file(
            self.bucket_name,
            storage_key,
            destination_path,
        )
