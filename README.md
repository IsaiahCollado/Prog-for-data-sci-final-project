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

The GitHub URL configured for this checkout is <https://github.com/IsaiahCollado/Prog-for-data-sci-final-project>. The group-provided project details listed <https://github.com/IsaiahCollado/Programming-for-Data-Science-Final-Project> and commit `9cfa90b`; confirm which repository is the submission destination. The final ZIP must match the final commit actually submitted.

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
│   ├── figures/
│   │   └── appendix/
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
│   └── run_pipeline.py
└── tests/
    ├── test_analysis.py
    └── test_cleaning.py
```

## Data sources and responsible use

### MMDA traffic incidents

- **File:** `data/raw/data_mmda_traffic_spatial.csv`
- **Provider/compilation:** Compiled by Kaggle user `esparko` from MMDA traffic incident alerts posted on Twitter/X.
- **Source:** [MMDA Traffic Incident Data on Kaggle](https://www.kaggle.com/datasets/esparko/mmda-traffic-incident-data)
- **Coverage:** 2018–2020.
- **License/terms supplied by the group:** Open Data Commons Public Domain Dedication and License (PDDL) / Open Database License (ODbL), for academic, research, and non-commercial analysis. Confirm the applicable license and redistribution terms at the source before submission.
- **Relevant fields:** `Date`, `Time`, `City`, `Location`, `Direction`, `Type`, and `Involved`.

### Metro Manila LGU statistics

- **File:** `data/raw/metro_manila_local_government.csv`
- **Source:** Metro Manila administrative table on [Wikipedia](https://en.wikipedia.org/wiki/Metro_Manila), citing Philippine Statistics Authority (PSA) census figures and LGU administrative records.
- **Coverage:** 2024 population data.
- **License/terms supplied by the group:** Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0) and GNU Free Documentation License (GFDL). Confirm attribution and terms for the specific material reused.
- **Relevant fields:** `City or municipality`, `Population (2024)`, `Area (km2)`, and `Density (per km2)`.

The actual retrieval/access dates and source-file version dates have not yet been recorded. Add them before submission. The traffic CSV includes a `Source` URL per record and original post text; the processed datasets drop the `Tweet` column. Confirm whether the raw snapshots may be redistributed. If not, replace them in the ZIP with exact instructions for the instructor to access the data.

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

Run the full pipeline from the repository root:

```powershell
python src\run_pipeline.py
```

The pipeline runs cleaning, preprocessing, integration, validation, analysis, and visualization. It reads the CSVs in `data\raw\` and regenerates final datasets, summary tables, and figures in `data\processed\` and `outputs\`.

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

The tests cover cleaning output and multi-vehicle incident analysis. The current suite passes **2 tests** in the recorded environment.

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

## Submission checklist

One group member submits `DSA4153_StudyGroupName_FinalProject.zip` in Week 17. The ZIP must match the recorded final commit. Exclude credentials, virtual environments, dependency caches, and unrelated files. The repository need not be public, but the instructor must have access.

- [x] Python modules, executed notebook, automated tests, dependency file, and notebook HTML export.
- [x] README includes project questions, members, sources, structure, environment versions, and run/test instructions.
- [x] Analysis tables and at least three figures are generated by `python src\run_pipeline.py`.
- [ ] Confirm the intended repository URL and ensure the recorded final commit is the one used to create the ZIP.
- [ ] Record dataset access/retrieval dates, input versions, provenance, and confirmed usage/redistribution terms.
- [ ] Include debugging example, performance note, and peer reproduction record.
- [ ] Technical report: approximately 6–8 pages as PDF, excluding references and appendices. Outline: (1) problem, audience, and questions; (2) data and responsible use; (3) program design and NumPy computation; (4) acquisition, cleaning, integration, and validation; (5) analysis and figures; (6) testing, debugging, performance, and reproducibility; (7) conclusions and limitations. Keep full code in the repository.
- [ ] Presentation slides as PDF with the study group name and all members.
- [ ] Collaboration records: responsibility matrix, contribution/review log, feedback responses, and an individual contribution statement from each member. Identify who implemented the code and how it was checked.
- [ ] Assistance disclosure: cite external code/resources and disclose authorized AI assistance, its purpose, affected work, and verification; state “None” when applicable. GitHub Copilot was used to draft/update this README and notebook; confirm course policy and disclose as required.