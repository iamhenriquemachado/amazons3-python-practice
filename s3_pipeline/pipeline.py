import logging
from typing import Callable
from pathlib import Path

from s3_pipeline.config import Settings
from s3_pipeline.storage import S3Storage

logger = logging.getLogger(__name__)

def run(storage: S3Storage, settings: Settings, processor: Callable[[Path], None]) -> None:
    for key in storage.list_keys(settings.staging_prefix):
        relative = key[len(settings.staging_prefix):]
        local_path = None
        try:
            local_path = storage.download(key, settings.local_storage_dir)
            processor(local_path)
            storage.move(key, settings.archive_prefix + relative)
        except Exception:
            logger.exception("Failed to process %s", key)
            try:
                storage.move(key, settings.error_prefix + relative)
            except Exception:
                logger.exception("Could not move %s to error prefix", key)
        finally:
            if local_path is not None:
                local_path.unlink(missing_ok=True)