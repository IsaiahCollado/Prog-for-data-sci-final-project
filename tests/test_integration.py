"""Tests for merge_data: key columns, left merge, m:1 validation, row count."""

import pandas as pd
import pytest

from integration import merge_data


def _lgu() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "City or municipality": ["Makati", "Pasig"],
            "Population (2024)": [309770, 853050],
            "Density (per km2)": [17000, 18000],
        }
    )


def _traffic(cities: list[str]) -> pd.DataFrame:
    return pd.DataFrame({"City": cities, "Type": ["VEHICULAR ACCIDENT"] * len(cities)})


def test_matched_city_receives_lgu_values():
    merged = merge_data(_traffic(["Makati"]), _lgu())
    assert merged.loc[0, "Population_2024"] == 309770
    assert merged.loc[0, "Density_per_km2"] == 17000
    assert bool(merged.loc[0, "LGU_Matched"]) is True


def test_unknown_city_is_kept_with_blank_lgu_columns():
    merged = merge_data(_traffic(["Makati", "Unknown"]), _lgu())
    assert len(merged) == 2
    assert bool(merged.loc[1, "LGU_Matched"]) is False
    assert pd.isna(merged.loc[1, "Population_2024"])


def test_row_count_is_preserved_with_repeated_cities():
    traffic = _traffic(["Makati"] * 5 + ["Pasig"] * 3)
    assert len(merge_data(traffic, _lgu())) == len(traffic)


def test_duplicate_lgu_city_raises():
    lgu = pd.concat([_lgu(), _lgu().iloc[:1]], ignore_index=True)
    with pytest.raises(pd.errors.MergeError):
        merge_data(_traffic(["Makati"]), lgu)
