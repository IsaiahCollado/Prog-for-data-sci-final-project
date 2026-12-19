"""Generate the agreed research-question figures from the project outputs."""

import logging
from pathlib import Path
import struct

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.patches import Patch, Rectangle
import numpy as np
import pandas as pd

from analysis import classify_incident_type, extract_vehicle_categories, load_integrated_data
from logging_config import configure_logging

logger = logging.getLogger(__name__)


ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "processed" / "integrated_dataset.csv"
TABLE_DIR = ROOT / "outputs" / "tables"
FIGURE_DIR = ROOT / "outputs" / "figures"
APPENDIX_DIR = FIGURE_DIR / "appendix"

CORE_FIGURES = (
    "q1_hour_day_heatmap.png",
    "q1_weekday_weekend_hourly.png",
    "q1_city_hourly_profiles.png",
    "q1_rush_vs_offpeak.png",
    "q2_density_vs_rate.png",
    "q2_density_residuals.png",
    "q2_incident_locations.png",
    "q3_incident_type_composition.png",
    "q3_vehicle_category_composition.png",
)
APPENDIX_FIGURES = (
    "q2_city_count_vs_rate_rank.png",
    "q3_stall_hour_vehicle_heatmap.png",
)

DAYS_OF_WEEK = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
]
HOURS = list(range(24))
RUSH_HOUR_BINS = (6, 7, 8, 16, 17, 18)
VEHICLE_CATEGORIES = [
    "Motorcycle",
    "Other Vehicle",
    "Private Car / SUV / AUV / Van / Taxi",
    "Public Utility / Bus / Jeep",
    "Truck / Heavy & Cargo",
    "Unknown",
]
INCIDENT_CATEGORIES = [
    "Active Collision",
    "Stall / Mechanical Failure",
    "Other / Non-Collision",
]
COLORS = {
    "Active Collision": "#2673a6",
    "Stall / Mechanical Failure": "#e18a32",
    "Other / Non-Collision": "#8f9b9f",
    "Rush Hour": "#d97935",
    "Off-Peak": "#477c9d",
    "Weekday": "#2673a6",
    "Weekend": "#e18a32",
}


def _read_tables() -> dict[str, pd.DataFrame]:
    """Read the seven summary CSVs from ``outputs/tables`` into a dict by name."""
    names = (
        "rq1_chi2_tests",
        "rq1_city_time_day_summary",
        "rq1_hourly_profile",
        "rq2_city_density_rates",
        "rq2_correlation_summary",
        "rq3_overall_proportions",
        "rq3_vehicle_by_category_crosstab",
    )
    return {name: pd.read_csv(TABLE_DIR / f"{name}.csv") for name in names}


def _load_q1_data() -> tuple[pd.DataFrame, pd.DataFrame, int]:
    """Return (all rows, time-valid rows, count of missing-time rows) for Q1.
    
    Raises ``ValueError`` if no row has a usable time or the exclusion counts disagree."""
    data = load_integrated_data(DATA_PATH)
    missing_time_rows = int(data["hour"].isna().sum())
    valid_time = data.dropna(
        subset=["hour", "minute", "second", "dt_date"]
    ).copy()
    valid_time["calendar_date"] = valid_time["dt_date"].dt.normalize()
    valid_time["day_of_week"] = valid_time["dt_date"].dt.day_name()
    valid_time["day_type"] = np.where(
        valid_time["dt_date"].dt.day_of_week >= 5, "Weekend", "Weekday"
    )

    excluded_rows = len(data) - len(valid_time)
    if valid_time.empty:
        raise ValueError("Q1 found no time-valid reports; check the integrated dataset.")
    if excluded_rows != missing_time_rows:
        raise ValueError(
            f"Q1 excluded {excluded_rows} rows but {missing_time_rows} rows have a missing "
            "time; some rows must have an unusable date."
        )

    observed_dates = valid_time[["calendar_date", "day_type"]].drop_duplicates()
    date_counts = observed_dates["day_type"].value_counts().to_dict()
    if not {"Weekday", "Weekend"} <= set(date_counts):
        raise ValueError(f"Q1 needs both weekday and weekend dates; observed {date_counts}")
    return data, valid_time, missing_time_rows


