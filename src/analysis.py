"""Analysis step: answer the three research questions (temporal pattern,
LGU density and incident rates, incident types) and save the summary
tables."""

import logging
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats

from logging_config import configure_logging

logger = logging.getLogger(__name__)

ROOT = Path(__file__).resolve().parent.parent
INPUT_PATH = ROOT / "data" / "processed" / "integrated_dataset.csv"
OUTPUT_DIR = ROOT / "outputs" / "tables"

# Exact rush windows: 06:00:00-09:00:00 and 16:00:00-19:00:00 (6.0 hrs/day total)
MORNING_RUSH_HOURS = {6, 7, 8}     # plus exact 09:00:00 below
EVENING_RUSH_HOURS = {16, 17, 18}  # plus exact 19:00:00 below
RUSH_HOURS_PER_DAY = 6.0
OFFPEAK_HOURS_PER_DAY = 18.0


def load_integrated_data(path: Path = INPUT_PATH) -> pd.DataFrame:
    """Read the integrated CSV and add hour, weekday and rush-hour columns.

    Adds ``dt_date``, ``hour``/``minute``/``second``, ``day_of_week``,
    ``is_weekend``, ``day_type`` and ``period_type``. Unparseable dates or
    times become missing values rather than raising.
    """
    df = pd.read_csv(path)
    df["dt_date"] = pd.to_datetime(df["Date"], errors="coerce")
    parsed_time = pd.to_datetime(df["Time"], format="%H:%M:%S", errors="coerce")

    missing_sec = parsed_time.isna() & df["Time"].notna()
    if missing_sec.any():
        parsed_time.loc[missing_sec] = pd.to_datetime(
            df.loc[missing_sec, "Time"], format="mixed", errors="coerce"
        )

    df["hour"] = parsed_time.dt.hour
    df["minute"] = parsed_time.dt.minute
    df["second"] = parsed_time.dt.second

    df["day_of_week"] = df["dt_date"].dt.day_name()
    df["is_weekend"] = df["dt_date"].dt.day_of_week >= 5
    df["day_type"] = np.where(df["is_weekend"], "Weekend", "Weekday")

    is_morning_rush = df["hour"].isin(MORNING_RUSH_HOURS) | (
        (df["hour"] == 9) & (df["minute"] == 0) & (df["second"] == 0)
    )
    is_evening_rush = df["hour"].isin(EVENING_RUSH_HOURS) | (
        (df["hour"] == 19) & (df["minute"] == 0) & (df["second"] == 0)
    )
    df["period_type"] = np.where(is_morning_rush | is_evening_rush, "Rush Hour", "Off-Peak")
    return df


def analyze_rq1_temporal(df: pd.DataFrame, out_dir: Path) -> None:
    """RQ1: compare rush and off-peak incidents by day_type and city.

    Saves the city/time summary, the hourly profile and two chi-square tests
    (day_type vs period, city vs period) to ``out_dir``. Rows with missing
    time or date are excluded and counted in the test table.
    """
    # Drop rows with missing or unusable time/date values before temporal analysis.
    valid_time = df.dropna(subset=["hour", "minute", "second", "dt_date"]).copy()

    unique_days = valid_time[["dt_date", "day_type"]].drop_duplicates()
    n_weekday_days = int((unique_days["day_type"] == "Weekday").sum())
    n_weekend_days = int((unique_days["day_type"] == "Weekend").sum())

    def window_days(row: pd.Series) -> int:
        """Number of observed dates of this row's day_type."""
        return n_weekend_days if row["day_type"] == "Weekend" else n_weekday_days

    def window_hours(row: pd.Series) -> float:
        """Observed exposure hours for this row's day_type and period."""
        days = window_days(row)
        hrs = RUSH_HOURS_PER_DAY if row["period_type"] == "Rush Hour" else OFFPEAK_HOURS_PER_DAY
        return float(days * hrs)

    summary = (
        valid_time.groupby(["City", "day_type", "period_type"], as_index=False)
        .size()
        .rename(columns={"size": "incident_count"})
    )
    summary["window_days"] = summary.apply(window_days, axis=1)
    summary["window_hours"] = summary.apply(window_hours, axis=1)
    summary["avg_daily_incidents"] = summary["incident_count"] / summary["window_days"].replace(0, np.nan)
    summary["incidents_per_hour"] = summary["incident_count"] / summary["window_hours"].replace(0, np.nan)

    city_totals = summary.groupby("City")["incident_count"].transform("sum")
    summary["pct_of_city"] = (summary["incident_count"] / city_totals.replace(0, np.nan)) * 100.0
    summary.to_csv(out_dir / "rq1_city_time_day_summary.csv", index=False)

    hourly = (
        valid_time.groupby(["day_type", "hour"], as_index=False)
        .size()
        .rename(columns={"size": "incident_count"})
    )
    hourly.to_csv(out_dir / "rq1_hourly_profile.csv", index=False)

    ct_day_period = pd.crosstab(valid_time["day_type"], valid_time["period_type"])
    chi2_dp, p_dp, dof_dp, _ = stats.chi2_contingency(ct_day_period)

    active_cities = valid_time["City"].value_counts()
    keep_cities = active_cities[active_cities >= 5].index
    sub_city = valid_time[valid_time["City"].isin(keep_cities)]
    ct_city_period = pd.crosstab(sub_city["City"], sub_city["period_type"])
    chi2_cp, p_cp, dof_cp, _ = stats.chi2_contingency(ct_city_period)

    tests_df = pd.DataFrame([
        {
            "test": "day_type_vs_period_type",
            "chi2": chi2_dp,
            "p_value": p_dp,
            "dof": dof_dp,
            "n_rows": len(valid_time),
            "dropped_missing_time_rows": int(df["hour"].isna().sum()),
        },
        {
            "test": "city_vs_period_type",
            "chi2": chi2_cp,
            "p_value": p_cp,
            "dof": dof_cp,
            "n_rows": len(sub_city),
            "dropped_missing_time_rows": int(df["hour"].isna().sum()),
        },
    ])
    tests_df.to_csv(out_dir / "rq1_chi2_tests.csv", index=False)
    logger.info(f"[RQ1] Valid time rows: {len(valid_time)} | Day vs Period chi2={chi2_dp:.2f} (p={p_dp:.3e}) | City vs Period chi2={chi2_cp:.2f} (p={p_cp:.3e})")


