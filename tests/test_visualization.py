"""Regression tests for the Long Test 4 defect: figures assumed exactly 14 LGUs."""

import matplotlib

matplotlib.use("Agg")

import pandas as pd
import pytest

import visualization


def _tables(n_cities: int) -> dict[str, pd.DataFrame]:
    cities = pd.DataFrame(
        {
            "City": [f"City{i}" for i in range(n_cities)],
            "incidents": [100 + 10 * i for i in range(n_cities)],
            "density_per_km2": [10000 + 1500 * i for i in range(n_cities)],
            "incidents_per_100k_pop": [20.0 + 3 * i for i in range(n_cities)],
            "residual_rate_per_100k": [float(i) for i in range(n_cities)],
        }
    )
    correlations = pd.DataFrame(
        {
            "metric": ["pearson_r_rate_vs_density", "spearman_rho_rate_vs_density"],
            "stat": [0.1, 0.2],
            "p_value": [0.5, 0.4],
            "n_cities": [n_cities, n_cities],
        }
    )
    return {"rq2_city_density_rates": cities, "rq2_correlation_summary": correlations}


@pytest.fixture
def figure_dir(tmp_path, monkeypatch):
    monkeypatch.setattr(visualization, "FIGURE_DIR", tmp_path)
    return tmp_path


@pytest.mark.parametrize("n_cities", [13, 14, 15])
def test_q2_scatter_works_for_any_number_of_matched_lgus(figure_dir, n_cities):
    visualization._plot_q2_density_scatter(_tables(n_cities))
    assert (figure_dir / visualization.CORE_FIGURES[4]).stat().st_size > 0


def test_q2_scatter_rejects_inconsistent_city_counts(figure_dir):
    tables = _tables(13)
    tables["rq2_correlation_summary"]["n_cities"] = 14
    with pytest.raises(ValueError, match="13 LGUs"):
        visualization._plot_q2_density_scatter(tables)


def test_q3_composition_checks_against_actual_report_count(figure_dir):
    overall = pd.DataFrame(
        {
            "incident_category": visualization.INCIDENT_CATEGORIES,
            "count": [60, 30, 10],
            "pct": [60.0, 30.0, 10.0],
        }
    )
    visualization._plot_q3_incident_composition(overall, total_reports=100)
    with pytest.raises(ValueError, match="sums to 100"):
        visualization._plot_q3_incident_composition(overall, total_reports=17312)
