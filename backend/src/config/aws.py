import boto3
from botocore.config import Config

from src.core.secrets import get_s3_secret


# Retrieve S3 credentials from AWS Secrets Manager
s3_secrets = get_s3_secret()

# Create authenticated S3 client
s3_client = boto3.client(
    "s3",
    aws_access_key_id=s3_secrets["AWS_ACCESS_KEY_ID"],
    aws_secret_access_key=s3_secrets["AWS_SECRET_ACCESS_KEY"],
    region_name=s3_secrets["AWS_REGION"],
    config=Config(
        signature_version="s3v4",
        s3={
            "addressing_style": "virtual"
        }
    ),
)

S3_BUCKET_NAME = s3_secrets["AWS_S3_BUCKET_NAME"]
