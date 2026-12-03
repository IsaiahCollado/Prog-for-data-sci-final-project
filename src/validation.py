import pandas as pd

# Load datasets
traffic_df = pd.read_csv("data/raw/data_mmda_traffic_spatial.csv")
lgu_df = pd.read_csv("data/raw/metro_manila_local_government.csv")

# Check data types and dataset information
print("TRAFFIC DATASET INFORMATION")
traffic_df.info()

print("\nLGU DATASET INFORMATION")
lgu_df.info()

# Check missing values
print("\nTRAFFIC DATASET MISSING VALUES")
print(traffic_df.isnull().sum())

print("\nLGU DATASET MISSING VALUES")
print(lgu_df.isnull().sum())

# Check duplicate records
print("\nTRAFFIC DATASET DUPLICATES")
print(traffic_df.duplicated().sum())

print("\nLGU DATASET DUPLICATES")
print(lgu_df.duplicated().sum())