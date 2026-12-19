"""
Member 3: Data Integration
combines the final cleaned traffic dataset with the final cleaned LGU dataset
using the city name as the common key, checks for unmatched cities and missing
LGU information, and saves the integrated dataset for analysis.
"""

import logging
from pathlib import Path

import pandas as pd

from logging_config import configure_logging

logger = logging.getLogger(__name__)

# paths relative to the project root, so the script works from any folder
ROOT = Path(__file__).resolve().parent.parent
PROCESSED = ROOT / "data" / "processed"

TRAFFIC_PATH = PROCESSED / "traffic_final.csv"
LGU_PATH = PROCESSED / "lgu_final.csv"
OUTPUT_PATH = PROCESSED / "integrated_dataset.csv"

TRAFFIC_KEY = "City"
LGU_KEY = "City or municipality"

# analysis friendly names for the LGU columns
LGU_RENAME = {
    "Population share (%)": "Population_Share_Pct",
    "Population (2024)": "Population_2024",
    "Area (km2)": "Area_km2",
    "Area (sq mi)": "Area_sq_mi",
    "Density (per km2)": "Density_per_km2",
    "Density (per sq mi)": "Density_per_sq_mi",
    "Incorporated (city)": "Incorporated_City",
}


def load_data() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Read the final cleaned traffic and LGU files and log their shapes."""
    traffic_df = pd.read_csv(TRAFFIC_PATH)
    lgu_df = pd.read_csv(LGU_PATH)

    logger.info("Step 1: loaded datasets")
    logger.info("Traffic %s | LGU %s", traffic_df.shape, lgu_df.shape)
    return traffic_df, lgu_df


def check_keys(
    traffic_df: pd.DataFrame, lgu_df: pd.DataFrame
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Strip spaces from both key columns and log unmatched or duplicate cities."""
    logger.info("Step 2: city name check before merging")

    # cleanup of the key (no effect if names are already clean)
    traffic_df[TRAFFIC_KEY] = traffic_df[TRAFFIC_KEY].astype("string").str.strip()
    lgu_df[LGU_KEY] = lgu_df[LGU_KEY].astype("string").str.strip()

    traffic_cities = set(traffic_df[TRAFFIC_KEY].dropna().unique())
    lgu_cities = set(lgu_df[LGU_KEY].dropna().unique())

    logger.info("Traffic cities not found in LGU: %s", sorted(traffic_cities - lgu_cities))
    logger.info("LGU cities with no traffic records: %s", sorted(lgu_cities - traffic_cities))
    logger.info("Duplicate cities in LGU: %d", int(lgu_df[LGU_KEY].duplicated().sum()))
    return traffic_df, lgu_df


def merge_data(traffic_df: pd.DataFrame, lgu_df: pd.DataFrame) -> pd.DataFrame:
    """Left-join the LGU table onto the traffic table by city name.

    ``validate="m:1"`` raises if the LGU table has a duplicate city, and
    ``indicator=True`` is turned into a boolean ``LGU_Matched`` column. An
    ``AssertionError`` is raised if the merge changes the traffic row count.
    """
    logger.info("Step 3: merging")

    lgu_df = lgu_df.rename(columns=LGU_RENAME)

    # validate="m:1" raises an error if the LGU table has duplicate cities.
    merged_df = traffic_df.merge(
        lgu_df,
        how="left",
        left_on=TRAFFIC_KEY,
        right_on=LGU_KEY,
        validate="m:1",
        indicator=True,
    )

    # LGU key column is now redundant (same as City)
    merged_df = merged_df.drop(columns=[LGU_KEY])

    # flag whether each traffic record found a matching LGU row
    merged_df["LGU_Matched"] = merged_df["_merge"] == "both"
    merged_df = merged_df.drop(columns=["_merge"])

    assert len(merged_df) == len(traffic_df), "Row count changed after merge!"

    logger.info("Rows before merge: %d", len(traffic_df))
    logger.info("Rows after merge : %d", len(merged_df))
    logger.info("Columns after merge: %d", merged_df.shape[1])
    return merged_df


def check_merge(merged_df: pd.DataFrame) -> None:
    """Log how many traffic rows found no LGU match and the missing LGU values."""
    logger.info("Step 4: post merge checks")

    unmatched = merged_df[~merged_df["LGU_Matched"]]
    logger.info("Traffic rows without LGU data: %d", len(unmatched))
    if len(unmatched) > 0:
        logger.info("Cities affected:\n%s", unmatched[TRAFFIC_KEY].value_counts(dropna=False).to_string())

    lgu_cols = list(LGU_RENAME.values())
    logger.info("Missing values in LGU columns after merge:\n%s", merged_df[lgu_cols].isnull().sum().to_string())


def save_data(merged_df: pd.DataFrame) -> None:
    """Write the integrated dataset to ``data/processed/integrated_dataset.csv``."""
    logger.info("Step 5: saving")
    PROCESSED.mkdir(parents=True, exist_ok=True)
    merged_df.to_csv(OUTPUT_PATH, index=False)
    logger.info("Saved: %s", OUTPUT_PATH.relative_to(ROOT))
    logger.info("Final shape: %s", merged_df.shape)


def main() -> None:
    """Run load, key check, merge, post-merge check and save in order."""
    configure_logging()
    traffic_df, lgu_df = load_data()
    traffic_df, lgu_df = check_keys(traffic_df, lgu_df)
    merged_df = merge_data(traffic_df, lgu_df)
    check_merge(merged_df)
    save_data(merged_df)


if __name__ == "__main__":
    main()