# Metro Manila Vehicular Crash Patterns Analysis

A collaborative data science project analyzing Metro Manila vehicular crash patterns by combining MMDA traffic incident records with Metro Manila LGU demographic and spatial data.

## Datasets
- **MMDA Traffic Spatial Data (`data/raw/data_mmda_traffic_spatial.csv`):** Traffic incident records across Metro Manila including date, time, city, location, coordinates, direction, incident type, blocked lanes, and involved vehicles.
- **Metro Manila LGU Data (`data/raw/metro_manila_local_government.csv`):** Demographic and geographic statistics across all 17 Metro Manila LGUs (2024 population, population share, land area, and population density).

## Repository Structure

```text
data/
  raw/
    data_mmda_traffic_spatial.csv
    metro_manila_local_government.csv
  processed/
    traffic_cleaned.csv
    lgu_cleaned.csv
    traffic_final.csv
    lgu_final.csv
src/
  acquisition.py
  validation.py
  cleaning.py
  preprocess.py
README.md