def _format_p_value(value: float) -> str:
    """Format a p-value for a figure label: scientific below 0.001, else fixed."""
    if value < 0.001:
        return f"{value:.2e}"
    if value < 0.01:
        return f"{value:.5f}"
    return f"{value:.4f}"


def _save_figure(fig: plt.Figure, directory: Path, filename: str) -> None:
    """Save a figure as a 300 dpi PNG in ``directory`` and close it."""
    fig.savefig(directory / filename, dpi=300, bbox_inches="tight")
    plt.close(fig)


def _rush_bin_legend() -> Patch:
    """Return the legend patch that explains the outlined rush-hour bins."""
    return Patch(
        facecolor="#f4d6c4",
        edgecolor="#d97935",
        label="Rush-hour hour bins (06–08, 16–18)",
    )


def _outline_rush_bins(ax: plt.Axes, row_count: int) -> None:
    """Outline the rush-hour columns of a heatmap with dashed rectangles."""
    for hour in RUSH_HOUR_BINS:
        ax.add_patch(
            Rectangle(
                (hour - 0.5, -0.5),
                1,
                row_count,
                fill=False,
                edgecolor="white",
                linewidth=1.2,
                linestyle="--",
            )
        )


def _shade_rush_periods(ax: plt.Axes) -> None:
    """Shade the morning and evening rush windows on a line plot."""
    ax.axvspan(5.5, 8.5, color="#e18a32", alpha=0.12, zorder=0)
    ax.axvspan(15.5, 18.5, color="#e18a32", alpha=0.12, zorder=0)


def _plot_q1_heatmap(valid_time: pd.DataFrame) -> None:
    """Draw the weekday-by-hour heatmap of average reports per observed date."""
    date_counts = (
        valid_time[["calendar_date", "day_of_week"]]
        .drop_duplicates()
        .groupby("day_of_week")["calendar_date"]
        .nunique()
        .reindex(DAYS_OF_WEEK)
    )
    hourly_counts = (
        valid_time.groupby(["day_of_week", "hour"])
        .size()
        .unstack(fill_value=0)
        .reindex(index=DAYS_OF_WEEK, columns=HOURS, fill_value=0)
    )
    per_date = hourly_counts.div(date_counts, axis=0)
    day_type_dates = (
        valid_time[["calendar_date", "day_type"]].drop_duplicates()["day_type"].value_counts()
    )

    fig, ax = plt.subplots(figsize=(13, 5.5))
    image = ax.imshow(per_date, aspect="auto", cmap="YlOrRd", interpolation="nearest")
    _outline_rush_bins(ax, len(DAYS_OF_WEEK))
    ax.set_xticks(HOURS)
    ax.set_xticklabels([f"{hour:02d}" for hour in HOURS])
    ax.set_yticks(range(len(DAYS_OF_WEEK)), DAYS_OF_WEEK)
    ax.set_xlabel("Hour of day")
    ax.set_ylabel("Day of week")
    ax.set_title("Average reported incidents by hour and day of week")
    colorbar = fig.colorbar(image, ax=ax, pad=0.02)
    colorbar.set_label("Reports per observed date")
    ax.legend(handles=[_rush_bin_legend()], loc="upper left", bbox_to_anchor=(1.02, 1))
    fig.text(
        0.01,
        0.01,
        f"{len(valid_time):,} time-valid reports; {int(day_type_dates.get('Weekday', 0))} observed "
        f"weekdays and {int(day_type_dates.get('Weekend', 0))} observed weekend dates. "
        "Rush classification also includes reports exactly at 09:00:00 and 19:00:00.",
        fontsize=8,
    )
    _save_figure(fig, FIGURE_DIR, CORE_FIGURES[0])


