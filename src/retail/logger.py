"""Central logging setup: errors/warnings go to output/processing.log."""
import logging
from pathlib import Path

LOG_FILE = Path(__file__).resolve().parents[2] / "output" / "processing.log"


def get_logger(name: str = "retail") -> logging.Logger:
    logger = logging.getLogger(name)
    if logger.handlers:  # already configured
        return logger
    logger.setLevel(logging.INFO)
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s | %(levelname)-7s | %(message)s"))
    logger.addHandler(handler)
    return logger
