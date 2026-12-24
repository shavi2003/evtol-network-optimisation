"""Replay one common demand realisation from the five-layout confirmation study."""
import argparse
import json
import math
from pathlib import Path

from model import ScenarioConfig, Simulation
from overload import passenger_arrivals, score_run
from results import audit

ROOT = Path(__file__).resolve().parent
RUNS = ROOT / "optimisation_data" / "final_confirmation"
LAYOUTS = ("F8_S4_reference_T30", "F14_S5_distributed_T15", "F14_S5_double_T15")


def simulate(config, arrivals, expected):
    sim = Simulation(config, passenger_arrivals=list(arrivals)).run()
    audit(sim)
    stats, _, by_port = score_run(sim)
    for key, metric in (("arrivals", "arrivals"), ("completed", "completed"),
                        ("timely", "timely_fraction"), ("completion", "served_fraction"),
                        ("mean_observed_wait_min", "mean_observed_wait_min")):
        if not math.isclose(expected[key], stats[metric], abs_tol=1e-9):
            raise ValueError(f"Run differs from the archived confirmation on {key}")
    if stats["safety_failure"] or not math.isclose(stats["observed_min"], 720):
        raise ValueError("This replay requires an audited 12-hour run.")

    def minutes(t):
        return None if t is None else float(t * config.time_scale_min)

    port = config.port_names.index
    flights = [[f.aircraft, port(f.route.origin), port(f.route.dest), len(f.passengers),
                minutes(f.departed), minutes(f.landed)] for f in sim.flights if f.departed is not None]
    return {
        "fleet": config.fleet, "stands": config.stands_per_port,
        "interval": config.timetable_interval_min,
        "chargers": [config.capacities(p)["chargers"] for p in config.port_names],
        "summary": {
            "arrivals": stats["arrivals"], "flights": len(flights),
            "empty_flights": sum(f[3] == 0 for f in flights),
            "wait_min": stats["mean_observed_wait_min"],
            "timely_rate": stats["timely_fraction"], "completion_rate": stats["served_fraction"],
        },
        "queue": by_port.sum(axis=1).astype(int).tolist(),
        "flights": flights,
        "charges": [[port(p), minutes(start), minutes(end)] for _, p, start, end, _, _ in sim.log.charges],
        "completed": sorted(minutes(p.completed) for p in sim.passengers if p.completed is not None),
    }


def run(seed=61001):
    summary = json.loads((RUNS / "summary.json").read_text())
    if seed not in summary["seeds"]:
        raise ValueError("Choose a confirmation seed from 61001 through 61080.")
    configs = {c["id"]: c["config"] for c in summary["candidates"]}
    groups = json.loads((RUNS / "raw_runs.json").read_text())["groups"]
    days = []
    requests = None
    for name in LAYOUTS:
        conf = configs[name]
        cfg = ScenarioConfig(**{**conf, "port_names": tuple(conf["port_names"]), "seed": seed})
        demand = cfg.total_demand_per_hour
        arrivals = passenger_arrivals(cfg, demand, seed)
        if requests is not None and arrivals != requests:
            raise ValueError("The layouts require identical passenger requests.")
        requests = arrivals
        expected = next(row for row in groups[name] if row["seed"] == seed)
        day = simulate(cfg, requests, expected)
        days.append(day)
    return {"seed": seed, "demand": demand, "days": days}


def render(out, seed=61001):
    data = run(seed)
    raw = json.dumps(data, separators=(",", ":"), allow_nan=False)
    template = (ROOT / "tools" / "replay.html").read_text(encoding="utf-8")
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(template.replace("__REPLAY_DATA__", raw), encoding="utf-8")
    for name, day in zip(LAYOUTS, data["days"]):
        stats = day["summary"]
        print(f"{name:27}  {stats['arrivals']} requests   "
              f"{stats['wait_min']:5.2f} min mean wait   {stats['timely_rate']:6.2%} within 60 min")
    print(f"Replay saved to {out}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", default=61001, type=int, help="61001 to 61080")
    parser.add_argument("--output", default=ROOT.parent / "docs" / "index.html", type=Path)
    options = parser.parse_args()
    render(options.output, options.seed)
