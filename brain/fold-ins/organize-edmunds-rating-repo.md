# Fold-ins: organizing the Edmunds rating repo

Plan this was applied against: [organize-edmunds-rating-repo.md](../plans/organize-edmunds-rating-repo.md).

These are changes made while applying that plan, plus limits that are still true after the move. The notebooks were not rewritten and the experiments were not re-run.

## Choices the plan left open

- **CSV names were changed**, using the target layout in the plan rather than the fallback that only moved files and kept the old names. `cars_descriptions_with_details.csv` is `data/raw/edmunds_reviews.csv`. `data/vehicles.csv` is `data/raw/epa_vehicles.csv`. `cleaned_cars_data_lin_regression.csv` is `data/processed/modeling.csv`. `cleaned_cars_data_with_gmm.csv` is `data/processed/modeling_with_gmm.csv`. `cleaned_cars_data_1.csv` and `cars_expanded.csv` kept their names and moved under `data/intermediate/`. `nhtsa_cache.json` moved to `data/raw/` without a rename.
- **Tracked files were moved with `git mv`**, so git still has the history. `Extra_Trees_further_tests.ipynb` and `Final_experiments.ipynb` were untracked, so they could not be `git mv`'d. They were moved on disk to `notebooks/05_extra_trees_diagnostics.ipynb` and `notebooks/06_final_comparison.ipynb`.

## Changes that were not in the plan

- **Notebooks locate the repo root at runtime.** Each load cell sets `ROOT` to the current directory if `data/processed` is there, otherwise to the parent directory. That covers Jupyter using the repo root as the working directory and Jupyter using `notebooks/` as the working directory. A plain relative path would break one of those two.
- **The prep script resolves paths from the script file**, not from the current directory (`Path(__file__).parent.parent`). `python scripts/lin_regression_prep.py` works from any working directory. The plan's command assumed the repo root.
- **`brain/plans/` and `brain/fold-ins/` were added** because that was requested when the plan was implemented. The README links to both so they are findable.
- **Notebooks 05 and 06 already had introductions.** They got a short "place in the project" note and an inputs line. They did not get a second title cell. Notebooks 01–04, which started as code, got a title cell.
- **No git commit was created.** The plan said to commit the two capstone notebooks as part of the move. They are in the new layout and still untracked. Tracked renames from `git mv` are staged; later edits to those files are additional working-tree changes. Commit when you want that snapshot.

## Left as they were

- **Saved notebook outputs were kept.** Printed tables and plots still come from the December 2026 runs, including any path strings inside those outputs. Re-run a notebook if you need the outputs to show the new paths.
- **The shared exploratory cells in notebooks 01 and 04 were not deduplicated.** They still share cell ids. Removing the copy would have changed notebook 04's story and its stored outputs.
- **The Edmunds → EPA/NHTSA join was not reconstructed.** Neither was the script that cut 3,463 rows to 2,716. `docs/DATA.md` describes what the files show (missing ratings, missing EPA city MPG, years outside 1990–2021) and does not claim that was the exact filter.
- **Large CSVs stay tracked.** Nothing in `.gitignore` excludes them.
- **`requirements.txt` is unpinned.** The README notes the notebooks were last run on Python 3.14 and scikit-learn 1.9.

## Still easy to misunderstand

- GMM features are only on the path through notebook 02 into notebook 03. Notebooks 04–06 do not use them.
- `car model` is not in `modeling.csv`. Unseen-model tests depend on `cleaned_cars_data_1.csv` having the same row order.
- `gear_count` is 0 when the transmission text is not of the form `N-speed`, which includes some automatics that were not written that way. It is not "unknown" as a missing value; the prep script fills it with 0.
- Mean-filled columns (`nhtsa_recalls`, `nhtsa_complaints`, `epa_displacement_l`, `width`) no longer show which rows were missing.
