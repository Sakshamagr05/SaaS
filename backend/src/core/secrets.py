import json
from functools import lru_cache

import boto3


AWS_REGION = "ap-south-1"

DATABASE_SECRET_NAME = "manufacturing/dev/database"
S3_SECRET_NAME = "manufacturing/dev/s3"


@lru_cache(maxsize=1)
def get_secrets_manager_client():
    return boto3.client(
        "secretsmanager",
        region_name=AWS_REGION,
    )


@lru_cache(maxsize=10)
def get_secret(secret_name: str) -> dict:

    client = get_secrets_manager_client()

    response = client.get_secret_value(
        SecretId=secret_name,
    )

    return json.loads(response["SecretString"])


def get_database_secret() -> dict:
    return get_secret(DATABASE_SECRET_NAME)


def get_s3_secret() -> dict:
    return get_secret(S3_SECRET_NAME)
