"""Tests that each validation rule passes on good data and raises on bad data."""

import pandas as pd
import pytest

from acquisition import DataValidationError
from validation import validate_integrated, validate_lgu, validate_traffic


def test_valid_traffic_passes(traffic_df):
    validate_traffic(traffic_df)


def test_too_many_duplicates_fail(traffic_df):
    duplicated = pd.concat([traffic_df, traffic_df.iloc[:10]], ignore_index=True)
    with pytest.raises(DataValidationError, match="duplicate"):
        validate_traffic(duplicated)


def test_too_many_missing_cities_fail(traffic_df):
    traffic_df.loc[:20, "City"] = None
    with pytest.raises(DataValidationError, match="missing values in City"):
        validate_traffic(traffic_df)


def test_unparseable_dates_fail(traffic_df):
    traffic_df.loc[:5, "Date"] = "not a date"
    with pytest.raises(DataValidationError, match="dates"):
        validate_traffic(traffic_df)


def test_coordinates_outside_metro_manila_fail(traffic_df):
    traffic_df.loc[0, ["Latitude", "Longitude"]] = [35.0, 139.0]
    with pytest.raises(DataValidationError, match="outside Metro Manila"):
        validate_traffic(traffic_df)


def test_many_placeholder_coordinates_fail(traffic_df):
    traffic_df.loc[:5, ["Latitude", "Longitude"]] = 0.0
    with pytest.raises(DataValidationError, match="placeholder"):
        validate_traffic(traffic_df)


def test_negative_lanes_blocked_fail(traffic_df):
    traffic_df.loc[0, "Lanes_Blocked"] = -1.0
    with pytest.raises(DataValidationError, match="negative"):
        validate_traffic(traffic_df)


def test_valid_lgu_passes(lgu_df):
    validate_lgu(lgu_df)


def test_duplicate_lgu_city_fails(lgu_df):
    lgu_df.loc[1, "City or municipality"] = "Makati"
    with pytest.raises(DataValidationError, match="Duplicate"):
        validate_lgu(lgu_df)


def test_inconsistent_density_fails(lgu_df):
    lgu_df.loc[0, "Density (per km2)"] = 90000
    with pytest.raises(DataValidationError, match="density"):
        validate_lgu(lgu_df)


def test_population_not_matching_total_fails(lgu_df):
    lgu_df.loc[2, "Population (2024)"] = 2000000
    with pytest.raises(DataValidationError, match="Total"):
        validate_lgu(lgu_df)


def _integrated(matched: list[bool]) -> pd.DataFrame:
    n = len(matched)
    return pd.DataFrame(
        {
            "City": ["Makati"] * n,
            "LGU_Matched": matched,
            "Population_2024": [300000.0] * n,
            "Area_km2": [10.0] * n,
            "Density_per_km2": [30000.0] * n,
        }
    )


def test_integrated_passes_with_few_unmatched():
    validate_integrated(_integrated([True] * 99 + [False]), expected_rows=100)


def test_integrated_row_count_change_fails():
    with pytest.raises(DataValidationError, match="expected 100"):
        validate_integrated(_integrated([True] * 99), expected_rows=100)


def test_integrated_too_many_unmatched_fails():
    with pytest.raises(DataValidationError, match="without LGU data"):
        validate_integrated(_integrated([True] * 80 + [False] * 20), expected_rows=100)


def test_integrated_missing_column_fails():
    with pytest.raises(DataValidationError, match="LGU_Matched"):
        validate_integrated(_integrated([True]).drop(columns=["LGU_Matched"]))
