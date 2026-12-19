"""Data acquisition: load the two raw CSV files and check they are usable.

Both loaders fail early with a clear ``DataValidationError`` when the file is
missing, empty, or lacks the columns and numeric types the pipeline needs.
"""

import logging
from pathlib import Path

import pandas as pd

from logging_config import configure_logging

logger = logging.getLogger(__name__)

TRAFFIC_PATH = Path("data/raw/data_mmda_traffic_spatial.csv")
LGU_PATH = Path("data/raw/metro_manila_local_government.csv")

TRAFFIC_COLUMNS = [
    "Date", "Time", "City", "Location", "Latitude", "Longitude",
    "High_Accuracy", "Direction", "Type", "Lanes_Blocked", "Involved",
    "Tweet", "Source",
]
TRAFFIC_NUMERIC = ["Latitude", "Longitude", "High_Accuracy", "Lanes_Blocked"]

LGU_COLUMNS = [
    "City or municipality", "Population share (%)", "Population (2024)",
    "Area (km2)", "Area (sq mi)", "Density (per km2)",
    "Density (per sq mi)", "Incorporated (city)",
]
LGU_NUMERIC = [
    "Population share (%)", "Population (2024)", "Area (km2)",
    "Area (sq mi)", "Density (per km2)", "Density (per sq mi)",
]


class DataValidationError(ValueError):
    """Raised when input data is missing, malformed or breaks a rule."""


def check_required_columns(df: pd.DataFrame, required: list[str], name: str) -> None:
    """Raise ``DataValidationError`` if any required column is absent."""
    missing = [col for col in required if col not in df.columns]
    if missing:
        raise DataValidationError(f"{name} is missing required columns: {missing}")


def check_numeric_columns(df: pd.DataFrame, columns: list[str], name: str) -> None:
    """Raise ``DataValidationError`` if any listed column is not numeric."""
    bad = [
        col for col in columns
        if col in df.columns and not pd.api.types.is_numeric_dtype(df[col])
    ]
    if bad:
        raise DataValidationError(f"{name} columns must be numeric: {bad}")


def _read_checked(path: Path, required: list[str], numeric: list[str], name: str) -> pd.DataFrame:
    """Read one CSV and apply the existence, emptiness, column and type checks."""
    path = Path(path)
    if not path.is_file():
        raise DataValidationError(f"{name} file not found: {path}")
    try:
        df = pd.read_csv(path)
    except pd.errors.EmptyDataError as exc:
        raise DataValidationError(f"{name} file is empty: {path}") from exc
    if df.empty:
        raise DataValidationError(f"{name} file has a header but no rows: {path}")
    check_required_columns(df, required, name)
    check_numeric_columns(df, numeric, name)
    logger.info("Loaded %s: %d rows x %d columns", name, *df.shape)
    return df


def load_traffic(path: Path = TRAFFIC_PATH) -> pd.DataFrame:
    """Load the raw MMDA traffic CSV and check its columns and numeric types."""
    return _read_checked(path, TRAFFIC_COLUMNS, TRAFFIC_NUMERIC, "Traffic data")


def load_lgu(path: Path = LGU_PATH) -> pd.DataFrame:
    """Load the raw Metro Manila LGU CSV and check its columns and numeric types."""
    return _read_checked(path, LGU_COLUMNS, LGU_NUMERIC, "LGU data")


def main() -> None:
    """Load both raw files so a bad input stops the pipeline early."""
    configure_logging()
    load_traffic()
    load_lgu()


if __name__ == "__main__":
    main()
