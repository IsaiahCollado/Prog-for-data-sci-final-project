"""Run the complete project workflow from raw inputs through final figures."""

from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parent.parent
STEPS = (
    ("cleaning", ROOT / "src" / "cleaning.py"),
    ("preprocessing", ROOT / "src" / "preprocess.py"),
    ("integration", ROOT / "src" / "integration.py"),
    ("validation", ROOT / "src" / "validation.py"),
    ("analysis", ROOT / "src" / "analysis.py"),
    ("visualization", ROOT / "src" / "visualization.py"),
)


def main() -> None:
    for name, script in STEPS:
        print(f"\n=== Running {name} ===", flush=True)
        subprocess.run([sys.executable, str(script)], cwd=ROOT, check=True)
    print("\nWorkflow completed successfully.")


if __name__ == "__main__":
    main()
