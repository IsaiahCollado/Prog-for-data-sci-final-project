# Metro Manila Vehicular Crash Patterns Analysis

An end-to-end data science pipeline analyzing Metro Manila vehicular crash patterns by combining MMDA traffic incident records with Metro Manila LGU demographic and spatial data.

## Repository Structure

```text
├── data/
│   ├── raw/
│   │   ├── data_mmda_traffic_spatial.csv
│   │   └── metro_manila_local_government.csv
│   └── processed/
│       ├── traffic_cleaned.csv
│       ├── lgu_cleaned.csv
│       ├── traffic_final.csv
│       └── lgu_final.csv
├── src/
│   ├── acquisition.py      # Loads raw datasets and inspects dimensions
│   ├── validation.py       # Checks missing values, data types, and duplicates
│   ├── cleaning.py         # Initial cleaning (drops Tweet, parses dates, maps cities)
│   └── preprocess.py       # Final preprocessing (deduplication, time fixes, numeric casting)
└── README.md
