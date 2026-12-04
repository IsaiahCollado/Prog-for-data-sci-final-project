# Data Documentation

## Datasets

### MMDA traffic incidents

**Source**

- Provider/compilation: Kaggle user `esparko`, compiling MMDA traffic incident alerts posted on Twitter/X.
- Source URL: https://www.kaggle.com/datasets/esparko/mmda-traffic-incident-data
- Repository source evidence: `README.md:69` contains `- **Source:** [MMDA Traffic Incident Data on Kaggle](https://www.kaggle.com/datasets/esparko/mmda-traffic-incident-data)`.
- Raw-file read: `src/cleaning.py:5` contains `traffic_df = pd.read_csv("data/raw/data_mmda_traffic_spatial.csv")`.
- Raw-file read: `src/acquisition.py:3` contains `traffic_df = pd.read_csv("data/raw/data_mmda_traffic_spatial.csv")`.
- Raw-file read: `src/validation.py:4` contains `traffic_df = pd.read_csv("data/raw/data_mmda_traffic_spatial.csv")`.
- Notebook read: `notebooks/traffic_lgu_analysis.ipynb:441` contains `"raw_traffic = pd.read_csv(ROOT / \"data\" / \"raw\" / \"data_mmda_traffic_spatial.csv\")\n"`.
- The README states coverage of 2018–2020.

**Accessed**

- NOT RECORDED - ask the group member who downloaded the Kaggle dataset.
- The following are **inferred from git history, not actual download/access dates**:
  - Raw file first added: 2026-12-03, commit `c748275`, by Isaiah Collado, subject `Add project structure and data acquisition`.

**Version**

- Dataset version: NOT RECORDED - ask the group member who downloaded the Kaggle dataset.
- Source-file “last updated” information: NOT RECORDED - check the Kaggle dataset page.
- Repository-recorded coverage: 2018–2020.

**Files and hashes**

| Path | Size | SHA-256 | Git status |
|---|---:|---|---|
| `data/raw/data_mmda_traffic_spatial.csv` | 5,260,334 bytes | `B4E6BEC149F4EF2223C3AE6A946FDD254FE3D04507B8A871E9B02832751E5E0C` | Tracked |
| `data/processed/traffic_cleaned.csv` | 2,893,540 bytes | `E68DA6439CC70D49C76C832221D436A6F076929133E68DAE10415C6E0997D317` | Tracked |
| `data/processed/traffic_final.csv` | 2,901,821 bytes | `560C180ADE7B43A1477F727329D556B024AA5B909C59C62FEC8C95026A266EAE` | Tracked |

`data/processed/traffic_final.csv` is derived from the Kaggle MMDA traffic data, so its redistribution status follows the NOT VERIFIED Kaggle license and terms.

The processed traffic files were first added to git on 2026-12-04:

- `data/processed/traffic_cleaned.csv`: commit `806f549`, inferred from git history, not an access date.
- `data/processed/traffic_final.csv`: commit `209a387`, inferred from git history, not an access date.

**License**

NOT VERIFIED. The repository states exactly:

> Open Data Commons Public Domain Dedication and License (PDDL) / Open Database License (ODbL), for academic, research, and non-commercial analysis. Confirm the applicable license and redistribution terms at the source before submission.

The exact quotation appears in `README.md:71`. Because the README itself requires confirmation, this license statement is not verification.

Exact page to check: https://www.kaggle.com/datasets/esparko/mmda-traffic-incident-data

**Redistribution**

- Raw data should be included in the submission ZIP: no.
- Rationale: the source license and redistribution terms are not verified.
- Derived Kaggle-based file: `data/processed/traffic_final.csv`; its redistribution status follows the Kaggle license and remains NOT VERIFIED.

### Metro Manila LGU statistics

**Source**

