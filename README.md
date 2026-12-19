# The Analysis of Metro Manila Vehicular Crash Patterns: Area and Demographic Evaluation of MMDA Incident Data

## Project overview

**Group 4**

**Intended audience:** Metropolitan Manila Development Authority (MMDA)

**Problem:** Total traffic disruptions and collision hazards across Metro Manila local government units (LGUs).

This project analyzes MMDA traffic incident alerts alongside Metro Manila LGU demographic and spatial data.

### Group members

- John Christian Ballesteros
- Isaiah S. Collado
- Uno Rayven Timothy Kabiling
- Jeremiah Daniel C. Padilla
- Carlos Gabriel D. Roman

### Analytical questions

1. How do temporal peak windows (rush hour vs. off-peak) and collision densities across Metro Manila cities shift between standard workdays (Monday–Friday) and weekends?
2. To what degree do differences in urban density explain variations in localized collision rates across Metro Manila LGUs, and which cities deviate most from this trend as high-risk anomalies?
3. What proportion of total recorded roadway disruptions in Metro Manila is attributable to vehicular stalls and mechanical failures compared to active collisions, and which specific vehicle categories are most susceptible to operational breakdowns?

## Repository

Repository: <https://github.com/IsaiahCollado/Prog-for-data-sci-final-project>

Final commit: 78f41a7b2618366dd7c9e864d47657f512b2d578

The submitted ZIP is a snapshot of that repository at the final commit.

The repository does not need to be public, but the instructor must be granted access.

## Project structure

```text
.
├── .python-version
├── data/
│   ├── raw/
│   └── processed/
├── notebooks/
│   ├── traffic_lgu_analysis.ipynb
│   └── traffic_lgu_analysis.html
├── outputs/
│   ├── figures/  (appendix/ inside)
│   ├── logs/  performance/  tests/
│   └── tables/
├── requirements.txt
├── src/
│   ├── acquisition.py
│   ├── cleaning.py
│   ├── preprocess.py
│   ├── integration.py
│   ├── validation.py
│   ├── analysis.py
│   ├── visualization.py
│   ├── logging_config.py
│   ├── benchmark.py
│   └── run_pipeline.py
├── tests/
│   ├── conftest.py
│   ├── test_acquisition.py
│   ├── test_analysis.py
│   ├── test_cleaning.py
│   ├── test_integration.py
│   ├── test_validation.py
│   └── test_visualization.py
├── slides/
│   └── Group4_Presentation_Slides.pdf
├── report/
├── REPRODUCTION.md  CONTRIBUTIONS.md
└── ASSISTANCE_DISCLOSURE.md  (debugging example and performance note are in this README)
```

## Data sources and responsible use

### MMDA traffic incidents

