# Reproducing the experiments

Run these commands from the root of this repository. The [requirements](../requirements.txt) cover the simulation, plots, verification and economic calculations. The [notebook requirements](../requirements-notebooks.txt) add JupyterLab, pandas and the spreadsheet reader.

## Check the saved evidence

```sh
python -m pip install -r requirements.txt
python verify.py
```

The [capacity notebook](../simulation/NATS_Capacity_and_Optimisation_v2_1.ipynb) includes the small demonstrations and reads the larger study outputs. It and the verifier automatically unpack the original overload records from [overload_runs.zip](../simulation/data/overload_runs.zip) into `simulation/overload_data/`. No manual extraction is required. Keep the Python files in LF format because the original simulation records carry checksums of the model source.

| Question | Evidence |
|---|---|
| What changed between layouts? | [Configuration definitions, seeds and scores](../simulation/optimisation_data/final_confirmation/summary.json) |
| How variable were the simulated days? | [Per-seed records](../simulation/optimisation_data/final_confirmation/raw_runs.json) and [paired differences](../simulation/paired_comparisons_v2_1.csv) |
| What do the service thresholds mean? | [Decision rule](../simulation/optimisation.py) and [model assumptions](../simulation/SOURCES_AND_ASSUMPTIONS.txt) |
| How does charging affect time and electricity use? | [Physical differences by seed](../appraisal/economics/paired_physical_results.csv) and [daily values](../appraisal/economics/daily.csv) |

## Generate new results

These optional jobs run the physical model. They can take much longer than the checks.

```sh
python simulation/run_final_study.py --output runs/search --workers 4
python simulation/rebuild_demand.py --output runs/demand --workers 4
```

The search comprises 336 initial and 96 expanded screening runs, 400 independent confirmation runs and 150 runs of a separate reference demand sweep. The second command runs the overload study and both supporting resource sweeps before computing the statistics. Give each new experiment a fresh output directory.

The replay reruns three of the five layouts for a single seed. Before exporting the page it compares arrivals, completed trips, timely departures, completion rate and observed waiting against the stored records.

```sh
python simulation/replay.py --seed 61001 --output runs/replay.html
```

## Rebuild the charging appraisal

```sh
python appraisal/reporting.py
```

This reads the packaged passenger and energy histories, writes tables in `appraisal/results/` and plots in `appraisal/figures/`. The original seven tables remain in [economics](../appraisal/economics/).

The [charging configurations](../appraisal/data/simulation_configs.json) use the two 14-aircraft layouts from the confirmation study, in order of one and then two chargers per port. Each uses seeds 61001–61080. To regenerate the passenger histories in a new file, run

```sh
python appraisal/export_simulation_results.py --simulator simulation --output runs/charging.json --workers 4
```

The new JSON can be read by passing its path to `load_pairs` in [appraisal.py](../appraisal/appraisal.py). The saved histories retain every unfinished trip and account for energy needed to restore the fleet's starting charge.

### Valuation inputs

The [input register](../appraisal/data/source_register.json) lists six references from the original notebook. To repeat extraction of the time and electricity series, download the [May 2026 TAG v2.03 workbook](https://webarchive.nationalarchives.gov.uk/ukgwa/20261105184802id_/https://assets.publishing.service.gov.uk/media/6a576e102f6185941a9a6569/tag-data-book-v2-03.xlsm) and the [October 2026 DESNZ tables](https://assets.publishing.service.gov.uk/media/6ae35a4b83b993d8d93eb791/data_tables_1-18-oct-2026.xlsx). Save them locally as `tag.xlsm` and `energy.xlsx`. The archive matters because the live TAG link can redirect to later editions.

```sh
python -m pip install -r requirements-notebooks.txt
python appraisal/tools/tag_inputs.py tag.xlsm energy.xlsx inputs-check.json
```

The script reads cached cell values without running macros. Its output can be compared with the [packaged inputs](../appraisal/data/verified_inputs.json). The time values use TAG A1.3.1 cells F47 and F48, adjusted by the annual index in column AA. Electricity uses Table 9 columns C, F and I for commercial and public-sector low, central and high projections. Monetary values are in real 2023 pounds.

Under the other non-work travel assumption, the extra chargers give £467.49 of observed time savings less £83.90 in additional electricity per simulated day. The difference is **£383.59 per day** with a paired 95% bootstrap interval of £343.44–£425.13. This calculation excludes charger purchase, installation and maintenance costs and the remaining time on unfinished journeys. It cannot establish operator profit.

## Scope of this edition

The simulator, optimiser, appraisal calculations and original tests are preserved from the two linked [team contributions](../README.md#code-and-provenance). The notebooks have been rerun with local paths. The appraisal uses a fresh export from the original simulation, workbook extracts and the references recorded in the original notebook. The separate 24-hour recovery file was absent from the uploaded appraisal. The notebook therefore reports the 12-hour unfinished counts and the [residual-time sensitivity](../appraisal/economics/residual_time_sensitivity.csv) only. The recovery exercise did not enter the seven original tables.
