"""Efficiency measurement: time ``merge_data`` and compare it with a simpler
alternative, then save the results to ``outputs/performance/benchmark.csv``.

Run from the project root: python src/benchmark.py
"""

import csv
import logging
import statistics
import time
from pathlib import Path
from typing import Callable

import pandas as pd

from integration import LGU_KEY, LGU_RENAME, TRAFFIC_KEY, merge_data
from logging_config import configure_logging

logger = logging.getLogger(__name__)

ROOT = Path(__file__).resolve().parent.parent
TRAFFIC_PATH = ROOT / "data" / "processed" / "traffic_final.csv"
LGU_PATH = ROOT / "data" / "processed" / "lgu_final.csv"
OUTPUT_PATH = ROOT / "outputs" / "performance" / "benchmark.csv"
REPEATS = 20


def merge_with_map(traffic_df: pd.DataFrame, lgu_df: pd.DataFrame) -> pd.DataFrame:
    """Alternative join: look each LGU column up with ``Series.map`` per row."""
    lgu = lgu_df.rename(columns=LGU_RENAME).set_index(LGU_KEY)
    merged = traffic_df.copy()
    for column in lgu.columns:
        merged[column] = merged[TRAFFIC_KEY].map(lgu[column])
    merged["LGU_Matched"] = merged[TRAFFIC_KEY].isin(lgu.index)
    return merged


def time_function(func: Callable[[], object], repeats: int = REPEATS) -> list[float]:
    """Call ``func`` ``repeats`` times and return each run time in seconds."""
    times = []
    for _ in range(repeats):
        start = time.perf_counter()
        func()
        times.append(time.perf_counter() - start)
    return times


def main() -> None:
    """Time both join versions on the real data and save a summary table."""
    configure_logging()
    traffic_df = pd.read_csv(TRAFFIC_PATH)
    lgu_df = pd.read_csv(LGU_PATH)
    logger.info("Input size: traffic %s, LGU %s, repeats %d",
                traffic_df.shape, lgu_df.shape, REPEATS)
    candidates = {
        "merge_data (pd.merge, validate m:1)": lambda: merge_data(traffic_df.copy(), lgu_df.copy()),
        "merge_with_map (Series.map per column)": lambda: merge_with_map(traffic_df, lgu_df),
    }
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_PATH, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["function", "repeats", "rows", "mean_ms", "median_ms", "min_ms", "max_ms"])
        for name, func in candidates.items():
            func()  # warm-up so import and cache effects are not counted
            ms = [t * 1000 for t in time_function(func)]
            stats_ms = (statistics.mean(ms), statistics.median(ms), min(ms), max(ms))
            writer.writerow([name, REPEATS, len(traffic_df), *(f"{v:.2f}" for v in stats_ms)])
            logger.info("%s: mean %.2f ms, median %.2f ms (min %.2f, max %.2f)", name, *stats_ms)
    logger.info("Saved %s", OUTPUT_PATH.relative_to(ROOT))


if __name__ == "__main__":
    main()
