
import pandas as pd

# Load datasets
traffic_df = pd.read_csv("data/raw/data_mmda_traffic_spatial.csv")
lgu_df = pd.read_csv("data/raw/metro_manila_local_government.csv")


# Remove unnecessary Tweet column
traffic_df = traffic_df.drop(columns=["Tweet"])


# Standardize city names
traffic_df["City"] = traffic_df["City"].str.strip().str.title()

lgu_df["City or municipality"] = (
    lgu_df["City or municipality"].str.strip().str.title()
)


# Correct inconsistent traffic city names
traffic_city_mapping = {
    "Kalookan City": "Caloocan",
    "Makati City": "Makati",
    "Pasay City": "Pasay",
    "Pasig City": "Pasig",
    "Paraã±Aque": "Parañaque",
    "Parañaque": "Parañaque"
}

traffic_df["City"] = traffic_df["City"].replace(traffic_city_mapping)


# Correct inconsistent LGU city names
lgu_city_mapping = {
    "† Manila": "Manila"
}

lgu_df["City or municipality"] = (
    lgu_df["City or municipality"].replace(lgu_city_mapping)
)


# Remove the aggregate Total row
lgu_df = lgu_df[
    lgu_df["City or municipality"] != "Total"
].copy()


# Convert Date column into datetime format
traffic_df["Date"] = pd.to_datetime(
    traffic_df["Date"], errors="coerce"
)

# Correct obvious formatting errors in Time column
time_corrections = {
    "6:58 AM M": "6:58 AM",
    "7:50 AM M": "7:50 AM",
    "9:18 AM M": "9:18 AM",
    "1:15 PM M": "1:15 PM",
    "6:20 M": "6:20 AM",
    "7:21M": "7:21 AM",
    "7:57M": "7:57 AM",
    "8:26M": "8:26 AM",
    "12:04 PA": "12:04 PM",
    "22:55 PM": "22:55"
}

traffic_df["Time"] = traffic_df["Time"].replace(time_corrections)

# Save original time values for checking
original_time = traffic_df["Time"].copy()


# Convert Time column into time format
traffic_df["Time"] = pd.to_datetime(
    traffic_df["Time"].astype("string").str.strip(),
    format="mixed",
    errors="coerce"
).dt.time


# Inspect values that could not be converted
failed_times = original_time[
    original_time.notna() & traffic_df["Time"].isna()
]

print("\nREMAINING FAILED TIME VALUES")
print(failed_times.value_counts().head(30))

# Create processed data folder if it doesn't exist
from pathlib import Path

Path("data/processed").mkdir(parents=True, exist_ok=True)


# Save cleaned datasets
traffic_df.to_csv(
    "data/processed/traffic_cleaned.csv",
    index=False
)

lgu_df.to_csv(
    "data/processed/lgu_cleaned.csv",
    index=False
)

print("\nCLEANED DATASETS SAVED SUCCESSFULLY")

# Verify standardized city names
print("\nSTANDARDIZED TRAFFIC CITIES")
print(sorted(traffic_df["City"].dropna().unique()))

print("\nSTANDARDIZED LGU CITIES")
print(sorted(lgu_df["City or municipality"].dropna().unique()))


# Display cleaned dataset information
print("\nCLEANED TRAFFIC DATASET")
print(traffic_df.shape)

print("\nCLEANED LGU DATASET")
print(lgu_df.shape)

print("\nTRAFFIC DATASET COLUMNS")
print(traffic_df.columns.tolist())


# Check missing values after cleaning
print("\nTRAFFIC MISSING VALUES AFTER CLEANING")
print(traffic_df.isnull().sum())

print("\nLGU MISSING VALUES AFTER CLEANING")
print(lgu_df.isnull().sum())
