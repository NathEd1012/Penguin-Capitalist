"""Plot Fixed Month training progress with the MasterPeng layout and calculation.

From the project root:
    python partial_scripts/plot_fixed_month_training_progress.py

By default, create separate figures for the 167-step and 500-step collections.
Read saved histories only; do not rerun training or backtests.
"""

import argparse
import json
import re
from pathlib import Path

try:
    from .plot_masterpeng_training_progress import (
        BASE_STRATEGIES, METHODS, PROJECT, YEARS, checkpoint_bests, summarize,
        write_csv, write_plots,
    )
except ImportError:
    from plot_masterpeng_training_progress import (
        BASE_STRATEGIES, METHODS, PROJECT, YEARS, checkpoint_bests, summarize,
        write_csv, write_plots,
    )


DEFAULT_ROOTS = tuple(PROJECT / f"run_log/Fixed_Month_GP_1.0_TS{steps}"
                      for steps in (167, 500))
PREFIX = "fixed_month_training_progress"
RUN_PATTERN = re.compile(
    r"(?:Fixed_Month_)?MR_(\d{4})_broad_(random|cmaes|tpe|gpei|gpucb)_(\d+)_RS_(\d+)"
)
CONFIG_FIELDS = (
    "subset_months", "subset_stocks", "relative_to", "training_transaction_cost",
    "minimum_buy_trades", "activity_penalty_capital_multiplier", "ker_neg_mult",
    "activity_penalty_max",
)


def training_checkpoints(steps):
    """Use 50-step intervals and include the final budget even when off-grid."""
    if type(steps) is not int or steps < 1:
        raise ValueError("Training steps must be a positive integer")
    return tuple(range(50, steps, 50)) + (steps,)


def collect(root):
    """Require complete histories and a complete year/method/seed grid.

    Include direct Fixed_Month_MR_* and legacy MR_* runs, including seed 55 in
    TS167. Configurations must agree within each seed; differences between seeds
    are recorded explicitly. Nested archives do not enter the mean.
    """
    records, runs = [], set()
    steps = None
    configurations = {}
    for run in sorted(root.glob("Year*/RS_*/*MR_*")):
        match = RUN_PATTERN.fullmatch(run.name)
        if match is None or not run.is_dir():
            raise ValueError(f"Unexpected Fixed Month run: {run}")
        year, method, budget, seed = match.groups()
        year, budget, seed = int(year), int(budget), int(seed)
        if (run.parent.name != f"RS_{seed}"
                or run.parent.parent.name != f"Year{year}" or year not in YEARS):
            raise ValueError(f"Run name does not match its year/seed folder: {run}")
        key = (year, method, seed)
        if key in runs:
            raise ValueError(f"Duplicate Fixed Month run for {key}")
        runs.add(key)
        if steps is not None and steps != budget:
            raise ValueError(f"Mixed training budgets in {root}")
        steps = budget
        source = run / "artifacts/json/trainable_penguin_parameter_log.json"
        data = json.loads(source.read_text(encoding="utf-8"))
        if data.get("iterations") != steps or data.get("relative_to") != "SPY":
            raise ValueError(f"Expected {steps} training steps relative to SPY: {source}")
        months = data.get("subset_months")
        if type(months) is not int or months < 1:
            raise ValueError(f"Invalid training window length: {source}")
        current_configuration = {field: data.get(field) for field in CONFIG_FIELDS}
        if seed in configurations and configurations[seed] != current_configuration:
            raise ValueError(f"Mixed training configurations/window lengths within seed {seed}: {source}")
        configurations[seed] = current_configuration
        try:
            points = checkpoint_bests(data["trial_history"], training_checkpoints(steps))
        except (ValueError, KeyError) as error:
            raise ValueError(f"{source}: {error}") from error
        records.extend({"year": year, "method": method, "seed": seed, "window_months": months,
                        **point, "source_file": str(source)} for point in points)

    if not runs:
        raise ValueError(f"No Fixed_Month_MR_* or MR_* runs found in {root}")
    seeds = sorted({seed for _, _, seed in runs})
    expected = {(year, method, seed) for year in YEARS
                for method, _ in METHODS for seed in seeds}
    if runs != expected:
        raise ValueError(f"Incomplete Fixed Month collection; missing runs: {sorted(expected - runs)}")
    window_months = sorted({config["subset_months"] for config in configurations.values()})
    return records, {"training_steps": steps,
                     "window_months": window_months[0] if len(window_months) == 1 else window_months,
                     "window_months_by_seed": {seed: configurations[seed]["subset_months"] for seed in seeds},
                     "checkpoints": training_checkpoints(steps), "seeds": seeds,
                     "configuration_by_seed": configurations}


def generate(root, output=None):
    root = root.expanduser().resolve()
    records, metadata = collect(root)
    cells = summarize(records, metadata["seeds"])
    output = (output.expanduser().resolve() if output is not None
              else root / "performance_tables/training_progress")
    output.mkdir(parents=True, exist_ok=True)
    combined = write_plots(
        output, cells, checkpoints=metadata["checkpoints"], seeds=metadata["seeds"],
        prefix=PREFIX, title_prefix="Fixed Month · ", window_months=metadata["window_months"],
        seed_window_months=(metadata["window_months_by_seed"]
                           if isinstance(metadata["window_months"], list) else None),
    )
    write_csv(output / f"{PREFIX}_seed_checkpoints.csv", records)
    write_csv(output / f"{PREFIX}_means.csv", cells)
    (output / f"{PREFIX}.json").write_text(json.dumps({
        "root": str(root), **metadata, "years": YEARS, "strategies": BASE_STRATEGIES,
        "methods": METHODS, "metric": "objective_value", "units": "USD",
        "objective": "profit relative to SPY minus activity penalty",
        "aggregation": "per year and method: mean over seeds of max(objective_value for trials 1..N)",
        "standard_error": "sample standard deviation of seed maxima / sqrt(n), ddof=1; null for n=1",
        "selection": "direct Year*/RS_* runs named Fixed_Month_MR_* or MR_*; nested archives excluded",
        "cells": cells,
    }, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(f"Saved {combined} (3 pages), three strategy PDFs/PNGs, and CSV/JSON statistics.")
    print(f"Validated {len(records)} seed checkpoints; {metadata['window_months']}-month windows, "
          f"{metadata['training_steps']} steps, seeds {metadata['seeds']}.")
    return combined


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, action="append",
                        help="Fixed Month collection; repeat for multiple collections. Default: TS167 and TS500.")
    parser.add_argument("--output-dir", type=Path,
                        help="Output folder for a single --root. Default: performance_tables/training_progress.")
    args = parser.parse_args()
    roots = args.root or DEFAULT_ROOTS
    if args.output_dir is not None and len(roots) != 1:
        parser.error("--output-dir requires exactly one --root")
    for root in roots:
        generate(root, args.output_dir)


if __name__ == "__main__":
    main()
