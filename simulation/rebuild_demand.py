"""Run the demand experiment and both supporting resource sweeps in a new folder."""
import argparse
from pathlib import Path

from analyse_overload import analyse
from run_comparison_sweeps import run as resource_sweeps
from run_overload_study import run_study


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    if args.workers < 1:
        parser.error("Use at least one worker.")
    if args.output.exists():
        parser.error("Choose a fresh output folder.")
    args.output.mkdir(parents=True)
    study = args.output / "overload_data"
    run_study(study, workers=args.workers)
    resource_sweeps(study, workers=args.workers)
    analyse(study)
    print(study / "analysis.json")
