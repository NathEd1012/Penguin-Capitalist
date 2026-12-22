# Fixed Month training progress plots

From the project root:

```bash
module load devel/python/3.13.1
python partial_scripts/plot_fixed_month_training_progress.py
```

This creates separate plot sets for `run_log/Fixed_Month_GP_1.0_TS167` and
`run_log/Fixed_Month_GP_1.0_TS500`, using the same layout, colors, optimization
methods, objective, and cumulative best calculation as `masterpeng_training_progress`.
Each collection has three strategy figures (EmperorPenguin, GentooPenguin, and
RockhopperPenguin), with five start-year panels (2020–2024) per figure.

The 167-step collection averages all three seeds: 11 and 22 use nine-month
training windows, and legacy seed 55 uses three-month windows. Checkpoints are
50, 100, 150, and 167. The figures label these mixed windows and show each seed's
window length. The 500-step collection has seed 42 with nine-month windows and
checkpoints 50, 100, …, 500. Collections are kept separate.

Seeds are discovered from direct `Fixed_Month_MR_*` and legacy `MR_*` runs.
The nested `3_months` archive is excluded to avoid counting archived copies.
All years, methods, seeds, and trial histories must be complete, and training
configurations must agree within each seed. Per-seed configurations and window
lengths are recorded in JSON; each checkpoint's window length is also in CSV.

At checkpoint N, take the highest saved `objective_value` among trials 1 through N
within each seed, then average those maxima. Skipped trials count against the
budget. The objective is training profit relative to SPY minus the activity
penalty, in dollars. Shading shows ±1 sample standard error when at least two
seeds are available. For a single seed, the plot shows that seed's cumulative
best without shading; the standard error is blank in CSV and null in JSON.

Each collection's `performance_tables/training_progress/` folder receives:

- `fixed_month_training_progress.pdf`: three pages, one per strategy.
- `fixed_month_training_progress_<strategy>.pdf` and `.png`: individual figures.
- `fixed_month_training_progress_seed_checkpoints.csv`: per-seed maxima and source paths.
- `fixed_month_training_progress_means.csv`: plotted means, standard errors, and sample sizes.
- `fixed_month_training_progress.json`: statistics and calculation metadata.

For one collection or a different output folder:

```bash
python partial_scripts/plot_fixed_month_training_progress.py \
  --root run_log/Fixed_Month_GP_1.0_TS167 \
  --output-dir /tmp/fixed_month_training_progress
```

Only existing saved histories are read. No simulation or training job is run.
