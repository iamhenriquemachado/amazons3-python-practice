import logging
from pathlib import Path

logger = logging.getLogger(__name__)

class S3Storage:
    def __init__(self, s3_client, bucket: str): 
        self.s3_client = s3_client
        self.bucket = bucket

    def list_keys(self, prefix: str):
        paginator = self.s3_client.get_paginator('list_objects_v2')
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
        self.s3_client.download_file(self.bucket, key, str(dest))
        return dest