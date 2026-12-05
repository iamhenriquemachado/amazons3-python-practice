import logging
from pathlib import Path
import pandas as pd

logger = logging.getLogger(__name__)

def process_file(path: Path)  -> None:
    if path.suffix.lower() == ".csv":
        df = pd.read_csv(path)
        logger.info("%s: %d rows", path.name, len(df))
    else:
        logger.warning("Skipping unsupported file: %s", path.name)