def _plot_q1_day_type_hourly(valid_time: pd.DataFrame, excluded_rows: int) -> None:
    """Draw weekday and weekend hourly averages, normalized by observed dates."""
    date_counts = (
        valid_time[["calendar_date", "day_type"]]
        .drop_duplicates()
        .groupby("day_type")["calendar_date"]
        .nunique()
    )
    counts = (
        valid_time.groupby(["day_type", "hour"])
        .size()
        .unstack(fill_value=0)
        .reindex(index=["Weekday", "Weekend"], columns=HOURS, fill_value=0)
    )
    averages = counts.div(date_counts.reindex(counts.index), axis=0)

    fig, ax = plt.subplots(figsize=(11, 5))
    for day_type in ("Weekday", "Weekend"):
        ax.plot(
            HOURS,
            averages.loc[day_type],
            marker="o",
            markersize=3.5,
            linewidth=2,
            color=COLORS[day_type],
            label=f"{day_type} ({date_counts[day_type]} dates)",
        )
    _shade_rush_periods(ax)
    ax.set_xticks(HOURS, [f"{hour:02d}" for hour in HOURS])
    ax.set_xlabel("Hour of day")
    ax.set_ylabel("Average reports per observed date")
    ax.set_title("Hourly reports on weekdays and weekends")
    ax.grid(axis="y", alpha=0.25)
    ax.legend(frameon=False)
    fig.text(
        0.01,
        0.01,
        f"Q1 excludes all {excluded_rows} rows with missing/unusable time or date. "
        "Shaded bins show 06:00–08:59 and 16:00–18:59; the period-based analysis "
        "also classifies exact 09:00:00 and 19:00:00 as rush hour.",
        fontsize=8,
    )
    _save_figure(fig, FIGURE_DIR, CORE_FIGURES[1])


def _top_q1_cities(valid_time: pd.DataFrame) -> list[str]:
    """Return the five cities with the most time-valid reports, excluding ``Unknown``."""
    counts = valid_time.loc[valid_time["City"] != "Unknown", "City"].value_counts()
    return counts.head(5).index.tolist()


def _plot_q1_city_profiles(valid_time: pd.DataFrame) -> list[str]:
    """Draw hourly profiles for the top five cities and return their names."""
    cities = _top_q1_cities(valid_time)
    observed_dates = valid_time["calendar_date"].nunique()
    counts = (
        valid_time[valid_time["City"].isin(cities)]
        .groupby(["City", "hour"])
        .size()
        .unstack(fill_value=0)
        .reindex(index=cities, columns=HOURS, fill_value=0)
    )
    rates = counts / observed_dates

    fig, axes = plt.subplots(3, 2, figsize=(12, 9), sharex=True, sharey=True)
    for index, ax in enumerate(axes.flat):
        if index >= len(cities):
            ax.set_visible(False)
            continue
        city = cities[index]
        ax.plot(HOURS, rates.loc[city], color="#2673a6", linewidth=1.8)
        _shade_rush_periods(ax)
        ax.set_title(city)
        ax.set_xticks([0, 4, 8, 12, 16, 20, 23], ["00", "04", "08", "12", "16", "20", "23"])
        ax.grid(axis="y", alpha=0.2)
    for ax in axes[:, 0]:
        ax.set_ylabel("Reports / observed date")
    for ax in axes[-1, :]:
        ax.set_xlabel("Hour of day")
    fig.suptitle("Hourly profiles for the five highest-report cities", y=0.99)
    fig.text(
        0.01,
        0.01,
        "Cities selected by time-valid report count; smaller cities are omitted because "
        f"their hourly profiles are sparse. Shared y-axis; rates use all {observed_dates} observed dates.",
        fontsize=8,
    )
    fig.tight_layout(rect=(0, 0.04, 1, 0.96))
    _save_figure(fig, FIGURE_DIR, CORE_FIGURES[2])
    return cities


