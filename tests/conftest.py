"""Put ``src/`` on the import path and provide small valid raw tables."""

import sys
from pathlib import Path

import pandas as pd
import pytest

SRC = Path(__file__).resolve().parents[1] / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from acquisition import LGU_COLUMNS, TRAFFIC_COLUMNS  # noqa: E402


@pytest.fixture
def traffic_df() -> pd.DataFrame:
    """A small valid raw traffic table with 100 distinct rows."""
    n = 100
    return pd.DataFrame(
        {
            "Date": ["2019-03-04"] * n,
            "Time": ["7:30 AM"] * n,
            "City": ["Makati"] * 50 + ["Pasig"] * 50,
            "Location": [f"EDSA {i}" for i in range(n)],
            "Latitude": [14.55] * n,
            "Longitude": [121.03] * n,
            "High_Accuracy": [1] * n,
            "Direction": ["NB"] * n,
            "Type": ["VEHICULAR ACCIDENT"] * n,
            "Lanes_Blocked": [1.0] * n,
            "Involved": ["CAR"] * n,
            "Tweet": ["alert"] * n,
            "Source": ["https://example.com"] * n,
        }
    )[TRAFFIC_COLUMNS]


@pytest.fixture
def lgu_df() -> pd.DataFrame:
    """A small valid raw LGU table: two cities plus the aggregate Total row."""
    return pd.DataFrame(
        {
            "City or municipality": ["Makati", "Pasig", "Total"],
            "Population share (%)": [30.0, 70.0, None],
            "Population (2024)": [300000, 700000, 1000000],
            "Area (km2)": [10.0, 20.0, 30.0],
            "Area (sq mi)": [3.9, 7.7, 11.6],
            "Density (per km2)": [30000, 35000, 33000],
            "Density (per sq mi)": [78000, 91000, 85000],
            "Incorporated (city)": ["1995", "1995", None],
        }
    )[LGU_COLUMNS]
