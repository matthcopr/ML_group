# Predicting Edmunds ratings from car specs

Can a car's specifications, EPA fuel economy, and NHTSA safety counts predict its Edmunds star rating?

The modeling table has **2,716** vehicles. On a random split, a tuned Extra Trees model reaches about **R² 0.67** (mean absolute error about **0.17 stars**). That score drops once the test cars are models, brands, or years the model has not seen. The notebook that shows this comparison is [`notebooks/06_final_comparison.ipynb`](notebooks/06_final_comparison.ipynb).

Column definitions and file lineage are in [`docs/DATA.md`](docs/DATA.md). Plans and notes on how they were applied are in [`brain/plans/`](brain/plans/) and [`brain/fold-ins/`](brain/fold-ins/). Follow-up research ideas: [`brain/plans/improvement-ideas.md`](brain/plans/improvement-ideas.md) (round 1) and [`brain/plans/improvement-ideas-2.md`](brain/plans/improvement-ideas-2.md) (round 2).

## Where the data comes from

```
data/raw/edmunds_reviews.csv          3,463 Edmunds reviews
data/raw/epa_vehicles.csv            50,407 EPA fuel-economy rows
data/raw/nhtsa_cache.json             3,066 NHTSA lookups
        |
        v
data/intermediate/cars_expanded.csv   3,463 rows, reviews plus EPA and NHTSA columns
        |
        v
data/intermediate/cleaned_cars_data_1.csv
                                      2,716 rows, numbers parsed, text still attached
        |
        v
data/processed/modeling.csv           2,716 x 25, the table most models use
        |
        +--> data/processed/modeling_with_gmm.csv
                                      same rows, plus 8 GMM cluster features
```

The Edmunds-to-EPA/NHTSA join, and the step that cut 3,463 rows down to 2,716, are not in this repo. Only their outputs are. The last prep step is reproducible:

```bash
python scripts/lin_regression_prep.py
```

That reads `data/intermediate/cleaned_cars_data_1.csv` and writes `data/processed/modeling.csv`. Paths are resolved from the script location, so the command works from any working directory.

## Read the notebooks in this order

Notebooks live in [`notebooks/`](notebooks/). Each one finds the repo root whether the working directory is the repo root or `notebooks/`. Saved outputs are from the original runs; they were not re-executed after the files were moved.

| Notebook | What it concludes |
|---|---|
| [`01_linear_regression.ipynb`](notebooks/01_linear_regression.ipynb) | Ordinary least squares. Held-out R² is about 0.38–0.41. The opening plots are repeated in notebook 04. |
| [`02_gmm_clustering.ipynb`](notebooks/02_gmm_clustering.ipynb) | Eight Gaussian-mixture clusters (lowest BIC). Writes `modeling_with_gmm.csv`. A side path: later tree models do not use these features. |
| [`03_neural_network.ipynb`](notebooks/03_neural_network.ipynb) | MLP on the GMM table. Best network here is Wide (128), test R² about 0.53. |
| [`04_random_forest.ipynb`](notebooks/04_random_forest.ipynb) | Tree tuning. Extra Trees edges a tuned random forest, about R² 0.67 on random cross-validation. |
| [`05_extra_trees_diagnostics.ipynb`](notebooks/05_extra_trees_diagnostics.ipynb) | What Extra Trees uses, and how the score falls on unseen brands, future years, and unseen car models. |
| [`06_final_comparison.ipynb`](notebooks/06_final_comparison.ipynb) | Every model on the same five folds, then the same models on harder splits. Start here if you only read one notebook. |
| [`07_error_structure.ipynb`](notebooks/07_error_structure.ipynb) | Where the Extra Trees error sits (rating bin, EPA class, suspicious rows), and whether clipping, rounding, or a two-stage rating model reduces it. |
| [`08_followups.ipynb`](notebooks/08_followups.ipynb) | Reweighting low ratings, brand-by-year residuals, a below-4.0 detector, small-SUV models, and 90% prediction intervals. |
| [`09_round1_plans.ipynb`](notebooks/09_round1_plans.ipynb) | Review text, models chosen for unseen cars, year drift, 142 recovered rows, and spec features the trees had not seen. |

## Results

Scores below are from notebook 06. Random cross-validation uses the same five folds for every model. "Unseen car models" keeps every year of a model in the same fold. "Unseen brands" trains on 18 brands and tests on the 19th.

| Model | R² random | MAE random | R² unseen models | R² unseen brands |
|---|---:|---:|---:|---:|
| Extra trees (tuned) | 0.670 | 0.170 | 0.365 | 0.282 |
| Random forest (tuned) | 0.669 | 0.175 | 0.419 | 0.351 |
| Gradient boosting (tuned) | 0.663 | 0.177 | 0.410 | 0.336 |
| Gradient boosting (default) | 0.661 | 0.178 | 0.404 | 0.331 |
| Neural network (Wide 128) | 0.565 | 0.211 | 0.227 | -1.578 |
| Linear regression | 0.438 | 0.243 | 0.350 | 0.125 |
| Always predict the mean | -0.006 | 0.346 | -0.003 | -0.030 |

## Caveats already in the notebooks

- A random split can train on a 2004 4Runner and test on a 2005 4Runner. The random-split R² is partly memorizing specific vehicles. Unseen-model R² is the stricter number.
- Average ratings rose until about 2005 and then fell. Tree models cannot extrapolate that. A hybrid that fits a straight year trend and then models the residual does not fix it. For future cars, expect errors of about 0.3 stars.
- The neural network collapses on an unseen brand (R² about -1.58) because a car with no known brand is outside anything it learned.
- `epa_source_year` mostly repeats `manufacturing year`, and the three MPG columns carry almost the same information. Dropping those duplicates barely changes the Extra Trees score, but it changes which features look important.

## Setup

```bash
pip install -r requirements.txt
```

Notebooks were last run with Python 3.14 and scikit-learn 1.9. `requirements.txt` does not pin versions.
