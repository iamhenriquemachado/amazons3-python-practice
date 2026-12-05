import logging
import boto3

from .config import load_settings
from .storage import S3Storage
from .pipeline import run
from .processing import process_file

def main() -> None:
    logging.basicConfig(level=logging.INFO)
    settings = load_settings()
    storage = S3Storage(boto3.client("s3"), settings.bucket)
    run(storage, settings, process_file)

if __name__ == "__main__":
    main()