# The Analysis of Metro Manila Vehicular Crash Patterns: Area and Demographic Evaluation of MMDA Incident Data

## Project overview

**Group 4**

**Intended audience:** Metropolitan Manila Development Authority (MMDA)

**Problem:** Total traffic disruptions and collision hazards across Metro Manila local government units (LGUs).

This project examines MMDA traffic incident records alongside Metro Manila LGU demographic and area data. The current repository contains scripts for loading, inspecting, and cleaning the CSVs. The research questions below describe the intended analysis; analytical results and conclusions still need to be added.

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

Repository URL supplied for the project: <https://github.com/IsaiahCollado/Prog-for-data-sci-final-project.git>

Commit identifier supplied for the project: `9cfa90b`.

> **Verify before submission:** This working copy is checked out at `806f549`, while the supplied commit identifier is `9cfa90b`. The configured Git remote points to the repository URL listed above. Confirm the final commit is present on that repository and use it to create the ZIP.

```text
.
├── .python-version
├── data/
│   ├── raw/
│   │   ├── data_mmda_traffic_spatial.csv
│   │   └── metro_manila_local_government.csv
│   └── processed/
│       ├── traffic_cleaned.csv
│       └── lgu_cleaned.csv
├── notebooks/
│   ├── traffic_lgu_analysis.ipynb
│   └── traffic_lgu_analysis.html
├── requirements.txt
├── src/
│   ├── acquisition.py
│   ├── cleaning.py
│   └── validation.py
├── tests/
│   └── test_cleaning.py
└── README.md
```

## Data

The checked-in raw files contain 17,312 traffic records and 18 local-government rows (including the aggregate `Total` row). The checked-in processed files contain 17,312 traffic records and 17 local-government rows.

| File | Contents |
|---|---|
| `data/raw/data_mmda_traffic_spatial.csv` | MMDA traffic incident records, including date/time, reported city and location, coordinates, incident details, tweet text, and a source URL. |
| `data/raw/metro_manila_local_government.csv` | Local-government population, area, density, and incorporation fields. The population column is labeled 2024. |
| `data/processed/traffic_cleaned.csv` | Traffic records with the `Tweet` text removed and selected city, date, and time values standardized. |
| `data/processed/lgu_cleaned.csv` | Local-government rows with city names standardized and the aggregate `Total` row removed. |

### Data dictionary

**Traffic data**

| Column | Description |
|---|---|
| `Date`, `Time` | Reported incident date and time. The cleaning script converts these to datetime/time values; unparseable values become missing. |
| `City` | Reported city, with selected spelling/name variants standardized. |
| `Location` | Reported incident location. |
| `Latitude`, `Longitude` | Incident coordinates as supplied in the source file. |
| `High_Accuracy` | Source-provided accuracy indicator; its precise definition is not documented in this repository. |
| `Direction` | Reported traffic direction. |
| `Type` | Reported incident or traffic-event description. |
| `Lanes_Blocked` | Reported number of blocked lanes. |
| `Involved` | Reported vehicles or parties involved. |
| `Source` | URL associated with the traffic record. |
| `Tweet` | Original report text, present in the raw file and removed in the cleaned file. |

**Local-government data**

| Column | Description |
|---|---|
| `City or municipality` | Local-government name. |
| `Population share (%)` | Population share, as labeled by the source file. |
| `Population (2024)` | Population value for 2024, as labeled by the source file. |
| `Area (km2)`, `Area (sq mi)` | Area in square kilometers and square miles. |
| `Density (per km2)`, `Density (per sq mi)` | Population density in the stated units. |
| `Incorporated (city)` | Incorporation year, as labeled by the source file. |

### Sources, access, and limitations

**Traffic data**