- **File:** `data/raw/data_mmda_traffic_spatial.csv`
- **Provider/compilation:** Compiled by Kaggle user `esparko` from MMDA traffic incident alerts posted on Twitter/X.
- **Source:** [MMDA Traffic Incident Data on Kaggle](https://www.kaggle.com/datasets/esparko/mmda-traffic-incident-data)
- **Coverage:** 2018–2020.
- **License/terms supplied by the group:** Open Data Commons Public Domain Dedication and License (PDDL) / Open Database License (ODbL), for academic, research, and non-commercial analysis.
- **Relevant fields:** `Date`, `Time`, `City`, `Location`, `Direction`, `Type`, and `Involved`.

### Metro Manila LGU statistics

- **File:** `data/raw/metro_manila_local_government.csv`
- **Source:** Metro Manila administrative table on [Wikipedia](https://en.wikipedia.org/wiki/Metro_Manila), citing Philippine Statistics Authority (PSA) census figures and LGU administrative records.
- **Coverage:** 2024 population data.
- **License/terms supplied by the group:** Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0) and GNU Free Documentation License (GFDL).
- **Relevant fields:** `City or municipality`, `Population (2024)`, `Area (km2)`, and `Density (per km2)`.

Both datasets were obtained on 2026-10-02 (from a group member's recollection; source-file version dates were not recorded, see Limitations); the first repository addition of the raw files is dated 2026-12-03. The traffic CSV includes a `Source` URL per record and original post text; the processed datasets drop the `Tweet` column. The raw snapshots are included so the pipeline can be rerun; `DATA.md` explains how to download the same files from their sources.

### Data dictionary

**Traffic data**

| Field | Meaning |
|---|---|
| `Date`, `Time` | Reported incident date and time. Invalid times are converted to missing values. |
| `City` | Reported LGU/city name; selected spelling variants are standardized. |
| `Location` | Reported incident location. |
| `Latitude`, `Longitude` | Source-provided coordinates. |
| `High_Accuracy` | Source-provided location-accuracy indicator; exact definition is not documented here. |
| `Direction` | Reported traffic direction. |
| `Type` | Reported incident description. |
| `Lanes_Blocked` | Reported lanes blocked. |
| `Involved` | Reported vehicles or parties involved. |
| `Source` | URL associated with the traffic record. |
| `Tweet` | Original report text, present in the raw data and removed from the cleaned output. |

**LGU data**

| Field | Meaning |
|---|---|
| `City or municipality` | LGU name and planned integration key. |
| `Population share (%)` | Population share as labeled in the source. |
| `Population (2024)` | Population as labeled in the source. |
| `Area (km2)`, `Area (sq mi)` | Area in square kilometers and square miles. |
| `Density (per km2)`, `Density (per sq mi)` | Population density in the stated units. |
| `Incorporated (city)` | Incorporation year as labeled in the source. |

## Environment and execution

The workflow was executed with **Python 3.12.6**. `.python-version` records the interpreter version; `requirements.txt` pins the direct dependencies.

| Package | Version |
|---|---:|
| ipykernel | 7.3.0 |
| jupyter | 1.1.1 |
| matplotlib | 3.11.1 |
| nbconvert | 7.17.1 |
| nbformat | 5.11.1 |
| NumPy | 2.5.2 |
| pandas | 3.0.5 |
| pytest | 9.1.1 |
| SciPy | 1.18.1 |

From the repository root in PowerShell, select Python 3.12.6, create an environment, and install the dependencies:

```powershell
python --version
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

The first command should report `Python 3.12.6`.

Setup tips for Windows:

- Unzip to a short folder path such as `C:\DSA4153`. Long folder paths can make `pip install` fail with a "long path" error.
- If PowerShell blocks the activation script, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` and then activate again. This only affects the current window.

Run the full pipeline from the repository root:

```powershell
python src\run_pipeline.py
```

The pipeline runs acquisition (input checks), cleaning, preprocessing, integration, validation, analysis, and visualization. Each step logs to the screen; the combined log is saved to `outputs/logs/pipeline.log` and step run times to `outputs/logs/step_timings.csv`. It reads the CSVs in `data\raw\` and regenerates final datasets, summary tables, and figures in `data\processed\` and `outputs\`.

Individual scripts can also be run from the project root:

```powershell
python src\acquisition.py
python src\validation.py
python src\cleaning.py
python src\preprocess.py
python src\integration.py
python src\analysis.py
python src\visualization.py
```

Run automated tests:

```powershell
python -m pytest -q
```

The tests cover cleaning, multi-vehicle incident analysis, the data loaders, every validation rule (each on good and on invalid input), the merge, and the figure checks. The current suite passes **34 tests**; the saved run is in `outputs/tests/test_results.txt`.

Run the efficiency measurement with `python src\benchmark.py` (results in `outputs/performance/benchmark.csv`).

The executed exploratory notebook is `notebooks\traffic_lgu_analysis.ipynb`; its HTML export is `notebooks\traffic_lgu_analysis.html`. To rerun and re-export it:

```powershell
python -m jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=180 notebooks\traffic_lgu_analysis.ipynb
python -m jupyter nbconvert --to html --output-dir notebooks --output traffic_lgu_analysis.html notebooks\traffic_lgu_analysis.ipynb
```

Re-executing the notebook runs the acquisition, validation, and cleaning scripts, which overwrite the cleaned CSVs. The notebook's three plots are exploratory summaries; the full analysis pipeline generates the research-question results described below.

## Processing and integration

The raw files contain 17,312 traffic rows (13 columns) and 18 LGU rows (8 columns, including the aggregate `Total`). The raw traffic file has 0 exact duplicate rows. Initial missing values include `Time` (122), `City` (187), `Location` (23), `Direction` (857), `Type` (57), `Lanes_Blocked` (687), and `Involved` (432). The raw LGU file has one missing value each in `Population share (%)` and `Incorporated (city)`; these are in the aggregate row removed during cleaning.

The pipeline creates `traffic_final.csv`, `lgu_final.csv`, and `integrated_dataset.csv`. It retains all 17,312 traffic rows and maps missing city labels to `Unknown`. Fourteen distinct named traffic cities match LGU names; 187 traffic rows with unknown city cannot be joined to LGU data. Las Piñas, Muntinlupa, and Pateros have no corresponding traffic records in this input. The merge validates the LGU key as many-to-one and checks that the traffic row count is preserved.

`Date`/`Time` parsing and categorical mappings are rule-based. Missing or invalid time values are excluded from temporal analysis. Incident-type and vehicle groups in Q3 are keyword-based classifications; vehicle mentions can place a single incident in multiple vehicle groups. Review these rules and exclusions before interpreting results.

## Analysis outputs

The full pipeline writes **9 summary/statistical CSV tables**, **9 primary figures**, and **2 appendix figures**.

### Tables

The tables are saved in `outputs/tables/`:

- `rq1_city_time_day_summary.csv`, `rq1_hourly_profile.csv`, `rq1_chi2_tests.csv`
- `rq2_city_density_rates.csv`, `rq2_correlation_summary.csv`
- `rq3_overall_proportions.csv`, `rq3_by_city.csv`, `rq3_vehicle_by_category_crosstab.csv`, `rq3_stall_vs_collision_chi2.csv`

### Figures

Primary figures are saved in `outputs/figures/`; supplementary figures are in `outputs/figures/appendix/`.

| Figure | Question | Description |
|---|---|---|
| `q1_hour_day_heatmap.png` | Q1 | Average reports per observed date by weekday and hour, with rush-hour bins marked. |
| `q1_weekday_weekend_hourly.png` | Q1 | Weekday/weekend hourly averages normalized by observed dates. |
| `q1_city_hourly_profiles.png` | Q1 | Shared-scale hourly profiles for the five highest-report cities. |
| `q1_rush_vs_offpeak.png` | Q1 | Exposure-hour-normalized rush/off-peak comparison. |
| `q2_density_vs_rate.png` | Q2 | Population density versus reports per 100,000 residents for 14 matched LGUs. |
| `q2_density_residuals.png` | Q2 | Descriptive observed-minus-predicted rates from the density model. |
| `q2_incident_locations.png` | Q2 | Integrated report coordinates distinguished by location accuracy. |
| `q3_incident_type_composition.png` | Q3 | Counts and percentages for the three rule-based incident categories. |
| `q3_vehicle_category_composition.png` | Q3 | Incident composition across six rule-based vehicle groups. |
| `appendix/q2_city_count_vs_rate_rank.png` | Appendix | Matched-LGU ranking by raw count and population rate. |
| `appendix/q3_stall_hour_vehicle_heatmap.png` | Appendix | Stall-report vehicle mentions by hour and vehicle group. |

Q1 excludes the 122 rows with missing/unusable time. Rush periods are 06:00:00–09:00:00 and 16:00:00–19:00:00; records exactly at 09:00:00 and 19:00:00 are included. Q2 uses 2024 population as the denominator for 2018–2020 incidents, so the resulting rates are not time-matched population rates.


## Results and verification

- **Test results:** `outputs/tests/test_results.txt` and `outputs/tests/junit.xml` (34 passed).
- **Reproduction record:** `REPRODUCTION.md` (a Linux container run, a run by Carlos Gabriel D. Roman, and a run by Jeremiah Daniel C. Padilla on a second machine).
- **Technical report:** `report/Technical_Report_Metro_Mobility.pdf`. **Slides:** `slides/Group4_Presentation_Slides.pdf`.
- **Contributions and assistance:** `CONTRIBUTIONS.md`, `ASSISTANCE_DISCLOSURE.md`.
- **Debugging example and performance note:** below.

### Debugging example: figures that assumed exactly 14 matched LGUs

#### Symptom
In Long Test 4 the `Makati` row was deleted from `data/raw/metro_manila_local_government.csv`
and `python src/run_pipeline.py` was run. Cleaning, preprocessing, integration and analysis all
finished (2,618 traffic rows were now unmatched), but the last step failed:

```
ValueError: Q2 figures require the 14 matched LGUs in the existing summary tables.
subprocess.CalledProcessError: Command '[... 'src/visualization.py']' returned non-zero exit status 1.
```

#### Cause
`src/visualization.py` compared the data with numbers copied from the first successful run:
122 excluded rows, 17,190 time-valid reports, 522 weekday and 193 weekend dates, 14 LGUs and
17,312 reports. Any legitimate change in the input made the check fail, and it failed only
at the end of the pipeline, after every earlier step had already accepted the bad input.

#### Fix
1. Checks that compare against fixed numbers were replaced by consistency checks derived from
   the data itself (`n_cities = len(cities)` must equal the `n_cities` in the correlation table;
   the Q3 composition must sum to `len(data)`; both day types must exist).
2. Figure footnotes and titles that printed those numbers now print the computed values.
3. `src/validation.py` now stops bad input early with `DataValidationError`
   (population must add up to the `Total` row, at most 5% of traffic rows may be unmatched).
4. Regression tests: `tests/test_visualization.py` runs the Q2 figure with 13, 14 and 15 cities
   and checks that inconsistent city counts and report counts are still rejected.

#### Result
With the same `Makati` row removed, the fixed pipeline now stops at the validation step with a
clear message instead of crashing in visualization:

```
Step 'validation' failed.
acquisition.DataValidationError: LGU populations do not add up to the Total row (gap 2.21%)
```

With unmodified data all outputs match the original submission (only one Pearson p-value
differs in its last digits because of floating-point differences between platforms).

### Performance note

Measured by `python src/benchmark.py` (20 repeats after one warm-up, 17,312 traffic rows,
17 LGU rows). Raw numbers: `outputs/performance/benchmark.csv`.

| Function | mean (ms) | median (ms) | min (ms) | max (ms) |
|---|---:|---:|---:|---:|
| `merge_data` (`pd.merge`, `validate="m:1"`) | 9.04 | 9.01 | 8.45 | 10.24 |
| `merge_with_map` (`Series.map` per LGU column) | 9.84 | 8.71 | 7.42 | 12.86 |

The two approaches are within normal timing noise of each other, so the project keeps
`merge_data`: it is as fast and also enforces the many-to-one check and the row-count check.
Per-step times of a full run are saved in `outputs/logs/step_timings.csv`; the whole pipeline
takes about 10 seconds, of which about 5.6 seconds is figure rendering. Merging is therefore
not a bottleneck and was not optimized further.

Timings depend on the machine; the values above come from one run on a Linux container with Python 3.13.

## Limitations

- The access date (2026-10-02) is from a member's recollection, and source-file version dates were not recorded.
- Q2 divides 2018–2020 incident counts by 2024 population, so the rates are not time-matched.
- 187 traffic rows with unknown city and 122 rows with unusable time cannot be used in some analyses.
- Incident-type and vehicle groups are keyword-based and one report can fall in several vehicle groups.
- Results describe reported incidents on MMDA channels and do not establish causes or actual risk.
