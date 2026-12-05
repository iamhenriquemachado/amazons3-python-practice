import logging
import boto3
from dotenv import load_dotenv

from s3_pipeline.config import load_settings
from s3_pipeline.storage import S3Storage
from s3_pipeline.pipeline import run
from s3_pipeline.processing import process_file

def main() -> None:
    load_dotenv()  
    logging.basicConfig(level=logging.INFO)
    settings = load_settings()
    storage = S3Storage(boto3.client("s3"), settings.bucket)
    run(storage, settings, process_file)

if __name__ == "__main__":
    main()