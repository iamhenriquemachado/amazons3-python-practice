import boto3
from moto import mock_aws
from s3_pipeline.storage import S3Storage

@mock_aws
def test_move_removes_original():
    s3 = boto3.client("s3", region_name="us-east-1")
    s3.create_bucket(Bucket="test-bucket")
    s3.put_object(Bucket="test-bucket", Key="uploads/a.csv", Body=b"x")

    storage = S3Storage(s3, "test-bucket")
    storage.move("uploads/a.csv", "processed/a.csv")

    assert list(storage.list_keys("")) == ["processed/a.csv"]