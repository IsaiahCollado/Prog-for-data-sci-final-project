"""Invalid-input tests for the acquisition loaders."""

import pandas as pd
import pytest

from acquisition import (
    DataValidationError, check_numeric_columns, check_required_columns,
    load_lgu, load_traffic,
)


def test_load_traffic_accepts_valid_file(tmp_path, traffic_df):
    path = tmp_path / "traffic.csv"
    traffic_df.to_csv(path, index=False)
    assert len(load_traffic(path)) == len(traffic_df)


def test_missing_file_is_reported(tmp_path):
    with pytest.raises(DataValidationError, match="not found"):
        load_traffic(tmp_path / "nope.csv")


def test_empty_file_is_reported(tmp_path):
    path = tmp_path / "empty.csv"
    path.write_text("")
    with pytest.raises(DataValidationError, match="empty"):
        load_lgu(path)


def test_header_only_file_is_reported(tmp_path, lgu_df):
    path = tmp_path / "header_only.csv"
    lgu_df.iloc[0:0].to_csv(path, index=False)
    with pytest.raises(DataValidationError, match="no rows"):
        load_lgu(path)


def test_missing_required_column_names_the_column(tmp_path, traffic_df):
    path = tmp_path / "traffic.csv"
    traffic_df.drop(columns=["City"]).to_csv(path, index=False)
    with pytest.raises(DataValidationError, match="City"):
        load_traffic(path)


def test_non_numeric_column_is_rejected(tmp_path, lgu_df):
    path = tmp_path / "lgu.csv"
    lgu_df["Population (2024)"] = lgu_df["Population (2024)"].astype(str) + "k"
    lgu_df.to_csv(path, index=False)
    with pytest.raises(DataValidationError, match="numeric"):
        load_lgu(path)


def test_check_helpers_pass_on_good_frame():
    df = pd.DataFrame({"a": [1, 2], "b": [1.5, 2.5]})
    check_required_columns(df, ["a", "b"], "demo")
    check_numeric_columns(df, ["a", "b"], "demo")