def _plot_q1_rush_comparison(
    tables: dict[str, pd.DataFrame], top_cities: list[str], missing_time_rows: int
) -> None:
    """Draw rush vs off-peak rates per exposure hour, by day type and by top city."""
    summary = tables["rq1_city_time_day_summary"]
    day_counts = (
        summary.groupby(["day_type", "period_type"], as_index=False)
        .agg(incident_count=("incident_count", "sum"))
    )
    day_exposure = (
        summary[["day_type", "period_type", "window_hours"]]
        .drop_duplicates()
        .groupby(["day_type", "period_type"], as_index=False)["window_hours"]
        .sum()
    )
    day_rates = day_counts.merge(day_exposure, on=["day_type", "period_type"])
    day_rates["reports_per_hour"] = day_rates["incident_count"] / day_rates["window_hours"]

    city_rates = (
        summary.groupby(["City", "period_type"], as_index=False)
        .agg(incident_count=("incident_count", "sum"), window_hours=("window_hours", "sum"))
    )
    city_rates["reports_per_hour"] = city_rates["incident_count"] / city_rates["window_hours"]
    city_rates = city_rates[city_rates["City"].isin(top_cities)]

    tests = tables["rq1_chi2_tests"].set_index("test")
    day_test = tests.loc["day_type_vs_period_type"]
    city_test = tests.loc["city_vs_period_type"]

    fig, (day_ax, city_ax) = plt.subplots(
        1, 2, figsize=(13, 6), gridspec_kw={"width_ratios": [0.85, 1.5]}
    )
    x = np.arange(2)
    width = 0.34
    for offset, period in ((-width / 2, "Rush Hour"), (width / 2, "Off-Peak")):
        values = (
            day_rates[day_rates["period_type"] == period]
            .set_index("day_type")["reports_per_hour"]
            .reindex(["Weekday", "Weekend"])
        )
        bars = day_ax.bar(
            x + offset,
            values,
            width,
            color=COLORS[period],
            label=period,
        )
        day_ax.bar_label(bars, fmt="%.3f", padding=2, fontsize=8)
    day_ax.set_xticks(x, ["Weekday", "Weekend"])
    day_ax.set_ylabel("Reported incidents per exposure hour")
    day_ax.set_title(
        f"Day type × period\nχ²={day_test['chi2']:.2f}, p={_format_p_value(day_test['p_value'])}"
    )
    day_ax.legend(frameon=False)
    day_ax.grid(axis="y", alpha=0.2)

    y = np.arange(len(top_cities))
    height = 0.35
    for offset, period in ((-height / 2, "Rush Hour"), (height / 2, "Off-Peak")):
        values = (
            city_rates[city_rates["period_type"] == period]
            .set_index("City")["reports_per_hour"]
            .reindex(top_cities)
        )
        city_ax.barh(
            y + offset,
            values,
            height,
            color=COLORS[period],
            label=period,
        )
    city_ax.set_yticks(y, top_cities)
    city_ax.invert_yaxis()
    city_ax.set_xlabel("Reported incidents per exposure hour")
    city_ax.set_title(
        f"Top five cities × period\nχ²={city_test['chi2']:.2f}, "
        f"p={_format_p_value(city_test['p_value'])}"
    )
    city_ax.legend(frameon=False)
    city_ax.grid(axis="x", alpha=0.2)

    fig.suptitle("Rush-hour versus off-peak report rates", y=1.02)
    fig.text(
        0.01,
        0.01,
        f"Rush windows: 06:00:00–09:00:00 and 16:00:00–19:00:00, including exact "
        f"09:00:00/19:00:00 endpoints. Off-peak and rush rates use 18 and 6 exposure "
        f"hours per day, respectively. Both tests exclude {missing_time_rows} missing-time rows; "
        "the city test follows the existing analysis subset (cities with at least five reports).",
        fontsize=8,
    )
    fig.tight_layout(rect=(0, 0.055, 1, 0.94))
    _save_figure(fig, FIGURE_DIR, CORE_FIGURES[3])


