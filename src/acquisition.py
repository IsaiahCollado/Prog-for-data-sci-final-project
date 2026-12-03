import pandas as pd

traffic_df = pd.read_csv("data/raw/data_mmda_traffic_spatial.csv")

# Load the LGU dataset
lgu_df = pd.read_csv("data/raw/metro_manila_local_government.csv")

print(traffic_df.shape)
print(lgu_df.shape)