def analyze_rq2_density(df: pd.DataFrame, out_dir: Path) -> None:
    """RQ2: relate population density to incidents per 100,000 residents.

    Uses only rows matched to an LGU. Saves per-city rates with linear-model
    residuals and a Pearson/Spearman/OLS summary to ``out_dir``.
    """
    # Filter to matched LGUs (excludes 187 "Unknown" city rows; Las Piñas, Muntinlupa, Pateros have 0 records)
    matched = df[df["LGU_Matched"] & df["Population_2024"].notna() & df["Density_per_km2"].notna()].copy()

    city_agg = (
        matched.groupby("City", as_index=False)
        .agg(
            incidents=("Type", "count"),
            population_2024=("Population_2024", "first"),
            area_km2=("Area_km2", "first"),
            density_per_km2=("Density_per_km2", "first"),
        )
    )
    city_agg["incidents_per_100k_pop"] = (
        city_agg["incidents"] / city_agg["population_2024"].replace(0, np.nan)
    ) * 100_000.0
    city_agg["incidents_per_km2"] = (
        city_agg["incidents"] / city_agg["area_km2"].replace(0, np.nan)
    )

    slope, intercept, r_val, p_val, _ = stats.linregress(
        city_agg["density_per_km2"], city_agg["incidents_per_100k_pop"]
    )
    city_agg["predicted_rate_per_100k"] = intercept + slope * city_agg["density_per_km2"]
    city_agg["residual_rate_per_100k"] = city_agg["incidents_per_100k_pop"] - city_agg["predicted_rate_per_100k"]

    res_std = city_agg["residual_rate_per_100k"].std(ddof=1)
    city_agg["residual_zscore"] = (
        city_agg["residual_rate_per_100k"] / res_std if res_std and res_std > 0 else 0.0
    )
    city_agg["rate_zscore"] = (
        (city_agg["incidents_per_100k_pop"] - city_agg["incidents_per_100k_pop"].mean())
        / city_agg["incidents_per_100k_pop"].std(ddof=1)
    )
    city_agg = city_agg.sort_values("incidents_per_100k_pop", ascending=False)
    city_agg.to_csv(out_dir / "rq2_city_density_rates.csv", index=False)

    pearson_r, pearson_p = stats.pearsonr(city_agg["density_per_km2"], city_agg["incidents_per_100k_pop"])
    spearman_rho, spearman_p = stats.spearmanr(city_agg["density_per_km2"], city_agg["incidents_per_100k_pop"])

    corr_df = pd.DataFrame([
        {"metric": "pearson_r_rate_vs_density", "stat": pearson_r, "p_value": pearson_p, "n_cities": len(city_agg)},
        {"metric": "spearman_rho_rate_vs_density", "stat": spearman_rho, "p_value": spearman_p, "n_cities": len(city_agg)},
        {"metric": "ols_slope", "stat": slope, "p_value": p_val, "n_cities": len(city_agg)},
        {"metric": "ols_intercept", "stat": intercept, "p_value": np.nan, "n_cities": len(city_agg)},
    ])
    corr_df.to_csv(out_dir / "rq2_correlation_summary.csv", index=False)
    logger.info(f"[RQ2] Matched cities: {len(city_agg)} | Pearson r={pearson_r:.3f} (p={pearson_p:.3f}) | Spearman rho={spearman_rho:.3f} (p={spearman_p:.3f})")