def _plot_q2_density_scatter(tables: dict[str, pd.DataFrame]) -> None:
    """Draw density vs incidents per 100,000 with correlations; raises if table sizes disagree."""
    cities = tables["rq2_city_density_rates"].copy()
    correlations = tables["rq2_correlation_summary"].set_index("metric")
    pearson = correlations.loc["pearson_r_rate_vs_density"]
    spearman = correlations.loc["spearman_rho_rate_vs_density"]
    n_cities = len(cities)
    if int(pearson["n_cities"]) != n_cities or int(spearman["n_cities"]) != n_cities:
        raise ValueError(
            f"Q2 city table has {n_cities} LGUs but the correlation summary reports "
            f"{int(pearson['n_cities'])} and {int(spearman['n_cities'])}."
        )

    low_count = cities["incidents"] < 30
    fig, ax = plt.subplots(figsize=(10, 7))
    ax.scatter(
        cities.loc[~low_count, "density_per_km2"],
        cities.loc[~low_count, "incidents_per_100k_pop"],
        s=54,
        color="#2673a6",
        alpha=0.85,
        edgecolor="white",
        linewidth=0.5,
        label="30 or more reports",
        zorder=3,
    )
    ax.scatter(
        cities.loc[low_count, "density_per_km2"],
        cities.loc[low_count, "incidents_per_100k_pop"],
        s=64,
        facecolors="none",
        edgecolors="#d97935",
        linewidth=1.8,
        label="Fewer than 30 reports",
        zorder=4,
    )
    label_offsets = {
        "Makati": (5, 5),
        "Parañaque": (5, 10),
        "Valenzuela": (5, -12),
        "Malabon": (-8, 12),
        "Navotas": (8, -13),
        "Taguig": (8, 13),
    }
    for _, row in cities.iterrows():
        ax.annotate(
            row["City"],
            (row["density_per_km2"], row["incidents_per_100k_pop"]),
            xytext=label_offsets.get(row["City"], (4, 4)),
            textcoords="offset points",
            fontsize=7,
        )
    ax.set_xscale("log")
    ax.set_xlabel("Population density (people per km², logarithmic scale)")
    ax.set_ylabel("Reported incidents per 100,000 residents")
    ax.set_title(f"Population density and reported incident rates across {n_cities} matched LGUs")
    ax.text(
        0.03,
        0.73,
        f"Pearson r = {pearson['stat']:.3f} (p = {_format_p_value(pearson['p_value'])})\n"
        f"Spearman ρ = {spearman['stat']:.3f} (p = {_format_p_value(spearman['p_value'])})\n"
        "Correlations calculated on untransformed density",
        transform=ax.transAxes,
        va="top",
        bbox={"boxstyle": "round,pad=0.4", "facecolor": "white", "alpha": 0.9},
    )
    ax.grid(which="both", alpha=0.2)
    ax.legend(frameon=False, loc="upper right")
    fig.text(
        0.01,
        0.01,
        f"{int(low_count.sum())} LGUs have fewer than 30 reports. Rate denominators use 2024 resident population; "
        "small-count rates are especially unstable.",
        fontsize=8,
    )
    _save_figure(fig, FIGURE_DIR, CORE_FIGURES[4])


def _plot_q2_residuals(cities: pd.DataFrame) -> None:
    """Draw each city's observed-minus-predicted rate from the density model."""
    ordered = cities.sort_values("residual_rate_per_100k")
    colors = [
        "#d97935" if value > 0 else "#477c9d"
        for value in ordered["residual_rate_per_100k"]
    ]
    fig, ax = plt.subplots(figsize=(10, 7))
    bars = ax.barh(
        ordered["City"],
        ordered["residual_rate_per_100k"],
        color=colors,
        height=0.72,
    )
    ax.axvline(0, color="#333333", linewidth=0.9)
    for bar, value in zip(bars, ordered["residual_rate_per_100k"]):
        offset = 5 if value >= 0 else -5
        ax.annotate(
            f"{value:+.1f}",
            (value, bar.get_y() + bar.get_height() / 2),
            xytext=(offset, 0),
            textcoords="offset points",
            va="center",
            ha="left" if value >= 0 else "right",
            fontsize=8,
        )
    ax.set_xlabel("Observed − predicted reports per 100,000 residents")
    ax.set_title("Descriptive residuals from the existing linear-density model")
    ax.grid(axis="x", alpha=0.2)
    fig.text(
        0.01,
        0.01,
        "Residuals are descriptive deviations from a linear model using population density; "
        "they are not risk-adjusted estimates. Makati and Mandaluyong may be affected by "
        "daytime populations, offices, malls, and major road corridors.",
        fontsize=8,
    )
    _save_figure(fig, FIGURE_DIR, CORE_FIGURES[5])


