import logging
from pathlib import Path

logger = logging.getLogger(__name__)

class S3Storage:
    def __init__(self, s3, bucket: str): 
        self.s3 = s3
        self.bucket = bucket

    def list_keys(self, prefix: str):
        paginator = self.s3.get_paginator('list_objects_v2')
        for page in paginator.paginate(Bucket=self.bucket, Prefix=prefix):
            for obj in page.get("Contents", []):
                if not obj["Key"].endswith("/"):
                    yield obj["Key"]

    def download(self, key: str, dest_dir: str) -> Path:
        base = Path(dest_dir).resolve()
        dest = (base / key).resolve()
        if not dest.is_relative_to(base):
            raise ValueError(f"Refusing to download key outside {base}: {key}")
        dest.parent.mkdir(parents=True, exist_ok=True)
        self.s3.download_file(self.bucket, key, str(dest))
        return dest

    def move(self, source_key: str, dest_key: str) -> None: 
        self.s3.copy(
            CopySource={'Bucket': self.bucket, 'Key': source_key},
            Bucket=self.bucket,
            Key=dest_key
        )
        self.s3.delete_object(Bucket=self.bucket, Key=source_key)
        logger.info("Moved %s -> %s", source_key, dest_key)