import logging
from typing import Callable
from pathlib import Path

from config import Settings
from storage import S3Storage

logger = logging.getLogger(__name__)

def run(storage: S3Storage, settings: Settings, processor: Callable[[Path], None]) -> None:
    for key in storage.list_keys(settings.staging_prefix):
        relative = key[len(settings.staging_prefix):]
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