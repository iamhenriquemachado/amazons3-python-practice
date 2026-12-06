"""Helper for playing with the pipeline against a local fake S3 (moto server).

Usage (with the moto server running on http://localhost:5000):
    python scripts/local_s3.py seed   # create bucket + upload samples/ into staging/
    python scripts/local_s3.py ls     # show every key in the bucket
"""
import os
import sys
from pathlib import Path

import boto3

ENDPOINT = os.environ.setdefault("AWS_ENDPOINT_URL", "http://localhost:5000")
BUCKET = os.environ.get("S3_BUCKET", "demo-bucket")
SAMPLES = Path(__file__).resolve().parent.parent / "samples"

s3 = boto3.client("s3", region_name="us-east-1")


def seed() -> None:
    existing = {b["Name"] for b in s3.list_buckets()["Buckets"]}
    if BUCKET not in existing:
        s3.create_bucket(Bucket=BUCKET)
        print(f"created bucket {BUCKET}")
    for path in sorted(SAMPLES.rglob("*")):
        if path.is_file():
            key = "staging/" + path.relative_to(SAMPLES).as_posix()
            s3.upload_file(str(path), BUCKET, key)
            print(f"uploaded {key}")


def ls() -> None:
    print(f"s3://{BUCKET}  ({ENDPOINT})")
    paginator = s3.get_paginator("list_objects_v2")
    for page in paginator.paginate(Bucket=BUCKET):
        for obj in page.get("Contents", []):
            print(f"  {obj['Size']:>6} B  {obj['Key']}")


if __name__ == "__main__":
    {"seed": seed, "ls": ls}[sys.argv[1] if len(sys.argv) > 1 else "ls"]()
