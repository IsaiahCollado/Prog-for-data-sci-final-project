from pathlib import Path
import pandas as pd

TRAFFIC_REQUIRED_COLUMNS = {"Date", "Time", "City"}
LGU_REQUIRED_COLUMNS = {"City or municipality"}

TRAFFIC_CITY_MAPPING = {
    "Kalookan City": "Caloocan",
    "Makati City": "Makati",
    "Pasay City": "Pasay",
    "Pasig City": "Pasig",
    "Paraã±Aque": "Parañaque",
    "Parañaque": "Parañaque",
}

TIME_CORRECTIONS = {
    "6:58 AM M": "6:58 AM",
    "7:50 AM M": "7:50 AM",
    "9:18 AM M": "9:18 AM",
    "1:15 PM M": "1:15 PM",
}


def _validate_dataframe(df: pd.DataFrame, required_columns: set[str], name: str) -> None:
    """Validate that input is a non-empty DataFrame with required columns."""
    if not isinstance(df, pd.DataFrame):
        raise TypeError(f"{name} must be a pandas DataFrame.")
    if df.empty:
        raise ValueError(f"{name} is empty.")
    missing = sorted(required_columns - set(df.columns))
    if missing:
        raise KeyError(f"{name} is missing required columns: {', '.join(missing)}")


def standardize_city_names(
    series: pd.Series,
    mapping: dict[str, str] | None = None,
    fill_blank_with: str | None = None,
) -> pd.Series:
    """Normalize whitespace, title-case, apply mappings, and optionally fill blanks."""
    if not isinstance(series, pd.Series):
        raise TypeError("City column must be a pandas Series.")

    cleaned = (
        series.astype("string")
        .str.strip()
        .str.replace(r"\s+", " ", regex=True)
    )
    cleaned = cleaned.replace("", pd.NA)
    cleaned = cleaned.str.title()

    if mapping:
        cleaned = cleaned.replace(mapping)

    if fill_blank_with is not None:
        cleaned = cleaned.fillna(fill_blank_with)

    return cleaned


def parse_time_series(series: pd.Series) -> pd.Series:
    """Fix known AM/PM typos and parse values into datetime.time objects."""
    if not isinstance(series, pd.Series):
        raise TypeError("Time column must be a pandas Series.")

    corrected = series.replace(TIME_CORRECTIONS)
    normalized = (
        corrected.astype("string")
        .str.strip()
        .str.replace(r"\s+", " ", regex=True)
    )
    return pd.to_datetime(normalized, format="mixed", errors="coerce").dt.time


def clean_traffic_data(traffic_df: pd.DataFrame) -> pd.DataFrame:
    """Clean raw MMDA traffic records and standardize key columns."""
    _validate_dataframe(traffic_df, TRAFFIC_REQUIRED_COLUMNS, "traffic_df")

    df = traffic_df.copy()
    if "Tweet" in df.columns:
        df = df.drop(columns=["Tweet"])

    df["City"] = standardize_city_names(df["City"], mapping=TRAFFIC_CITY_MAPPING)
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    df["Time"] = parse_time_series(df["Time"])
    return df


def clean_lgu_data(lgu_df: pd.DataFrame) -> pd.DataFrame:
    """Clean raw Metro Manila LGU data and remove aggregate Total rows."""
    _validate_dataframe(lgu_df, LGU_REQUIRED_COLUMNS, "lgu_df")

    df = lgu_df.copy()
    df["City or municipality"] = standardize_city_names(
        df["City or municipality"],
        mapping={"† Manila": "Manila"},
    )
    df = df[df["City or municipality"].notna() & (df["City or municipality"] != "Total")].copy()
    return df


def main() -> None:
    """Load raw CSVs, clean them, and write processed outputs."""
    traffic_raw = pd.read_csv("data/raw/data_mmda_traffic_spatial.csv")
    lgu_raw = pd.read_csv("data/raw/metro_manila_local_government.csv")

    traffic_cleaned = clean_traffic_data(traffic_raw)
    lgu_cleaned = clean_lgu_data(lgu_raw)

    output_dir = Path("data/processed")
    output_dir.mkdir(parents=True, exist_ok=True)

    traffic_cleaned.to_csv(output_dir / "traffic_cleaned.csv", index=False)
    lgu_cleaned.to_csv(output_dir / "lgu_cleaned.csv", index=False)

    print("CLEANED DATASETS SAVED SUCCESSFULLY")
    print("Traffic shape:", traffic_cleaned.shape)
    print("LGU shape:", lgu_cleaned.shape)


if __name__ == "__main__":
    main()
