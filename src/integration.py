"""
Member 3: Data Integration
combines the final cleaned traffic dataset with the final cleaned LGU dataset
using the city name as the common key, checks for unmatched cities and missing
LGU information, and saves the integrated dataset for analysis.
"""

from pathlib import Path
import pandas as pd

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


def load_data():
    traffic_df = pd.read_csv(TRAFFIC_PATH)
    lgu_df = pd.read_csv(LGU_PATH)

    print("STEP 1: LOADED DATASETS")
    print("Traffic:", traffic_df.shape)
    print("LGU    :", lgu_df.shape)
    return traffic_df, lgu_df


def check_keys(traffic_df, lgu_df):
    print("\nSTEP 2: CITY NAME CHECK BEFORE MERGING")

    # cleanup of the key (no effect if names are already clean)
    traffic_df[TRAFFIC_KEY] = traffic_df[TRAFFIC_KEY].astype("string").str.strip()
    lgu_df[LGU_KEY] = lgu_df[LGU_KEY].astype("string").str.strip()

    traffic_cities = set(traffic_df[TRAFFIC_KEY].dropna().unique())
    lgu_cities = set(lgu_df[LGU_KEY].dropna().unique())

    print("Traffic cities not found in LGU:", sorted(traffic_cities - lgu_cities))
    print("LGU cities with no traffic records:", sorted(lgu_cities - traffic_cities))
    print("Duplicate cities in LGU:", int(lgu_df[LGU_KEY].duplicated().sum()))
    return traffic_df, lgu_df


def merge_data(traffic_df, lgu_df):
    print("\nSTEP 3: MERGING")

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

    print("Rows before merge:", len(traffic_df))
    print("Rows after merge :", len(merged_df))
    print("Columns after merge:", merged_df.shape[1])
    return merged_df


def check_merge(merged_df):
    print("\nSTEP 4: POST MERGE CHECKS")

    unmatched = merged_df[~merged_df["LGU_Matched"]]
    print("Traffic rows without LGU data:", len(unmatched))
    if len(unmatched) > 0:
        print("Cities affected:")
        print(unmatched[TRAFFIC_KEY].value_counts(dropna=False).to_string())

    lgu_cols = list(LGU_RENAME.values())
    print("\nMissing values in LGU columns after merge:")
    print(merged_df[lgu_cols].isnull().sum().to_string())


def save_data(merged_df):
    print("\nSTEP 5: SAVING")
    PROCESSED.mkdir(parents=True, exist_ok=True)
    merged_df.to_csv(OUTPUT_PATH, index=False)
    print("Saved:", OUTPUT_PATH.relative_to(ROOT))
    print("Final shape:", merged_df.shape)


def main():
    traffic_df, lgu_df = load_data()
    traffic_df, lgu_df = check_keys(traffic_df, lgu_df)
    merged_df = merge_data(traffic_df, lgu_df)
    check_merge(merged_df)
    save_data(merged_df)


if __name__ == "__main__":
    main()