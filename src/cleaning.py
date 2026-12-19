"""Cleaning step: standardize city names, drop unused rows and columns, and
convert the Date and Time columns of the raw MMDA traffic data."""

import logging
from pathlib import Path

import pandas as pd

from acquisition import load_lgu, load_traffic
from logging_config import configure_logging

logger = logging.getLogger(__name__)

TRAFFIC_CITY_MAPPING = {
    "Kalookan City": "Caloocan",
    "Makati City": "Makati",
    "Pasay City": "Pasay",
    "Pasig City": "Pasig",
    "Paraã±Aque": "Parañaque",
    "Parañaque": "Parañaque",
}
LGU_CITY_MAPPING = {"† Manila": "Manila"}

# Obvious typos found in the Time column of the raw tweets
TIME_CORRECTIONS = {
    "6:58 AM M": "6:58 AM",
    "7:50 AM M": "7:50 AM",
    "9:18 AM M": "9:18 AM",
    "1:15 PM M": "1:15 PM",
    "6:20 M": "6:20 AM",
    "7:21M": "7:21 AM",
    "7:57M": "7:57 AM",
    "8:26M": "8:26 AM",
    "12:04 PA": "12:04 PM",
    "22:55 PM": "22:55",
}

PROCESSED_DIR = Path("data/processed")


def clean_traffic(traffic_df: pd.DataFrame) -> pd.DataFrame:
    """Return the traffic table with city names standardized and Date/Time parsed.

    Drops the ``Tweet`` column, strips and title-cases ``City`` before mapping
    known spelling variants, converts ``Date`` to datetime and ``Time`` to
    ``datetime.time``. Time strings that still cannot be parsed become missing
    values instead of raising, and are counted by the caller.
    """
    df = traffic_df.drop(columns=["Tweet"])
    df["City"] = df["City"].str.strip().str.title().replace(TRAFFIC_CITY_MAPPING)
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    df["Time"] = df["Time"].replace(TIME_CORRECTIONS)
    df["Time"] = pd.to_datetime(
        df["Time"].astype("string").str.strip(), format="mixed", errors="coerce"
    ).dt.time
    return df


def clean_lgu(lgu_df: pd.DataFrame) -> pd.DataFrame:
    """Return the LGU table with names standardized and the ``Total`` row removed."""
    df = lgu_df.copy()
    df["City or municipality"] = (
        df["City or municipality"].str.strip().str.title().replace(LGU_CITY_MAPPING)
    )
    return df[df["City or municipality"] != "Total"].copy()


def count_failed_times(raw_times: pd.Series, parsed_times: pd.Series) -> pd.Series:
    """Return the raw time strings that were present but could not be parsed."""
    return raw_times[raw_times.notna() & parsed_times.isna()]


def main() -> None:
    """Load the raw files, clean them and save the two ``*_cleaned.csv`` files."""
    configure_logging()
    traffic_raw = load_traffic()
    lgu_raw = load_lgu()
    traffic_df = clean_traffic(traffic_raw)
    lgu_df = clean_lgu(lgu_raw)

    # Raw time strings after the typo fixes, used only to report failures.
    fixed_raw = traffic_raw["Time"].replace(TIME_CORRECTIONS)
    failed = count_failed_times(fixed_raw, traffic_df["Time"])
    logger.info("Remaining failed time values: %d", len(failed))
    if len(failed):
        logger.warning("Unparsed times:\n%s", failed.value_counts().head(30).to_string())

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    traffic_df.to_csv(PROCESSED_DIR / "traffic_cleaned.csv", index=False)
    lgu_df.to_csv(PROCESSED_DIR / "lgu_cleaned.csv", index=False)
    logger.info("Cleaned datasets saved: traffic %s, LGU %s", traffic_df.shape, lgu_df.shape)
    logger.info("Standardized traffic cities: %s", sorted(traffic_df["City"].dropna().unique()))
    logger.info("Standardized LGU cities: %s", sorted(lgu_df["City or municipality"].dropna().unique()))
    logger.info("Traffic missing values:\n%s", traffic_df.isnull().sum().to_string())
    logger.info("LGU missing values:\n%s", lgu_df.isnull().sum().to_string())


if __name__ == "__main__":
    main()
