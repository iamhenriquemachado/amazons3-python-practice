import json

import boto3
from moto import mock_aws

from s3_pipeline.secret_store import get_json_secret


def test_get_json_secret_returns_parsed_dict():
    with mock_aws():
        client = boto3.client("secretsmanager", region_name="us-east-1")
        client.create_secret(
            Name="s3-pipeline/test/slack-webhook",
            SecretString=json.dumps({"webhook_url": "https://example.invalid/hook"}),
        )

        secret = get_json_secret(client, "s3-pipeline/test/slack-webhook")

    assert secret == {"webhook_url": "https://example.invalid/hook"}
