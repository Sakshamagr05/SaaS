
from src.config.aws import (
    s3_client,
    S3_BUCKET_NAME
)

from botocore.exceptions import ClientError


try:
    s3_client.head_bucket(
        Bucket=S3_BUCKET_NAME
    )

    print("AWS S3 connection successful!")
    print("Bucket:", S3_BUCKET_NAME)

except ClientError as error:
    print("S3 connection failed:")
    print(error.response["Error"])