def _plot_q2_location_map(data: pd.DataFrame) -> None:
    """Plot report coordinates by accuracy, skipping (0, 0) placeholders; raises if none remain."""
    coordinates = data.dropna(subset=["Latitude", "Longitude"]).copy()
    if len(coordinates) != len(data):
        raise ValueError(
            "The integrated dataset is expected to contain coordinates for every report; "
            f"{len(data) - len(coordinates)} rows have missing coordinates."
        )
    placeholder_coordinates = coordinates["Latitude"].eq(0) & coordinates["Longitude"].eq(0)
    invalid_coordinate_count = int(placeholder_coordinates.sum())
    coordinates = coordinates.loc[~placeholder_coordinates].copy()
    if len(coordinates) == 0:
        raise ValueError("No report coordinates are available for the location figure.")

    high_accuracy = coordinates["High_Accuracy"].eq(1)
    fig, ax = plt.subplots(figsize=(8, 8))
    ax.scatter(
        coordinates.loc[~high_accuracy, "Longitude"],
        coordinates.loc[~high_accuracy, "Latitude"],
        s=8,
        color="#7f8c8d",
        alpha=0.35,
        linewidths=0,
        label=f"Lower accuracy (n={int((~high_accuracy).sum()):,})",
    )
    ax.scatter(
        coordinates.loc[high_accuracy, "Longitude"],
        coordinates.loc[high_accuracy, "Latitude"],
        s=8,
        color="#2673a6",
        alpha=0.38,
        linewidths=0,
        label=f"High accuracy (n={int(high_accuracy.sum()):,})",
    )
    latitude = coordinates["Latitude"].to_numpy()
    longitude = coordinates["Longitude"].to_numpy()
    latitude_center = float(np.mean(latitude))
    longitude_center = float(np.mean(longitude))
    lat_pad = (float(latitude.max()) - float(latitude.min())) * 0.04
    lon_pad = (float(longitude.max()) - float(longitude.min())) * 0.04
    ax.set_xlim(float(longitude.min()) - lon_pad, float(longitude.max()) + lon_pad)
    ax.set_ylim(float(latitude.min()) - lat_pad, float(latitude.max()) + lat_pad)
    ax.set_aspect(1 / np.cos(np.deg2rad(latitude_center)))
    ax.set_xlabel("Longitude (°E)")
    ax.set_ylabel("Latitude (°N)")
    ax.set_title(f"Reported incident locations (n={len(coordinates):,})")
    ax.grid(alpha=0.2)
    ax.legend(frameon=True, loc="best")
    fig.text(
        0.01,
        0.01,
        f"Point locations from integrated_dataset.csv; {invalid_coordinate_count} (0,0) "
        "placeholder coordinates omitted. Color indicates High_Accuracy. "
        "This shows the distribution of reported locations, not exposure or risk.",
        fontsize=8,
    )
    _save_figure(fig, FIGURE_DIR, CORE_FIGURES[6])


def _plot_q3_incident_composition(overall: pd.DataFrame, total_reports: int) -> None:
    """Draw the stacked bar of incident categories; raises if counts differ from ``total_reports``."""
    counts = overall.set_index("incident_category")["count"].reindex(INCIDENT_CATEGORIES)
    percentages = overall.set_index("incident_category")["pct"].reindex(INCIDENT_CATEGORIES)
    if counts.isna().any() or int(counts.sum()) != total_reports:
        raise ValueError(
            f"Q3 incident composition sums to {counts.sum()} but the integrated data "
            f"has {total_reports} reports."
        )

    fig, ax = plt.subplots(figsize=(12, 2.8))
    left = 0
    for category in INCIDENT_CATEGORIES:
        count = int(counts[category])
        pct = float(percentages[category])
        ax.barh(
            ["All reports"],
            [count],
            left=left,
            color=COLORS[category],
            label=category,
            height=0.55,
        )
        if count > 900:
            ax.text(
                left + count / 2,
                0,
                f"{count:,}\n{pct:.1f}%",
                ha="center",
                va="center",
                color="white",
                fontsize=10,
                fontweight="bold",
            )
        else:
            ax.annotate(
                f"{count:,} ({pct:.1f}%)",
                (left + count + 40, 0),
                va="center",
                fontsize=8,
            )
        left += count
    ax.set_xlim(0, int(counts.sum()) * 1.13)
    ax.set_xlabel("Reported incidents")
    ax.set_yticks([])
    ax.set_title(f"Overall incident-category composition (n={total_reports:,})")
    ax.legend(ncol=3, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.28))
    ax.grid(axis="x", alpha=0.18)
    fig.tight_layout()
    _save_figure(fig, FIGURE_DIR, CORE_FIGURES[7])


