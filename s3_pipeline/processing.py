import logging
from pathlib import Path
import pandas as pd

logger = logging.getLogger(__name__)

class UnsupportedFileError(ValueError):
    """Raised for files the pipeline doesn't know how to process."""


def process_file(path: Path) -> None:
    if path.suffix.lower() != ".csv":
        raise UnsupportedFileError(f"Unsupported file type: {path.name}")
    df = pd.read_csv(path)
    logger.info("%s: %d rows", path.name, len(df))