- Source URL: https://en.wikipedia.org/wiki/Metro_Manila
- Repository source evidence: `README.md:77` contains `- **Source:** Metro Manila administrative table on [Wikipedia](https://en.wikipedia.org/wiki/Metro_Manila), citing Philippine Statistics Authority (PSA) census figures and LGU administrative records.`
- Raw-file read: `src/cleaning.py:6` contains `lgu_df = pd.read_csv("data/raw/metro_manila_local_government.csv")`.
- Raw-file read: `src/acquisition.py:6` contains `lgu_df = pd.read_csv("data/raw/metro_manila_local_government.csv")`.
- Raw-file read: `src/validation.py:5` contains `lgu_df = pd.read_csv("data/raw/metro_manila_local_government.csv")`.
- Notebook read: `notebooks/traffic_lgu_analysis.ipynb:442` contains `"raw_lgu = pd.read_csv(ROOT / \"data\" / \"raw\" / \"metro_manila_local_government.csv\")\n"`.
- The README states coverage of 2024 population data.

**Accessed**

- NOT RECORDED - ask the group member who obtained the Wikipedia snapshot.
- The following are **inferred from git history, not actual download/access dates**:
  - Raw file first added: 2026-12-03, commit `c748275`, by Isaiah Collado, subject `Add project structure and data acquisition`.

**Version**

- Dataset version: NOT RECORDED - ask the group member who obtained the snapshot.
- Source-page “last updated” information: NOT RECORDED - check the Wikipedia page history.
- Repository-recorded coverage: 2024 population data.

**Files and hashes**

| Path | Size | SHA-256 | Git status |
|---|---:|---|---|
| `data/raw/metro_manila_local_government.csv` | 1,051 bytes | `F07B4550821C3E869600D466612C624DF1F4B1C12AC39AE1A841DB7023B7D296` | Tracked |
| `data/processed/lgu_cleaned.csv` | 1,001 bytes | `251F9567C29941D26900CE9A16FAF0DDF8427658091F53F8FE5F8B8BA5666013` | Tracked |
| `data/processed/lgu_final.csv` | 1,001 bytes | `251F9567C29941D26900CE9A16FAF0DDF8427658091F53F8FE5F8B8BA5666013` | Tracked |

The processed LGU files were first added to git on 2026-12-04:

- `data/processed/lgu_cleaned.csv`: commit `806f549`, inferred from git history, not an access date.
- `data/processed/lgu_final.csv`: commit `209a387`, inferred from git history, not an access date.

**License**

NOT VERIFIED. The repository states exactly:

> Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0) and GNU Free Documentation License (GFDL). Confirm attribution and terms for the specific material reused.

The exact quotation appears in `README.md:79`. Because the README itself requires confirmation, this license statement is not verification.

Exact pages to check:

- https://en.wikipedia.org/wiki/Metro_Manila
- https://en.wikipedia.org/wiki/Wikipedia:Copyrights
- The linked PSA census and LGU sources cited by the page if their data were reused.

**Redistribution**

- Raw data should be included in the submission ZIP: no.
- Rationale: the applicable content license and reuse terms are not verified.

### Integrated data

**Source**

- Derived from `data/processed/traffic_final.csv` and `data/processed/lgu_final.csv`.
- `data/processed/traffic_final.csv` and `data/processed/integrated_dataset.csv` are derived from the Kaggle data, so their redistribution status follows the Kaggle license.
- Exact integration read locations: `src/integration.py:35` contains `traffic_df = pd.read_csv(TRAFFIC_PATH)` and `src/integration.py:36` contains `lgu_df = pd.read_csv(LGU_PATH)`.
- The merge is documented in `src/integration.py:107`.

**Accessed**

- NOT RECORDED - ask the member who ran the integration pipeline.
- Inferred first git-addition date: 2026-12-04, commit `921cbd0`, by Carlos Gabriel Roman, subject `add data integration script and integrated dataset as member 3 roman`.

**Version**

- No independent source version is recorded.
- The integrated file is generated from the processed traffic and LGU files listed above.

**Files and hashes**

