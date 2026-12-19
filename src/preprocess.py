"""Preprocessing step: finalize city, time and categorical columns and save
the ``*_final.csv`` files used by integration."""

import logging
from pathlib import Path

import pandas as pd

from logging_config import configure_logging

logger = logging.getLogger(__name__)


def clean_city_series(series: pd.Series) -> pd.Series:
    """Strip a text column and collapse repeated spaces; missing values stay missing."""
    cleaned = (
        series.astype("string")
        .str.strip()
        .str.replace(r"\s+", " ", regex=True)
    )
    return cleaned


def clean_time_series(series: pd.Series) -> pd.Series:
    """Parse time strings to ``datetime.time``, fixing known typos first.

    Applies explicit fixes (e.g. ``"12:04 PA"``), drops a stray AM/PM from
    24-hour strings (``"22:55 PM"``), then parses. Strings that still cannot be
    read become missing values instead of raising.
    """
    # Normalize obvious spacing/typo variants carefully
    s = (
        series.astype("string")
        .str.strip()
        .str.replace(r"\s+", " ", regex=True)
        .str.upper()
    )

    explicit_fixes = {
        "6:20 M": "6:20 AM",
        "7:21M": "7:21 AM",
        "7:57M": "7:57 AM",
        "8:26M": "8:26 AM",
        "12:04 PA": "12:04 PM",  # truncated tweet text "as of 12:04 PA…"; assumed PM (12:04 is just after noon)
    }
    s = s.replace(explicit_fixes)

    # Fix 24-hour strings mistakenly suffixed with AM/PM (e.g., "22:55 PM" -> "22:55")
    mask_24h_ampm = s.str.match(r"^(?:[01]\d|2[0-3]):[0-5]\d(?::[0-5]\d)?\s*(?:AM|PM)$", na=False)
    s.loc[mask_24h_ampm] = (
        s.loc[mask_24h_ampm]
        .str.replace(r"\s*(?:AM|PM)$", "", regex=True)
        .str.strip()
    )

    return pd.to_datetime(s, format="mixed", errors="coerce").dt.time


def main() -> None:
    """Load the cleaned files, apply the final cleaning rules and save them."""
    configure_logging()
    traffic_path = Path("data/processed/traffic_cleaned.csv")
    lgu_path = Path("data/processed/lgu_cleaned.csv")

    traffic_df = pd.read_csv(traffic_path)
    lgu_df = pd.read_csv(lgu_path)

    # 1. Remove exact duplicate rows
    traffic_df = traffic_df.drop_duplicates().copy()
    lgu_df = lgu_df.drop_duplicates().copy()

    # 2. Standardize city names and fill missing city labels
    traffic_city_map = {
        "Kalookan City": "Caloocan",
        "Makati City": "Makati",
        "Pasay City": "Pasay",
        "Pasig City": "Pasig",
        "Paraã±Aque": "Parañaque",
        "Parañaque": "Parañaque",
    }
    traffic_df["City"] = (
        clean_city_series(traffic_df["City"])
        .str.title()
        .replace(traffic_city_map)
        .fillna("Unknown")
    )

    lgu_df["City or municipality"] = (
        clean_city_series(lgu_df["City or municipality"])
        .str.title()
        .replace({"† Manila": "Manila"})
    )

    # 3. Ensure Date and Time are properly parsed
    traffic_df["Date"] = pd.to_datetime(traffic_df["Date"], errors="coerce")
    traffic_df["Time"] = clean_time_series(traffic_df["Time"])

    # 4. Clean categorical text columns and fill missing values consistently
    for col in ["Direction", "Type", "Involved", "Location"]:
        if col in traffic_df.columns:
            traffic_df[col] = (
                clean_city_series(traffic_df[col])
                .fillna("Unknown")
            )

    if "Lanes_Blocked" in traffic_df.columns:
        traffic_df["Lanes_Blocked"] = (
            clean_city_series(traffic_df["Lanes_Blocked"])
            .fillna("Unknown")
        )

    # 5. Ensure LGU numeric columns are numeric
    lgu_numeric_cols = [
        "Population share (%)",
        "Population (2024)",
        "Area (km2)",
        "Area (sq mi)",
        "Density (per km2)",
        "Density (per sq mi)",
    ]
    for col in lgu_numeric_cols:
        if col in lgu_df.columns:
            lgu_df[col] = pd.to_numeric(
                lgu_df[col].astype("string").str.replace(",", "", regex=False).str.strip(),
                errors="coerce",
            )

    # 6. Save finalized cleaned datasets
    Path("data/processed").mkdir(parents=True, exist_ok=True)
    traffic_df.to_csv("data/processed/traffic_final.csv", index=False)
    lgu_df.to_csv("data/processed/lgu_final.csv", index=False)

    logger.info("Saved data/processed/traffic_final.csv: %s", traffic_df.shape)
    logger.info("Saved data/processed/lgu_final.csv: %s", lgu_df.shape)
    logger.info("Rows with missing or unparsed time: %d", traffic_df["Time"].isna().sum())


if __name__ == "__main__":
    main()