# Prog-for-data-sci-final-project

## Run the complete workflow

From the repository root, install the Python dependencies and run the pipeline:

```powershell
python -m pip install -r requirements.txt
python src\run_pipeline.py
```

The pipeline runs cleaning, preprocessing, integration, validation, analysis,
and visualization in order. It reads the raw inputs in `data\raw\` and
regenerates the processed data and summary tables before creating the charts.

## Generated figures

The nine core PNG figures are saved in `outputs\figures\`; the two optional
appendix figures are saved in `outputs\figures\appendix\`.

| Figure | Research question | Description |
| --- | --- | --- |
| `q1_hour_day_heatmap.png` | Q1 | Average reports per observed date by weekday and hour, with rush-hour bins marked. |
| `q1_weekday_weekend_hourly.png` | Q1 | Weekday/weekend hourly averages normalized by observed dates. |
| `q1_city_hourly_profiles.png` | Q1 | Shared-scale hourly profiles for the five highest-report cities. |
| `q1_rush_vs_offpeak.png` | Q1 | Exposure-hour-normalized rush/off-peak comparison with the existing chi-square results. |
| `q2_density_vs_rate.png` | Q2 | Population density versus reports per 100,000 residents for 14 matched LGUs. |
| `q2_density_residuals.png` | Q2 | Descriptive observed-minus-predicted rates from the existing density model. |
| `q2_incident_locations.png` | Q2 | Integrated-dataset report coordinates, distinguished by location accuracy. |
| `q3_incident_type_composition.png` | Q3 | Overall counts and percentages for the three existing incident categories. |
| `q3_vehicle_category_composition.png` | Q3 | Incident composition for all six existing vehicle groups, sorted by stall share. |
| `appendix/q2_city_count_vs_rate_rank.png` | Appendix | Matched-LGU ranking comparison by raw count and population rate. |
| `appendix/q3_stall_hour_vehicle_heatmap.png` | Appendix | Stall-report vehicle mentions by hour and vehicle category. |

Q1 excludes the 128 rows with missing/unusable time. Rush periods are
06:00:00–09:00:00 and 16:00:00–19:00:00, including records exactly at
09:00:00 and 19:00:00. Q2 correlations and city rates use the existing
14-matched-LGU tables. In Q3, `Public Utility / Bus / Jeep` is a combined
category; it is not a bus-only count. Vehicle-category totals count mentions,
so one report can contribute to multiple categories.