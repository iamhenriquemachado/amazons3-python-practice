import json


def get_json_secret(client, secret_id: str) -> dict:
    """Return a Secrets Manager secret whose SecretString holds a JSON object.

    `client` is a boto3 "secretsmanager" client. The caller passes it in so tests
    can hand over a mocked one, the same way S3Storage takes its S3 client.
    """
    response = client.get_secret_value(SecretId=secret_id)
    return json.loads(response["SecretString"])
