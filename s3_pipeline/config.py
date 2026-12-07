import os 
from dataclasses import dataclass

@dataclass(frozen=True)
class Settings:
    bucket: str
    staging_prefix: str
    archive_prefix: str
    error_prefix: str
    local_storage_dir: str
    # Name of the Secrets Manager secret holding the Slack webhook (not the URL itself).
    slack_secret_id: str | None = None


def load_settings() -> Settings:
    bucket = os.environ.get("S3_BUCKET")
    if not bucket:
        raise RuntimeError("S3_BUCKET environment variable is not set.")

    return Settings(
        bucket=bucket,
        staging_prefix=os.environ.get("S3_STAGING_PREFIX", "staging/"),
        archive_prefix=os.environ.get("S3_ARCHIVE_PREFIX", "archive/"),
        error_prefix=os.environ.get("S3_ERROR_PREFIX", "error/"),
        local_storage_dir=os.environ.get("LOCAL_STORAGE_DIR", "data/temp"),
        slack_secret_id=os.environ.get("SLACK_SECRET_ID") or None,
    )