| Path | Size | SHA-256 | Git status |
|---|---:|---|---|
| `data/processed/integrated_dataset.csv` | 3,792,998 bytes | `E658A4085BC79407A8AE160C24A7B53A33DFCF7C072AB9F6E649890D95CF3FE8` | Tracked |

**License**

- NOT VERIFIED. Redistributability inherits the unverified terms of both input datasets.

**Redistribution**

- Raw data should be included in the submission ZIP: no.
- Included in ZIP: yes/no must be decided for the submission ZIP as a whole; this file is derived rather than an original raw source.
- This integrated file includes Kaggle-derived traffic data and therefore follows the NOT VERIFIED Kaggle license terms for redistribution.

### Generated analysis tables

| Path | Size | SHA-256 | Git status |
|---|---:|---|---|
| `outputs/tables/rq1_chi2_tests.csv` | 207 bytes | `F5F35B8E640A2A6E67A3EC18BB35FDB62F258201CA29B4EBCB41EE2FE5BFBFE2` | Tracked |
| `outputs/tables/rq1_city_time_day_summary.csv` | 5,573 bytes | `1169653856FEF77324398101FC8B3324BC783E897573A35AAD7E1D0874FF725C` | Tracked |
| `outputs/tables/rq1_hourly_profile.csv` | 865 bytes | `9E8B536A9BF3CDBC3B3154A8CA1353CAFE229897DB0A32D89B3629AFB83FF805` | Tracked |
| `outputs/tables/rq2_city_density_rates.csv` | 2,281 bytes | `866A225CF6954E331C570139D16D11AD52C9D1A573196EC0B3309AF086ACFC62` | Tracked |
| `outputs/tables/rq2_correlation_summary.csv` | 267 bytes | `0C5071D5532B2F2BBE1D91EB9EB15F5AE542CC27D85C63413B3909D8AB2558E5` | Tracked |
| `outputs/tables/rq3_by_city.csv` | 2,102 bytes | `FE5AFC2249D6C4452514F0EFF8903F3DA6C586CCD34A9EAC382958DAC7578142` | Tracked |
| `outputs/tables/rq3_overall_proportions.csv` | 169 bytes | `14FA12DB47AC198580048599D348AD12A90BCDA727375014346C0763C944BF64` | Tracked |
| `outputs/tables/rq3_stall_vs_collision_chi2.csv` | 99 bytes | `99892B9E456F9DED01F702014C27F0D3FA5E4314A6710B506FB3865F1815EFED` | Tracked |
| `outputs/tables/rq3_vehicle_by_category_crosstab.csv` | 282 bytes | `A4F39415853D184E9F94A3AF7AA28B8AC3A9E9C7B7E492B0ADEF9D45D4DAEB42` | Tracked |

These tables are generated by `src/analysis.py`.

### Generated figures

