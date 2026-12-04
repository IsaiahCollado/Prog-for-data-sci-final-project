import pandas as pd

from src.analysis import analyze_rq3_incidents


def test_rq3_handles_reports_with_multiple_vehicle_categories(tmp_path) -> None:
    incidents = pd.DataFrame(
        {
            "City": ["Makati", "Makati", "Pasig", "Pasay", "Pasig", "Manila"],
            "Type": [
                "STALLED VEHICLE",
                "VEHICULAR ACCIDENT",
                "MULTIPLE COLLISION",
                "VEHICULAR ACCIDENT",
                "STALLED TRUCK",
                "OTHER REPORT",
            ],
            "Involved": [
                "CAR AND TRUCK",
                "CAR",
                "MOTORCYCLE",
                "BUS",
                "TRUCK",
                "VAN",
            ],
        }
    )

    analyze_rq3_incidents(incidents, tmp_path)

    overall = pd.read_csv(tmp_path / "rq3_overall_proportions.csv")
    vehicle_counts = pd.read_csv(
        tmp_path / "rq3_vehicle_by_category_crosstab.csv", index_col=0
    )

    assert overall["count"].sum() == len(incidents)
    assert vehicle_counts.to_numpy().sum() == 7
