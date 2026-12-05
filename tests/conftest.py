import boto3
import pytest
from moto import mock_aws

from s3_pipeline.config import Settings
from s3_pipeline.storage import S3Storage

BUCKET = "test-bucket"


@pytest.fixture(autouse=True)
def fake_aws_credentials(monkeypatch):
    # Never let a test reach a real AWS account, even by accident.
    monkeypatch.setenv("AWS_ACCESS_KEY_ID", "testing")
    monkeypatch.setenv("AWS_SECRET_ACCESS_KEY", "testing")
    monkeypatch.setenv("AWS_DEFAULT_REGION", "us-east-1")


@pytest.fixture
def s3():
    with mock_aws():
        client = boto3.client("s3", region_name="us-east-1")
        client.create_bucket(Bucket=BUCKET)
        yield client


@pytest.fixture
def storage(s3):
    return S3Storage(s3, BUCKET)


@pytest.fixture
def settings(tmp_path):
    return Settings(
        bucket=BUCKET,
        staging_prefix="staging/",
        archive_prefix="archive/",
        error_prefix="error/",
        local_storage_dir=str(tmp_path),
    )
