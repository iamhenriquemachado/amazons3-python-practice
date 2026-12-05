import logging 
from typing import Callable
from pathlib import Path

from .config import Settings
from .storage import S3Storage

logger = logging.getLogger(__name__)

def run(storage: S3Storage, settings: Settings, processor: Callable[[Path], None]) -> None:
    for key in storage.list_keys(settings.inbox_prefix):
        try:
            local_path = storage.download(key, settings.local_storage_dir)
            processor(local_path)
            new_key = settings.processed_prefix + key[len(settings.inbox_prefix):]
            storage.move(key, new_key)
        except Exception:
            logger.exception("Failed to process %s, leaving it in inbox", key)