def _plot_q3_vehicle_composition(vehicle_table: pd.DataFrame) -> None:
    """Draw incident composition per vehicle group; raises if labels differ from the agreed ones."""
    counts = vehicle_table.set_index("vehicle_categories")
    if set(counts.index) != set(VEHICLE_CATEGORIES):
        raise ValueError(
            "Vehicle categories differ from the agreed summary labels: "
            f"{sorted(counts.index)}"
        )
    if set(INCIDENT_CATEGORIES) != set(counts.columns):
        raise ValueError(
            "Incident columns differ from the agreed Q3 summary labels: "
            f"{list(counts.columns)}"
        )
    counts = counts.reindex(VEHICLE_CATEGORIES)[INCIDENT_CATEGORIES].astype(int)
    totals = counts.sum(axis=1)
    stall_share = counts["Stall / Mechanical Failure"] / totals
    order = stall_share.sort_values(ascending=False).index.tolist()
    counts = counts.loc[order]
    totals = totals.loc[order]
    percentages = counts.div(totals, axis=0) * 100

    fig, ax = plt.subplots(figsize=(13, 7))
    left = np.zeros(len(order))
    y = np.arange(len(order))
    for category in INCIDENT_CATEGORIES:
        values = percentages[category].to_numpy()
        ax.barh(
            y,
            values,
            left=left,
            color=COLORS[category],
            label=category,
            height=0.7,
        )
        for index, (start, width) in enumerate(zip(left, values)):
            if width >= 8:
                ax.text(
                    start + width / 2,
                    index,
                    f"{width:.1f}%",
                    ha="center",
                    va="center",
                    color="white",
                    fontsize=8,
                    fontweight="bold",
                )
        left += values
    ax.set_yticks(
        y,
        [f"{category}  (n={int(totals[category]):,} mentions)" for category in order],
    )
    ax.invert_yaxis()
    ax.set_xlim(0, 100)
    ax.set_xlabel("Share of vehicle mentions within category")
    ax.set_title("Incident composition by vehicle category, ordered by stall share")
    ax.legend(ncol=3, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.1))
    ax.grid(axis="x", alpha=0.2)
    fig.text(
        0.01,
        0.01,
        "Counts are vehicle mentions; a report can contribute to multiple categories. "
        "Public Utility / Bus / Jeep is the existing combined group, not bus-only. "
        f"All {len(order)} table categories are retained (each has at least {int(totals.min()):,} "
        "mentions); Unknown is shown separately.",
        fontsize=8,
    )
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    _save_figure(fig, FIGURE_DIR, CORE_FIGURES[8])


def _plot_appendix_rank_comparison(cities: pd.DataFrame) -> None:
    """Draw each city's rank by raw count against its rank by rate per 100,000."""
    ranked = cities.copy()
    ranked["count_rank"] = ranked["incidents"].rank(method="min", ascending=False).astype(int)
    ranked["rate_rank"] = (
        ranked["incidents_per_100k_pop"].rank(method="min", ascending=False).astype(int)
    )
    ranked = ranked.sort_values("count_rank")

    fig, ax = plt.subplots(figsize=(9, 7))
    for y, (_, row) in enumerate(ranked.iterrows()):
        ax.plot(
            [row["count_rank"], row["rate_rank"]],
            [y, y],
            color="#aab4b8",
            linewidth=1.3,
            zorder=1,
        )
        ax.scatter(row["count_rank"], y, color="#2673a6", s=32, zorder=2)
        ax.scatter(row["rate_rank"], y, color="#e18a32", s=32, zorder=2)
    ax.set_yticks(range(len(ranked)), ranked["City"])
    ax.invert_yaxis()
    ax.set_xticks(range(1, len(ranked) + 1))
    ax.set_xlabel("Rank (1 = highest)")
    ax.set_title("City ranking by raw report count versus population rate")
    ax.grid(axis="x", alpha=0.2)
    ax.legend(
        handles=[
            plt.Line2D([0], [0], marker="o", linestyle="", color="#2673a6", label="Raw report count"),
            plt.Line2D([0], [0], marker="o", linestyle="", color="#e18a32", label="Reports per 100,000"),
        ],
        frameon=False,
        loc="upper left",
        bbox_to_anchor=(1.02, 1),
    )
    fig.text(
        0.01,
        0.01,
        f"Matched LGUs only (n={len(ranked)}). The rank comparison illustrates the effect of using a population denominator.",
        fontsize=8,
    )
    _save_figure(fig, APPENDIX_DIR, APPENDIX_FIGURES[0])


