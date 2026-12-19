# Contributions

**Study Group:** Group 4, DSA4153 Programming for Data Science

**Repository:** https://github.com/IsaiahCollado/Prog-for-data-sci-final-project

Each member worked on one stage of the pipeline, one module per stage.

| Member | Stage | Contribution |
|---|---|---|
| Isaiah S. Collado | Acquisition and validation | Created the project structure and loaded the raw traffic and LGU datasets. Checked dimensions, columns, data types, missing values and duplicates. Created the initial cleaning script and processed CSV files. Pushed these to GitHub (commit `c748275`). |
| Uno Rayven Timothy Kabiling | Cleaning and preprocessing | Reviewed and verified the cleaning steps. Handled missing values and inconsistent entries, standardized city names and formats, and prepared the final cleaned datasets for integration. |
| **Carlos Gabriel D. Roman** | Data integration and **revisions** | Combined the cleaned traffic and LGU datasets using city names as the key. Checked unmatched cities and missing LGU values after the merge, and saved the integrated dataset (commit `921cbd0`). **Spearheaded the revisions and improvements after the instructor's feedback.** |
| John Christian Ballesteros | Data analysis | Carried out the analysis for the three research questions: rush hour versus off-peak and weekday versus weekend patterns, population density versus incident rates, and stalls versus collisions by vehicle category. Prepared the summary tables and statistical results. |
| Jeremiah Daniel C. Padilla | Visualization, testing and execution | Created the figures that present the findings. Tested the scripts and workflow, checked that outputs were correct and consistent, confirmed the project runs from start to finish, and helped organize the final outputs for submission. |

## Revisions after instructor feedback (December 2026)

Led by **Carlos Gabriel D. Roman**. The revision added:

- real acquisition and validation functions that raise errors on bad data
- logging and docstrings for every function
- removal of hardcoded expected values in the figure code
- more tests, including invalid-input tests, with saved results
- a benchmark, a debugging example and a performance note (both in `README.md`)
- the contribution record, assistance disclosure and slides

## Working method

- Work was divided by pipeline stage, and each member coordinated with the owner of the previous stage before changing their files.
- Scripts are kept in `src/`, and generated data and outputs are saved in their own folders.
- Changes were shared through the GitHub repository.

The full per-member history is the repository log:

```
git log --format="%h | %an | %ad | %s" --date=short
```