| Path | Size | SHA-256 | Git status |
|---|---:|---|---|
| `outputs/figures/appendix/q2_city_count_vs_rate_rank.png` | 156,077 bytes | `88063019EC3D8786B1648B1C3CAAB7EFFD538E198323E79E472EF6F50A52919D` | Tracked |
| `outputs/figures/appendix/q3_stall_hour_vehicle_heatmap.png` | 215,141 bytes | `DF30F8F6D1245493B6A003F801866C8EDF90A96D21210F5A23936BDAFD00CFE1` | Tracked |
| `outputs/figures/q1_city_hourly_profiles.png` | 303,024 bytes | `AC3A6B8304B29040367C8FCD086733FE5494F899EBC92C5226FA498A0C63CCC5` | Tracked |
| `outputs/figures/q1_hour_day_heatmap.png` | 183,994 bytes | `8C3C0545A0743B565533ACF70A8A3B99B93A0EAD110993C27116FA735BCFE234` | Tracked |
| `outputs/figures/q1_rush_vs_offpeak.png` | 240,683 bytes | `98E20E0963CF30BD12EA246F9F564012D44E5799C0E8087396E83D5DA0910851` | Tracked |
| `outputs/figures/q1_weekday_weekend_hourly.png` | 255,028 bytes | `F5C7C4D2F11559E7EB420DDC53C30B132845C7D7628212AE659A3804F04BF83E` | Tracked |
| `outputs/figures/q2_density_residuals.png` | 186,556 bytes | `54C98C2319CCA4E454DA920A08D44252BB4FB4C9ABCBF5B55F6A44A655FBF205` | Tracked |
| `outputs/figures/q2_density_vs_rate.png` | 228,320 bytes | `ADAE85BA69E8DEE2102DD3235CFC4A74C7962C434FD05656C7D505E292489A31` | Tracked |
| `outputs/figures/q2_incident_locations.png` | 296,299 bytes | `AB2F512EC9B36B4C89DD1A92AE35403D6ACCB2E3A1DCE399BB9A4B6418636F40` | Tracked |
| `outputs/figures/q3_incident_type_composition.png` | 82,187 bytes | `FA36F616F6561AD2567D65C3F7E70823AA9E791DE9CD312562CD4AD5CF5C9B75` | Tracked |
| `outputs/figures/q3_vehicle_category_composition.png` | 239,558 bytes | `2DFE2F6C1345E282CBCA1E3F0E0411E5045C4BC5A912165831F89111C779BEAA` | Tracked |

These figures are generated by `src/visualization.py`.

## Processing inputs

### Python and packages

- Python version: 3.12.6
- `.python-version` records `3.12.6`.
- Package versions declared by `requirements.txt`:
  - ipykernel==7.3.0
  - jupyter==1.1.1
  - matplotlib==3.11.1
  - nbconvert==7.17.1
  - nbformat==5.11.1
  - numpy==2.5.2
  - pandas==3.0.5
  - pytest==9.1.1
  - scipy==1.18.1
- Package versions installed in `.venv` according to `pip list`:
  - contourpy==1.4.0
  - cycler==0.12.1
  - fonttools==4.69.1
  - kiwisolver==1.5.1
  - matplotlib==3.11.2
  - numpy==2.5.5
  - packaging==26.4
  - pandas==3.1.2
  - pillow==13.0.0
  - pip==25.1.1
  - pyparsing==3.3.3
  - python-dateutil==4.0.0
  - scipy==1.18.1
  - tzdata==2026.6
- Differences between `requirements.txt` and the `.venv` installation:
  - matplotlib: requirements 3.11.1; `.venv` 3.11.2.
  - NumPy: requirements 2.5.2; `.venv` 2.5.5.
  - pandas: requirements 3.0.5; `.venv` 3.1.2.
  - SciPy is 1.18.1 in both.
  - ipykernel 7.3.0, jupyter 1.1.1, nbconvert 7.17.1, nbformat 5.11.1, and pytest 9.1.1 are declared in `requirements.txt` but were not returned by `.venv` `pip list`.
  - contourpy, cycler, fonttools, kiwisolver, packaging, pillow, pip, pyparsing, python-dateutil, and tzdata are installed in `.venv` but are not direct declarations in `requirements.txt`.
- Project-imported packages: pandas, NumPy, SciPy, matplotlib, and pytest.

### Scripts and notebooks in run order

1. `src/cleaning.py`
   - Reads both raw CSV files.
   - Removes the traffic `Tweet` column.
   - Standardizes names and time values.
   - Writes `data/processed/traffic_cleaned.csv` and `data/processed/lgu_cleaned.csv`.
2. `src/preprocess.py`
   - Reads `data/processed/traffic_cleaned.csv` and `data/processed/lgu_cleaned.csv`.
   - Removes duplicates, standardizes city/time fields, and converts numeric LGU columns.
   - Writes `data/processed/traffic_final.csv` and `data/processed/lgu_final.csv`.
