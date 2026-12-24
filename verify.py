"""Run the original test suites and check saved study results without a full resimulation."""
import csv
import json
import math
import subprocess
import sys
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent
SIM = ROOT / "simulation"
TAG = ROOT / "appraisal"


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def check_value(actual, expected, label):
    if actual == expected:
        return
    if not math.isclose(float(actual), float(expected), abs_tol=1e-8, rel_tol=1e-11):
        raise ValueError(f"{label} differs from the original table: {actual} vs {expected}")


def check_simulation():
    from analyse_overload import checked_group
    from model import example_config
    from optimisation import summarise
    from prepare_data import prepare

    folder = prepare()
    for rate, events in [(36, 12), (48, 888), (120, 1000)]:
        config = replace(example_config(), total_demand_per_hour=rate)
        group = checked_group(folder / f"confirm_{rate}", config)
        rows = group["rows"]
        n = sum(r["overload"] for r in rows)
        if (n, len(rows)) != (events, 1000):
            raise ValueError(f"Unexpected overload count at {rate}/h")
        print(f"{rate:3}/h   {n:4} overloads in {len(rows)} days")

    path = SIM / "optimisation_data" / "final_confirmation"
    groups = json.loads((path / "raw_runs.json").read_text())["groups"]
    table = read_csv(SIM / "optimisation_confirmation_v2_1.csv")
    if len(table) != 5 or set(groups) != {r["configuration"] for r in table}:
        raise ValueError("Inconsistent shortlist")
    for row in table:
        name = row["configuration"]
        runs = groups[name]
        if sorted(x["seed"] for x in runs) != list(range(61001, 61081)):
            raise ValueError(f"Unexpected confirmation seeds for {name}")
        result = summarise(runs, confirmation=True)
        if str(result["eligible"]) != row["eligible"]:
            raise ValueError(f"Eligibility differs for {name}")
        for key in ("completion", "timely", "mean_observed_wait_min", "score"):
            metrics = result["score"] if key == "score" else result["metrics"][key]
            for stat in ("mean", "low", "high"):
                check_value(metrics[stat], row[f"{key}_{stat}"], f"{name} {key} {stat}")
    print("All five confirmation rows match the 400 saved runs.")


def check_appraisal():
    from reporting import analyse, export_tables

    result, pairs, _ = analyse()
    with TemporaryDirectory() as folder:
        export_tables(result, pairs, folder)
        outputs = sorted(Path(folder).glob("*.csv"))
        if len(outputs) != 7:
            raise ValueError("Expected seven appraisal tables")
        for p in outputs:
            original = read_csv(TAG / "economics" / p.name)
            calculated = read_csv(p)
            for i, (expected, current) in enumerate(zip(original, calculated, strict=True), start=1):
                if current.keys() != expected.keys():
                    raise ValueError(f"Header mismatch in {p.name}")
                for key in current:
                    check_value(current[key], expected[key], f"{p.name} row {i} {key}")
    print("All seven appraisal tables match the 80 paired days.")


if __name__ == "__main__":
    for subproject in (SIM, TAG):
        subprocess.run([sys.executable, "-m", "unittest", "discover", "-q"], cwd=subproject, check=True)
    sys.path[:0] = [str(SIM), str(TAG)]
    check_simulation()
    check_appraisal()