- File: `data/raw/data_mmda_traffic_spatial.csv`
- Provider/compilation: Compiled by Kaggle user `esparko` from Metropolitan Manila Development Authority (MMDA) official Twitter/X traffic incident alerts.
- Dataset page: [MMDA Traffic Incident Data on Kaggle](https://www.kaggle.com/datasets/esparko/mmda-traffic-incident-data)
- Coverage: 2018–2020.
- License/terms as supplied by the group: Open Data Commons Public Domain Dedication and License (PDDL) / Open Database License (ODbL), for academic, research, and non-commercial analytical use. Confirm the applicable terms on the source page before redistribution.
- Analysis fields: `Date`, `Time`, `City`, `Location`, `Direction`, `Type`, and `Involved`.

**LGU data**

- File: `data/raw/metro_manila_local_government.csv`
- Provider/source: Administrative table on Wikipedia, citing Philippine Statistics Authority (PSA) census figures and official LGU administrative records.
- Source page: [Metro Manila on Wikipedia](https://en.wikipedia.org/wiki/Metro_Manila)
- Coverage: 2024 population data.
- License/terms as supplied by the group: Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0) and GNU Free Documentation License (GFDL). Confirm attribution and applicable terms for the specific material reused.
- Analysis fields: `City or municipality`, `Population (2024)`, `Area (km2)`, and `Density (per km2)`.

**Access and integration:** Dataset access/retrieval dates have not been recorded. The planned integration key is traffic `City` ↔ LGU `City or municipality`; city-name variants need to be checked after standardization. The current scripts do not produce a merged dataset, so document and validate join coverage before reporting combined results.

The traffic file contains personal or platform-originated post text in its raw form. The cleaning script drops that text from the processed output. Review dataset terms and privacy considerations before redistributing raw data.

### Initial data inspection

The following checks are on the checked-in raw CSVs:

| Dataset | Shape | Duplicate rows | Missing values observed |
|---|---:|---:|---|
| Traffic | 17,312 × 13 | 0 | `Time`: 122; `City`: 187; `Location`: 23; `Direction`: 857; `Type`: 57; `Lanes_Blocked`: 687; `Involved`: 432 |
| LGU | 18 × 8 | 0 | `Population share (%)`: 1; `Incorporated (city)`: 1 |

The datasets contain text, integer, and floating-point fields. The exact inferred text dtype may vary by pandas version. Missing values in the traffic fields are relevant to the analysis and should be handled or explicitly accounted for; the current validation script only prints diagnostics.

### Planned variables and integration

- **Question 1:** `Date`, `Time`, `City`
- **Question 2:** traffic `City`, LGU `City or municipality`, and `Density (per km2)`
- **Question 3:** `Type` and `Involved`

The proposed integration key is the city name. Validate spelling matches and the number of unmatched records before interpreting city-level rates or comparing collision counts.

## Setup and execution

The environment used to execute the notebook and tests is **Python 3.12.6**. `.python-version` records the interpreter version, and `requirements.txt` pins the direct dependencies:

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

From the repository root in PowerShell, select Python 3.12.6, create an environment, and install the pinned packages:

```powershell
python --version
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

The first command should report `Python 3.12.6`. Run the acquisition, validation, and cleaning scripts from the repository root because they use relative paths:

```powershell
python src/acquisition.py
python src/validation.py
python src/cleaning.py
```

`acquisition.py` loads both raw CSVs and prints their shapes. `validation.py` prints data types, missing-value counts, and duplicate counts; it reports diagnostics but does not assert pass/fail criteria. `cleaning.py` writes the two processed CSVs, overwriting existing files.

Run the automated cleaning test:

```powershell
python -m pytest -q
```

The test uses temporary sample CSVs and checks that the cleaning script creates the expected standardized outputs. It passed (`1 passed`) in the recorded environment.

Execute the notebook and regenerate its HTML export with:

```powershell
python -m jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=180 notebooks\traffic_lgu_analysis.ipynb
python -m jupyter nbconvert --to html --output-dir notebooks --output traffic_lgu_analysis.html notebooks\traffic_lgu_analysis.ipynb
```

The executed notebook and HTML are saved in `notebooks/`. The notebook includes data-quality and exact city-name integration checks plus three exploratory figures. The plots are descriptive, not final answers to the research questions; notably, recorded traffic incidents are not all collisions, and 2024 LGU density is not time-matched to 2018–2020 incident records.

### Data-quality and reproduction notes

The cleaning script removes the traffic `Tweet` column, standardizes selected city names, parses dates and times (coercing unparseable values to missing), and removes the LGU aggregate `Total` row. It prints failed time conversions and missing-value counts, but does not stop on failed checks.

The raw and processed traffic files have the same record count (17,312), consistent with the cleaning script not filtering traffic rows. Matching counts do not by themselves confirm that every processed value is current; rerun the cleaning script and validation before submitting.

The executed integration check finds exact names for all 14 distinct traffic cities in the LGU list; three LGUs have no corresponding traffic city records. Confirm this coverage and investigate any changes after updating source data or city mappings.

To reproduce, use the versions above, run commands from the repository root, and compare the resulting row counts and validation output with the executed notebook. The notebook runs the source scripts, so re-executing it also overwrites the processed CSVs.

## Final submission checklist

One group member submits `DSA4153_StudyGroupName_FinalProject.zip` in Week 17. Make sure the ZIP matches the recorded final commit. Exclude credentials, virtual environments, dependency caches, and unrelated files. For data that cannot be redistributed, include clear instructions for how the instructor can access it.

### 1. Code

- [x] Python modules are in `src/`.
- [x] Include the executed analysis notebook, automated tests, and dependency/environment file.
- [x] Include the notebook exported to HTML.

### 2. README

- [x] Problem, analytical questions, members, repository URL, folder structure, data access notes, setup/run instructions, and current limitations are documented.
- [ ] Confirm the repository URL and final commit; this checkout is at `806f549`, while the supplied commit identifier is `9cfa90b`.
- [x] Record the Python and direct dependency versions, setup/execution/test commands, and output locations.
- [ ] Ensure the instructor has access to the repository; it does not need to be public.

### 3. Data documentation

- [x] Dataset source URLs, provider/provenance notes, supplied usage/license information, data dictionary, and planned integration key are documented.
- [ ] Record the actual access/retrieval date and input file version/date for each dataset.
- [ ] Confirm whether the raw-data snapshots may be redistributed. If not, replace them in the ZIP with exact acquisition/access instructions for the instructor.
- [ ] Document quality and integration checks, including missing values, duplicates, standardized city names, and join coverage/unmatched cities.

### 4. Results and verification

- [ ] Add summary tables and at least three figures answering the analytical questions.
- [x] Include test results (`1 passed` in the recorded environment).
- [ ] Include a debugging example, a performance note, and a peer reproduction record.

### 5. Technical report

- [ ] Submit an approximately 6–8-page PDF, excluding references and appendices. Use this outline:
  1. Problem, audience, and questions.
  2. Data and responsible use.
  3. Program design and NumPy computation.
  4. Acquisition, cleaning, integration, and validation.
  5. Analysis and figures.
  6. Testing, debugging, performance, and reproducibility.
  7. Conclusions and limitations.
- [ ] Keep full code in the repository.

### 6. Presentation slides

- [ ] Submit a PDF containing the existing Study Group name and all members.

### 7. Collaboration records

- [ ] Include a responsibility matrix, contribution/review log, feedback responses, and an individual contribution statement from every member.
- [ ] Identify who personally implemented the code and how it was checked.

### 8. Assistance disclosure

- [ ] Cite external code/resources and disclose any authorized AI assistance, its purpose, affected work, and verification; state “None” when applicable. GitHub Copilot was used to draft and update this README, so confirm course policy and disclose this assistance as required.