3. `src/integration.py`
   - Reads `data/processed/traffic_final.csv` and `data/processed/lgu_final.csv`.
   - Merges on the city name.
   - Writes `data/processed/integrated_dataset.csv`.
4. `src/validation.py`
   - Reads both raw CSV files and prints data types, missing values, and duplicate counts.
5. `src/analysis.py`
   - Reads `data/processed/integrated_dataset.csv`.
   - Writes the `outputs/tables/rq*.csv` files.
6. `src/visualization.py`
   - Reads `data/processed/integrated_dataset.csv` and the analysis tables.
   - Writes the PNG files in `outputs/figures/`.

`src/run_pipeline.py` runs, in order: cleaning, preprocessing, integration, validation, analysis, and visualization. It does not acquire raw data.

The notebook `notebooks/traffic_lgu_analysis.ipynb` reads raw and processed datasets and provides interactive analysis. The README identifies `src/run_pipeline.py` as the documented full-pipeline command.

## How to obtain the raw data

### Submission decision

The raw data should not be included in the submission ZIP until the project group confirms the redistribution terms. The `data/raw/` snapshots are already present in the repository, but repository presence is not license confirmation.

### MMDA traffic incident data

1. Open https://www.kaggle.com/datasets/esparko/mmda-traffic-incident-data.
2. Sign in to Kaggle if required.
3. Review and accept any terms shown on the dataset page.
4. Download the dataset using Kaggle's download control or Kaggle API.
5. Save the obtained CSV snapshot in `data/raw/`.
6. Expected repository filename: `data_mmda_traffic_spatial.csv`.
7. Expected SHA-256 for the repository snapshot: `B4E6BEC149F4EF2223C3AE6A946FDD254FE3D04507B8A871E9B02832751E5E0C`.
8. Verify the file in PowerShell:

```powershell
Get-FileHash .\data\raw\data_mmda_traffic_spatial.csv -Algorithm SHA256
```

The exact downloaded archive name, Kaggle API command, and whether the current provider file is byte-identical to the repository snapshot are NOT RECORDED - ask the group member who downloaded it. Do not rename or replace the repository snapshot merely to match the download unless the hashes match or the provenance is re-recorded.

### Metro Manila LGU data

1. Open https://en.wikipedia.org/wiki/Metro_Manila.
2. Inspect the administrative table and its section for population, area, density, and incorporation figures.
3. Save the table or export the underlying values as a CSV with the columns in `data/raw/metro_manila_local_government.csv`.
4. Expected repository filename: `metro_manila_local_government.csv`.
5. Expected SHA-256 for the repository snapshot: `F07B4550821C3E869600D466612C624DF1F4B1C12AC39AE1A841DB7023B7D296`.
6. Verify the file in PowerShell:

```powershell
Get-FileHash .\data\raw\metro_manila_local_government.csv -Algorithm SHA256
```

The exact export method and source revision are NOT RECORDED - ask the group member who copied or downloaded the table.

### Regenerate processed data

From the repository root:

```powershell
python -m pip install -r requirements.txt
python src/run_pipeline.py
```

This regenerates the cleaned, finalized, integrated, analysis, and visualization outputs in run order. A notebook execution alternative is `notebooks/traffic_lgu_analysis.ipynb`.

## Attribution

**MMDA traffic incident data**

- Proposed attribution: `esparko, "MMDA Traffic Incident Data", Kaggle dataset, https://www.kaggle.com/datasets/esparko/mmda-traffic-incident-data`.
- Dataset-level citation requirements were not found in the repository and are NOT RECORDED - ask the person who downloaded the dataset to confirm the provider's citation requirement.

**Metro Manila LGU data**

- Proposed attribution: `Metro Manila administrative table, Wikipedia, https://en.wikipedia.org/wiki/Metro_Manila, citing Philippine Statistics Authority and LGU administrative records as noted on the source page`.
- Exact citation and required attribution format are NOT RECORDED - ask the group member who used the table to check the source page and its copyright section.

