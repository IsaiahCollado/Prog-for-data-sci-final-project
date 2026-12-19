"""Validation step: check raw and integrated data against explicit rules.

Every rule raises ``DataValidationError`` when it fails, so bad data stops the
pipeline instead of only being printed.
"""

import io
import logging
from pathlib import Path

import pandas as pd

from acquisition import (
    LGU_COLUMNS, TRAFFIC_COLUMNS, DataValidationError,
    check_numeric_columns, check_required_columns, load_lgu, load_traffic,
)
from logging_config import configure_logging

logger = logging.getLogger(__name__)

ROOT = Path(__file__).resolve().parent.parent
PROCESSED = ROOT / "data" / "processed"

# Metro Manila bounding box with a margin. (0, 0) is a known placeholder.
LAT_RANGE = (14.0, 15.0)
LON_RANGE = (120.5, 121.5)
MAX_MISSING_FRACTION = 0.10
MAX_DUPLICATE_FRACTION = 0.01
MAX_PLACEHOLDER_FRACTION = 0.01
MAX_BAD_DATE_FRACTION = 0.01
MAX_UNMATCHED_FRACTION = 0.05
DENSITY_TOLERANCE = 0.10
TOTAL_POPULATION_TOLERANCE = 0.005

LGU_CITY = "City or municipality"
KEY_TRAFFIC_COLUMNS = ["Date", "Time", "City", "Type"]
INTEGRATED_LGU_COLUMNS = ["Population_2024", "Area_km2", "Density_per_km2"]


def log_overview(df: pd.DataFrame, name: str) -> None:
    """Log dtypes, missing counts and the duplicate count for a dataset."""
    buffer = io.StringIO()
    df.info(buf=buffer)
    logger.info("%s information:\n%s", name, buffer.getvalue())
    logger.info("%s missing values:\n%s", name, df.isnull().sum())
    logger.info("%s duplicate rows: %d", name, int(df.duplicated().sum()))


def check_fraction(count: int, total: int, limit: float, message: str) -> None:
    """Raise if ``count / total`` is above ``limit``; otherwise do nothing."""
    share = count / total if total else 0.0
    if share > limit:
        raise DataValidationError(f"{message}: {count}/{total} = {share:.1%} (limit {limit:.0%})")


def validate_traffic(traffic: pd.DataFrame) -> None:
    """Check the raw traffic table: duplicates, missing keys, dates, coordinates."""
    n = len(traffic)
    check_fraction(int(traffic.duplicated().sum()), n, MAX_DUPLICATE_FRACTION,
                   "Too many duplicate traffic rows")
    for col in KEY_TRAFFIC_COLUMNS:
        check_fraction(int(traffic[col].isna().sum()), n, MAX_MISSING_FRACTION,
                       f"Too many missing values in {col}")
    dates = pd.to_datetime(traffic["Date"], format="mixed", errors="coerce")
    check_fraction(int(dates.isna().sum()), n, MAX_BAD_DATE_FRACTION,
                   "Too many unparseable dates")
    placeholder = traffic["Latitude"].eq(0) & traffic["Longitude"].eq(0)
    check_fraction(int(placeholder.sum()), n, MAX_PLACEHOLDER_FRACTION,
                   "Too many (0, 0) placeholder coordinates")
    if placeholder.any():
        logger.warning("Traffic data: %d rows use the (0, 0) placeholder coordinates",
                       int(placeholder.sum()))
    real = traffic[~placeholder]
    out_of_range = ~real["Latitude"].between(*LAT_RANGE) | ~real["Longitude"].between(*LON_RANGE)
    if out_of_range.any():
        raise DataValidationError(
            f"{int(out_of_range.sum())} traffic rows have coordinates outside Metro Manila "
            f"(lat {LAT_RANGE}, lon {LON_RANGE})"
        )
    if (traffic["Lanes_Blocked"].dropna() < 0).any():
        raise DataValidationError("Lanes_Blocked contains negative values")


def validate_lgu(lgu: pd.DataFrame) -> None:
    """Check the raw LGU table: unique cities, positive values, density and total."""
    names = lgu[LGU_CITY].astype("string").str.strip().str.title()
    body = lgu[names != "Total"]
    duplicated = body[LGU_CITY].duplicated()
    if duplicated.any():
        raise DataValidationError(f"Duplicate LGU cities: {body.loc[duplicated, LGU_CITY].tolist()}")
    for col in ("Population (2024)", "Area (km2)", "Density (per km2)"):
        if (body[col] <= 0).any() or body[col].isna().any():
            raise DataValidationError(f"LGU column {col} must be positive and non-missing")
    implied = body["Population (2024)"] / body["Area (km2)"]
    off = (implied / body["Density (per km2)"] - 1).abs() > DENSITY_TOLERANCE
    if off.any():
        raise DataValidationError(
            f"LGU density disagrees with population/area by more than {DENSITY_TOLERANCE:.0%}: "
            f"{body.loc[off, LGU_CITY].tolist()}"
        )
    total = lgu[names == "Total"]
    if len(total) == 1:
        gap = abs(body["Population (2024)"].sum() / total["Population (2024)"].iloc[0] - 1)
        if gap > TOTAL_POPULATION_TOLERANCE:
            raise DataValidationError(f"LGU populations do not add up to the Total row (gap {gap:.2%})")


def validate_integrated(integrated: pd.DataFrame, expected_rows: int | None = None) -> None:
    """Check the merged table: columns, row count, and share of unmatched rows."""
    check_required_columns(integrated, ["City", "LGU_Matched"] + INTEGRATED_LGU_COLUMNS,
                           "Integrated data")
    check_numeric_columns(integrated, INTEGRATED_LGU_COLUMNS, "Integrated data")
    if expected_rows is not None and len(integrated) != expected_rows:
        raise DataValidationError(
            f"Integrated data has {len(integrated)} rows, expected {expected_rows} "
            "(the traffic row count)"
        )
    unmatched = int((~integrated["LGU_Matched"].astype(bool)).sum())
    check_fraction(unmatched, len(integrated), MAX_UNMATCHED_FRACTION,
                   "Too many traffic rows without LGU data")
    logger.info("Integrated data: %d rows, %.1f%% matched to an LGU",
                len(integrated), 100 * (1 - unmatched / len(integrated)))


def main() -> None:
    """Run every validation rule on the raw files and the integrated dataset."""
    configure_logging()
    traffic = load_traffic()
    lgu = load_lgu()
    log_overview(traffic, "Traffic")
    log_overview(lgu, "LGU")
    validate_traffic(traffic)
    validate_lgu(lgu)
    logger.info("Raw data checks passed")
    integrated_path = PROCESSED / "integrated_dataset.csv"
    if not integrated_path.is_file():
        raise DataValidationError(f"Integrated dataset not found: {integrated_path}")
    validate_integrated(pd.read_csv(integrated_path), expected_rows=len(traffic))
    logger.info("All validation checks passed")


if __name__ == "__main__":
    main()