def _plot_appendix_stall_heatmap(data: pd.DataFrame, vehicle_table: pd.DataFrame) -> None:
    """Draw stall-report vehicle mentions by hour of day and vehicle group."""
    work = data.copy()
    work["incident_category"] = work["Type"].apply(classify_incident_type)
    work = work[
        (work["incident_category"] == "Stall / Mechanical Failure")
        & work["hour"].notna()
    ].copy()
    work["vehicle_categories"] = work["Involved"].apply(extract_vehicle_categories)
    exploded = work.explode("vehicle_categories")
    category_order = vehicle_table["vehicle_categories"].tolist()
    counts = (
        exploded.groupby(["hour", "vehicle_categories"])
        .size()
        .unstack(fill_value=0)
        .reindex(index=HOURS, columns=category_order, fill_value=0)
    )

    fig, ax = plt.subplots(figsize=(14, 8))
    image = ax.imshow(counts, aspect="auto", cmap="YlOrRd", interpolation="nearest")
    tick_labels = [
        category.replace("Private Car / SUV", "Private Car /\nSUV")
        .replace("Public Utility / Bus", "Public Utility /\nBus")
        for category in category_order
    ]
    ax.set_xticks(range(len(category_order)), tick_labels, rotation=12, ha="right")
    ax.tick_params(axis="x", labelsize=9)
    ax.set_yticks(HOURS, [f"{hour:02d}:00" for hour in HOURS])
    ax.set_xlabel("Vehicle category")
    ax.set_ylabel("Hour of day")
    ax.set_title("Stall / mechanical-failure vehicle mentions by hour")
    colorbar = fig.colorbar(image, ax=ax, pad=0.02)
    colorbar.set_label("Vehicle mentions")
    fig.text(
        0.01,
        0.01,
        f"Counts are mentions in time-valid stall reports (n={len(work):,} reports before "
        "exploding multi-vehicle records). Rows without usable time cannot be assigned an hour.",
        fontsize=8,
    )
    fig.subplots_adjust(bottom=0.28)
    _save_figure(fig, APPENDIX_DIR, APPENDIX_FIGURES[1])


def validate_figures() -> list[Path]:
    """Check every expected PNG exists, is not empty, and is large enough; return the paths."""
    expected = [FIGURE_DIR / name for name in CORE_FIGURES] + [
        APPENDIX_DIR / name for name in APPENDIX_FIGURES
    ]
    for path in expected:
        if not path.is_file():
            raise FileNotFoundError(f"Expected figure was not generated: {path}")
        if path.stat().st_size == 0:
            raise ValueError(f"Generated figure is empty: {path}")
        with path.open("rb") as figure_file:
            header = figure_file.read(24)
        if header[:8] != b"\x89PNG\r\n\x1a\n":
            raise ValueError(f"Figure is not a PNG image: {path}")
        width, height = struct.unpack(">II", header[16:24])
        if width < 1000 or height < 500:
            raise ValueError(
                f"Figure resolution is below the expected output size: {path} "
                f"({width}x{height})."
            )
    return expected


def main() -> None:
    """Read the saved tables, draw all figures and check the PNG files."""
    configure_logging()
    FIGURE_DIR.mkdir(parents=True, exist_ok=True)
    APPENDIX_DIR.mkdir(parents=True, exist_ok=True)
    tables = _read_tables()
    data, valid_time, missing_time_rows = _load_q1_data()

    _plot_q1_heatmap(valid_time)
    _plot_q1_day_type_hourly(valid_time, missing_time_rows)
    top_cities = _plot_q1_city_profiles(valid_time)
    _plot_q1_rush_comparison(tables, top_cities, missing_time_rows)

    cities = tables["rq2_city_density_rates"]
    _plot_q2_density_scatter(tables)
    _plot_q2_residuals(cities)
    _plot_q2_location_map(data)

    _plot_q3_incident_composition(tables["rq3_overall_proportions"], len(data))
    _plot_q3_vehicle_composition(tables["rq3_vehicle_by_category_crosstab"])

    _plot_appendix_rank_comparison(cities)
    _plot_appendix_stall_heatmap(data, tables["rq3_vehicle_by_category_crosstab"])

    figures = validate_figures()
    logger.info("Generated and validated %d PNG figures:", len(figures))
    for path in figures:
        logger.info("  %s (%s bytes)", path.relative_to(ROOT), f"{path.stat().st_size:,}")


if __name__ == "__main__":
    main()
