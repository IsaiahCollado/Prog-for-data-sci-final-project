"""Run the complete project workflow from raw inputs through final figures.

Each step runs as its own process. Their output is shown on screen and saved
to ``outputs/logs/pipeline.log``; per-step run times go to
``outputs/logs/step_timings.csv``.
"""

import csv
import logging
from pathlib import Path
import subprocess
import sys
import time

from logging_config import configure_logging

logger = logging.getLogger(__name__)

ROOT = Path(__file__).resolve().parent.parent
LOG_DIR = ROOT / "outputs" / "logs"
STEPS = (
    ("acquisition", ROOT / "src" / "acquisition.py"),
    ("cleaning", ROOT / "src" / "cleaning.py"),
    ("preprocessing", ROOT / "src" / "preprocess.py"),
    ("integration", ROOT / "src" / "integration.py"),
    ("validation", ROOT / "src" / "validation.py"),
    ("analysis", ROOT / "src" / "analysis.py"),
    ("visualization", ROOT / "src" / "visualization.py"),
)


def run_step(name: str, script: Path, log_file) -> float:
    """Run one step, copy its output to the screen and ``log_file``, return seconds.

    Raises ``subprocess.CalledProcessError`` if the step exits with an error,
    which stops the whole pipeline.
    """
    header = f"\n=== Running {name} ===\n"
    print(header, end="", flush=True)
    log_file.write(header)
    start = time.perf_counter()
    process = subprocess.Popen(
        [sys.executable, str(script)], cwd=ROOT,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
    )
    for line in process.stdout:
        print(line, end="", flush=True)
        log_file.write(line)
    returncode = process.wait()
    elapsed = time.perf_counter() - start
    log_file.write(f"--- {name} finished in {elapsed:.2f}s (exit code {returncode})\n")
    log_file.flush()
    if returncode != 0:
        raise subprocess.CalledProcessError(returncode, str(script))
    return elapsed


def main() -> None:
    """Run every step in order, saving the log and step timings."""
    configure_logging()
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    timings = []
    with open(LOG_DIR / "pipeline.log", "w", encoding="utf-8") as log_file:
        for name, script in STEPS:
            try:
                timings.append((name, run_step(name, script, log_file)))
            except subprocess.CalledProcessError:
                logger.error("Step '%s' failed. See %s", name, LOG_DIR / "pipeline.log")
                raise SystemExit(1)
        log_file.write("\nWorkflow completed successfully.\n")
    with open(LOG_DIR / "step_timings.csv", "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["step", "seconds"])
        writer.writerows((name, f"{seconds:.2f}") for name, seconds in timings)
    print("\nWorkflow completed successfully.")


if __name__ == "__main__":
    main()
