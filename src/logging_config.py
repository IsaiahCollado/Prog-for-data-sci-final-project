"""Shared logging setup so every pipeline step reports in the same format."""

import logging
import sys

LOG_FORMAT = "%(asctime)s | %(levelname)-7s | %(name)s | %(message)s"


def configure_logging(level: int = logging.INFO) -> None:
    """Send log records to stdout using one common format.

    ``run_pipeline.py`` captures each step's stdout and saves it to
    ``outputs/logs/pipeline.log``, so a step only needs to call this once.
    Calling it again replaces the handler instead of adding a duplicate.
    """
    root = logging.getLogger()
    for handler in list(root.handlers):
        root.removeHandler(handler)
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(logging.Formatter(LOG_FORMAT))
    root.addHandler(handler)
    root.setLevel(level)
