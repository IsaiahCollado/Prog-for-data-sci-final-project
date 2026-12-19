import subprocess
import sys
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_cleaning_script_writes_standardized_outputs(tmp_path: Path) -> None:
    raw_dir = tmp_path / "data" / "raw"
    raw_dir.mkdir(parents=True)

    traffic = pd.DataFrame(
        [
            {
                "Date": "2018-08-20",
                "Time": "6:58 AM M",
                "City": "Makati City",
                "Location": "EDSA",
                "Latitude": 14.55,
                "Longitude": 121.03,
                "High_Accuracy": 1,
                "Direction": "NB",
                "Type": "VEHICULAR ACCIDENT",
                "Lanes_Blocked": 1,
                "Involved": "CAR",
                "Tweet": "sample alert",
                "Source": "https://example.com/1",
            },
            {
                "Date": "2018-08-21",
                "Time": "not-a-time",
                "City": "Paraã±Aque",
                "Location": "C5",
                "Latitude": 14.45,
                "Longitude": 121.05,
                "High_Accuracy": 1,
                "Direction": "SB",
                "Type": "VEHICULAR ACCIDENT",
                "Lanes_Blocked": 1,
                "Involved": "VAN",
                "Tweet": "sample alert",
                "Source": "https://example.com/2",
            },
        ]
    )
    lgu = pd.DataFrame(
        [
            {
                "City or municipality": "† Manila",
                "Population share (%)": 13.6,
                "Population (2024)": 1902590,
                "Area (km2)": 42.34,
                "Area (sq mi)": 16.35,
                "Density (per km2)": 45000,
                "Density (per sq mi)": 120000,
                "Incorporated (city)": 1571,
            },
            {
                "City or municipality": "Total",
                "Population share (%)": 100.0,
                "Population (2024)": 14000000,
                "Area (km2)": 619.0,
                "Area (sq mi)": 239.0,
                "Density (per km2)": 22000,
                "Density (per sq mi)": 57000,
                "Incorporated (city)": None,
            },
        ]
    )
    traffic.to_csv(raw_dir / "data_mmda_traffic_spatial.csv", index=False)
    lgu.to_csv(raw_dir / "metro_manila_local_government.csv", index=False)

    script = PROJECT_ROOT / "src" / "cleaning.py"
    subprocess.run(
        [sys.executable, str(script)],
        cwd=tmp_path,
        check=True,
        capture_output=True,
        text=True,
    )

    cleaned_traffic = pd.read_csv(
        tmp_path / "data" / "processed" / "traffic_cleaned.csv"
    )
    cleaned_lgu = pd.read_csv(tmp_path / "data" / "processed" / "lgu_cleaned.csv")

    assert len(cleaned_traffic) == len(traffic)
    assert "Tweet" not in cleaned_traffic.columns
    assert cleaned_traffic["City"].tolist() == ["Makati", "Parañaque"]
    assert cleaned_traffic.loc[0, "Time"] == "06:58:00"
    assert pd.isna(cleaned_traffic.loc[1, "Time"])
    assert cleaned_lgu["City or municipality"].tolist() == ["Manila"]


def test_clean_traffic_unit_maps_cities_and_parses_times() -> None:
    import sys
    sys.path.insert(0, str(PROJECT_ROOT / "src"))
    from cleaning import clean_traffic, clean_lgu, count_failed_times

    raw = pd.DataFrame(
        {
            "Date": ["2018-08-20", "bad date"],
            "Time": ["12:04 PA", "garbage"],
            "City": [" makati city ", "PASIG CITY"],
            "Tweet": ["a", "b"],
        }
    )
    cleaned = clean_traffic(raw)
    assert "Tweet" not in cleaned.columns
    assert cleaned["City"].tolist() == ["Makati", "Pasig"]
    assert pd.isna(cleaned.loc[1, "Date"])
    assert str(cleaned.loc[0, "Time"]) == "12:04:00"
    failed = count_failed_times(raw["Time"].replace({"12:04 PA": "12:04 PM"}), cleaned["Time"])
    assert failed.tolist() == ["garbage"]

    lgu = pd.DataFrame({"City or municipality": ["Total", " pasig "]})
    assert clean_lgu(lgu)["City or municipality"].tolist() == ["Pasig"]
