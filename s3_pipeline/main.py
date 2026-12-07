import logging
import boto3
from dotenv import load_dotenv

from s3_pipeline.config import load_settings
from s3_pipeline.notifier import SlackNotifier
from s3_pipeline.secret_store import get_json_secret
from s3_pipeline.storage import S3Storage
from s3_pipeline.pipeline import run
from s3_pipeline.processing import process_file

def main() -> None:
    load_dotenv()
    logging.basicConfig(level=logging.INFO)
    settings = load_settings()
    storage = S3Storage(boto3.client("s3"), settings.bucket)

    on_error = None
    if settings.slack_secret_id:
        # Fetched once per run; the webhook URL lives only in memory.
        secret = get_json_secret(boto3.client("secretsmanager"), settings.slack_secret_id)
        notifier = SlackNotifier(secret["webhook_url"])
        on_error = lambda key: notifier.send(f"s3-pipeline: failed to process `{key}`, moved to error/")

    run(storage, settings, process_file, on_error)

if __name__ == "__main__":
    main()
