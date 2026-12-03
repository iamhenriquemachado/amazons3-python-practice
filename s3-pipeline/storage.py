import logging
from pathlib import Path

logger = logging.getLogger(__name__)

class S3Storage:
    def __init__(self, s3, bucket: str): 
        self.s3 = s3
        self.bucket = bucket

    def list_keys(self, prefix: str):
        paginator = self.s3.get_paginator('list_objects_v2')
        page_iterator = paginator.paginate(Bucket=self.bucket, Prefix=prefix)

        keys = []
        for page in page_iterator:
            if 'Contents' in page:
                for obj in page['Contents']:
                    keys.append(obj['Key'])
        return keys

    def download(self, key:str, dest_dir: str) -> Path:
        dest = Path(dest_dir) / Path(key).name
        dest.parent.mkdir(parents=True, exist_ok=True)
        self.s3.download_file(self.bucket, key, str(dest))
        return dest

    def move(self, source_key: str, dest_key: str) -> None: 
        self.s3.copy(
            CopySource={'Bucket': self.bucket, 'Key': source_key},
            Bucket=self.bucket,
            Key=dest_key
        )