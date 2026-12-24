# How many air taxis does a four-port network need?

**Shavarsh Melikyan · Engineering Mathematics · University of Bristol**  
Mathematical and Data Modelling 3 · NATS group project

At 36 passenger requests per hour, the eight-aircraft fleet completed almost 99% of journeys. Yet **one passenger in four waited over an hour or never took off**. I used a discrete-event simulation to investigate which changes to the fleet, timetable and charging network would bring both completion and timely departures above 95%.

![Six aircraft in the four-port simulation and mean waiting times for three layouts](docs/overview.svg)

[Capacity and optimisation notebook](simulation/NATS_Capacity_and_Optimisation_v2_1.ipynb) · [Charging appraisal notebook](appraisal/NATS_TAG_Appraisal_v1.ipynb) · [Flight replay](docs/index.html) · [Results CSV](simulation/optimisation_confirmation_v2_1.csv)

Download [docs/index.html](docs/index.html) and open it in a browser to explore a 12-hour day. Switch layouts at any point to see what happens to the same 357 requests. The map shows one simulated day. The figures below average 80 matched days per layout.

## What changed the wait?

The first 28 layouts all missed the timely departure target, so I expanded the search to eight more layouts. Five went through a second round using fresh random seeds. Each flight has four passenger seats. Requests arrive over ten hours, followed by two hours for the network to clear.

| Aircraft | Stands per port | Chargers per port | Route interval | Mean wait | Off within 60 min | Completed |
|---:|---:|:---|---:|---:|---:|---:|
| 8 | 4 | 2 / 0 / 1 / 0 | 30 min | 51.81 min | 74.49% | 98.75% |
| **14** | **5** | **1 each** | **15 min** | **23.07 min** | **96.51%** | **99.79%** |
| 14 | 5 | 2 each | 15 min | 17.76 min | 99.10% | 99.73% |
| 16 | 5 | 1 each | 15 min | 22.29 min | 96.59% | 99.59% |
| 16 | 6 | 1 each | 15 min | 21.24 min | 96.75% | 99.86% |

**Fourteen aircraft and one charger per port** gave the lowest balanced score among eligible layouts. Eligibility required the lower bounds of the 95% bootstrap intervals for both service measures to reach 95%. The score gives equal weight to waiting time, fleet size, stands and chargers after scaling each by a reference value. The recommendation depends on those weights and the layouts tested.

**A second charger per port cut the mean wait by another 5.31 minutes.** The comparison holds the fleet, stands and timetable fixed. Extra charging also raised energy consumption by about 544 kWh per day. At least one passenger was still unfinished after 12 hours on 40 of the 80 days with two chargers, compared with 21 days with one. Faster departures alone give an incomplete picture of service quality.

Waiting here runs from arrival to take-off or the end of the study window. Both percentages count every request. The [economic appraisal](appraisal/economics/daily.csv) measures time before and after boarding separately and includes energy needed to restore battery levels at the end of the day.

## When does the queue build up?

A separate experiment kept the original eight-aircraft layout and ran 1,000 days at each demand level. A day counted as overloaded if at least 64 passengers were awaiting take-off for 30 consecutive minutes and the queue had grown by at least 16 over the preceding hour.

| Requests per hour | Days with overload | Probability | Exact 95% interval |
|---:|---:|---:|---:|
| 36 | 12 / 1,000 | 1.2% | 0.62–2.09% |
| 48 | 888 / 1,000 | 88.8% | 86.68–90.69% |
| 120 | 1,000 / 1,000 | 100% | 99.63–100% |

The sharp increase between 36 and 48 requests per hour occurs well below the timetable's nominal 96 seats per hour. An empty seat on a different route cannot serve the waiting passenger. Aircraft location, pad queues and charging also constrain departures.

## Run the study

The replay runs offline without Python. To check the analysis, use Python 3.10 or later from the repository root. The packaged study was tested with Python 3.12.

```sh
python -m pip install -r requirements.txt
python verify.py
python simulation/replay.py --seed 61002 --output runs/day-61002.html
```

The verifier runs 70 simulator tests and 11 appraisal tests. It checks the overload counts, recomputes the five confirmation rows and compares all seven appraisal tables with their original CSVs. It uses the saved replications. Choose any replay seed from 61001 to 61080.

To explore the executed notebooks, install the optional dependencies and start JupyterLab.

```sh
python -m pip install -r requirements-notebooks.txt
python -m jupyterlab
```

For a fresh search, demand study or export of the full passenger histories, see [Reproducing the experiments](docs/reproduction.md).

## Code and provenance

- [Simulation](simulation/model.py) tracks passengers, aircraft, route schedules and charging. [Pad queues](simulation/queues.py) and [dispatch checks](simulation/safety.py) enforce resource and battery constraints. The [M/M/1/K benchmark](simulation/mm1k.py) checks the queue in isolation.
- [Overload analysis](simulation/overload.py) records a minute-by-minute backlog. [Uncertainty estimates](simulation/uncertainty.py) resample whole days to preserve dependence within a day.
- [Optimisation](simulation/optimisation.py) filters configurations using service requirements before ranking them. [Appraisal](appraisal/appraisal.py) values passenger time and energy under alternative assumptions.

This repository brings together my [capacity study](https://github.com/TomT2006/MDM3---NATS-project/commit/c933e5b2fd3f0cb4d6eae4f8099e4c24e914650c) and [TAG appraisal](https://github.com/TomT2006/MDM3---NATS-project/commit/acc88987d05c7512d06d829800421890d890c585) from the [team repository](https://github.com/TomT2006/MDM3---NATS-project). The replay and cross-checks were added for this edition. The network, demand and aircraft parameters are [modelling assumptions](simulation/SOURCES_AND_ASSUMPTIONS.txt). These simulations do not establish real-world operating capacity or regulatory compliance.