def classify_incident_type(val: str) -> str:
    """Map a report ``Type`` text to stall, active collision or other."""
    s = str(val).upper()
    if "STALL" in s:
        return "Stall / Mechanical Failure"
    if any(k in s for k in ["ACCIDENT", "COLLISION", "HIT AND RUN", "HIT & RUN"]):
        return "Active Collision"
    return "Other / Non-Collision"


def extract_vehicle_categories(val: str) -> list[str]:
    """Return every vehicle group mentioned in an ``Involved`` text.

    One report can belong to several groups (e.g. "CAR AND TRUCK"). Empty or
    unknown text gives ``["Unknown"]``; unrecognized text gives ``["Other Vehicle"]``.
    """
    s = str(val).upper()
    if s in {"", "NAN", "NONE", "UNKNOWN"}:
        return ["Unknown"]
    cats = []
    if any(k in s for k in ["MC", "MOTORCYCLE"]):
        cats.append("Motorcycle")
    if any(k in s for k in ["BUS", "PUJ", "JEEP", "UV", "FX", "COASTER", "MINIBUS", "MINI BUS"]):
        cats.append("Public Utility / Bus / Jeep")
    if any(k in s for k in ["TRUCK", "TRAILER", "WING VAN", "WINGVAN", "CLOSED VAN", "CLOSE VAN", "DELIVERY VAN", "ELF", "DUMP", "TANKER", "MIXER", "TOW", "CRANE", "ARMORED"]):
        cats.append("Truck / Heavy & Cargo")
    if any(k in s for k in ["CAR", "SUV", "AUV", "VAN", "TAXI", "PICK UP", "PICK-UP", "L300", "INNOVA", "FORTUNER", "PAJERO", "REVO", "URVAN", "STAREX", "ADVENTURE", "MULTICAB"]):
        cats.append("Private Car / SUV / AUV / Van / Taxi")
    return cats if cats else ["Other Vehicle"]


def analyze_rq3_incidents(df: pd.DataFrame, out_dir: Path) -> None:
    """RQ3: compare stalls and collisions overall, by city and by vehicle group.

    Saves the proportions, per-city counts, the vehicle crosstab and a
    chi-square test of vehicle group vs incident category to ``out_dir``.
    """
    work = df.copy()
    work["incident_category"] = work["Type"].apply(classify_incident_type)

    overall = (
        work["incident_category"]
        .value_counts(dropna=False)
        .rename_axis("incident_category")
        .reset_index(name="count")
    )
    overall["pct"] = (overall["count"] / overall["count"].sum()) * 100.0
    overall.to_csv(out_dir / "rq3_overall_proportions.csv", index=False)

    by_city = (
        work.groupby(["City", "incident_category"], as_index=False)
        .size()
        .rename(columns={"size": "count"})
    )
    city_tot = by_city.groupby("City")["count"].transform("sum")
    by_city["pct_within_city"] = (by_city["count"] / city_tot.replace(0, np.nan)) * 100.0
    by_city.to_csv(out_dir / "rq3_by_city.csv", index=False)

    work["vehicle_categories"] = work["Involved"].apply(extract_vehicle_categories)
    exploded = work.explode("vehicle_categories", ignore_index=True)

    veh_ct = pd.crosstab(exploded["vehicle_categories"], exploded["incident_category"])
    veh_ct.to_csv(out_dir / "rq3_vehicle_by_category_crosstab.csv")

    sc_sub = exploded[
        exploded["incident_category"].isin(["Stall / Mechanical Failure", "Active Collision"])
        & (exploded["vehicle_categories"] != "Unknown")
    ]
    ct_sc = pd.crosstab(sc_sub["vehicle_categories"], sc_sub["incident_category"])
    chi2, p_val, dof, _ = stats.chi2_contingency(ct_sc)
    n_obs = ct_sc.to_numpy().sum()
    min_dim = min(ct_sc.shape[0] - 1, ct_sc.shape[1] - 1)
    cramers_v = np.sqrt(chi2 / (n_obs * min_dim)) if n_obs > 0 and min_dim > 0 else np.nan

    stat_df = pd.DataFrame([
        {"chi2": chi2, "p_value": p_val, "dof": dof, "cramers_v": cramers_v, "n_vehicle_mentions": int(n_obs)}
    ])
    stat_df.to_csv(out_dir / "rq3_stall_vs_collision_chi2.csv", index=False)
    logger.info(f"[RQ3] Stalls vs Collisions vehicle chi2={chi2:.2f} (p={p_val:.3e}), Cramer's V={cramers_v:.3f}")


def main() -> None:
    """Load the integrated data and write all research-question tables."""
    configure_logging()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    df = load_integrated_data(INPUT_PATH)
    analyze_rq1_temporal(df, OUTPUT_DIR)
    analyze_rq2_density(df, OUTPUT_DIR)
    analyze_rq3_incidents(df, OUTPUT_DIR)
    logger.info(f"All RQ tables saved to: {OUTPUT_DIR.relative_to(ROOT)}")


if __name__ == "__main__":
    main()