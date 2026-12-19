# Reproduction record

## Automated clean run (not a peer run)
Run in an AI-assisted session in a Linux container (see `ASSISTANCE_DISCLOSURE.md`), not on a member's machine.

Date: 2026-12-19. Environment: Linux container, Python 3.13, pandas 3.0.5, NumPy 2.5.3,
SciPy 1.18.1, matplotlib 3.11.2, pytest 9.1.1.

| Step | Result |
|---|---|
| `python src/run_pipeline.py` | "Workflow completed successfully" (about 10 s) |
| `python -m pytest -v` | 34 passed (saved in `outputs/tests/test_results.txt`, `junit.xml`) |
| Output comparison with the original submission | 16 CSV files compared; identical except the last digits of one Pearson p-value in `rq2_correlation_summary.csv` |
| Notebook re-execution | 7 of 7 code cells executed, 0 errors; HTML re-exported |

## Reproduction by a group member (not an independent peer run)
Run by Carlos Gabriel D. Roman, a group member who led the post-feedback revisions, on his own Windows machine from a fresh unzip of the submission ZIP.

| Field | Entry |
|---|---|
| Person who ran it | Carlos Gabriel D. Roman |
| Date | 2026-12-19 |
| OS and Python version | Windows, PowerShell 5.1, Python 3.14.7 (the project pins 3.12.6) |
| Commands run | `python -m venv .venv`, `.\.venv\Scripts\Activate.ps1`, `python -m pip install -r requirements.txt`, `python src\run_pipeline.py`, `python -m pytest -q` |
| Pipeline result | "Workflow completed successfully."; 11 figures generated and validated |
| Test result | 34 passed in 4.10 s |
| Problems found and fixes | PowerShell blocked the activation script; fixed with `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` for that window |

## Peer reproduction by a second group member
Run by Jeremiah Daniel C. Padilla, a group member, on Isaiah S. Collado's Windows laptop, from a fresh unzip of the submission ZIP. Jeremiah wrote the original visualization and run_pipeline stages. He did not write the post-feedback revisions. This is a run by a group member, not by someone outside the group.

| Field | Entry |
|---|---|
| Person who ran it | Jeremiah Daniel C. Padilla (group member) |
| Machine | Isaiah S. Collado's Windows laptop, PowerShell |
| Date | 2026-12-19 |
| OS and Python version | Windows, Python 3.12.6 (matches the pinned version) |
| Commands run | `python -m venv .venv`, `.\.venv\Scripts\Activate.ps1`, `python -m pip install -r requirements.txt`, `python src\run_pipeline.py`, `python -m pytest -q` |
| Pipeline result | "Workflow completed successfully."; 11 figures generated and validated; validation passed (55 rows with (0, 0) placeholder coordinates flagged as a warning) |
| Test result | 34 passed in 5.24 s |
| Problems found and fixes | 1) PowerShell blocked the activation script; fixed with `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`. 2) The zip unpacked into extra nested folders, so `requirements.txt` and `src` were not found in the first folder; fixed by running from the inner folder. 3) `pip install` stopped with a Windows long path error because the folder path was too long. The saved terminal log does not show how the install was completed; the pipeline and tests then ran successfully in the same environment. Fix for users: unzip to a short path such as `C:\DSA4153` (also added to the README). The ZIP was rebuilt without the extra nesting afterwards. |
