import logging
import boto3
from dotenv import load_dotenv

from config import load_settings
from storage import S3Storage
from pipeline import run
from processing import process_file

def main() -> None:
    load_dotenv()  
    logging.basicConfig(level=logging.INFO)
    settings = load_settings()
    storage = S3Storage(boto3.client("s3"), settings.bucket)
    run(storage, settings, process_file)

if __name__ == "__main__":
    main()