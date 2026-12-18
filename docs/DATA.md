# Data dictionary

The target is the Edmunds star rating. Most models use `data/processed/modeling.csv` (2,716 rows, 25 columns). The neural network uses `data/processed/modeling_with_gmm.csv`, which is that table plus cluster features.

## Files

| File | Rows | What it is |
|---|---:|---|
| `data/raw/edmunds_reviews.csv` | 3,463 | Edmunds reviews. Was `cars_descriptions_with_details.csv` at the repo root. |
| `data/raw/epa_vehicles.csv` | 50,407 | EPA fuel-economy file (public `vehicles.csv` schema, 84 columns). Was `data/vehicles.csv`. |
| `data/raw/nhtsa_cache.json` | 3,066 keys | Cached NHTSA lookups. Key format: `jeep\|wrangler\|1998`. Each value has `nhtsa_recalls`, `nhtsa_complaints`, and `nhtsa_overall_stars`. |
| `data/intermediate/cars_expanded.csv` | 3,463 | Edmunds rows with EPA and NHTSA columns attached. Same row count as the raw reviews. |
| `data/intermediate/cleaned_cars_data_1.csv` | 2,716 | Parsed numeric specs, ratings as numbers, review text still present. |
| `data/processed/modeling.csv` | 2,716 | Modeling table. Was `cleaned_cars_data_lin_regression.csv`. |
| `data/processed/modeling_with_gmm.csv` | 2,716 | Modeling table plus GMM cluster id and probabilities. |

## What is not in the repo

Two transforms exist only as outputs:

1. **Join.** Something attached EPA and NHTSA fields to every Edmunds row and wrote `cars_expanded.csv`. That code is not here. Many expanded rows still have empty EPA fields, so the join did not match every car.
2. **Clean.** Something reduced 3,463 rows to 2,716 and parsed spec strings into numbers, writing `cleaned_cars_data_1.csv`. That code is not here either.

What the files themselves show about the 3,463 → 2,716 cut:

- Raw ratings look like `4.3 out of 5 stars`. 419 raw rows have no rating. Cleaned ratings are numbers (`4.3`), and none are missing.
- Cleaned model years run from 1990 through 2021. The expanded file also has later years and a few impossible years (1500 and 3500).
- Matching on brand, model, year, and full name, 730 expanded rows are absent from the cleaned file. 713 of those have no EPA city MPG, and 384 have no rating.
- Two expanded columns are gone in the cleaned file: `overall width with mirrors` and `nhtsa_overall_stars`.
- Strings such as `120 hp @ 5,400 rpm`, `66.7 in.`, and `3,045 lbs.` are numeric in the cleaned file.

`car model` is dropped when building `modeling.csv`, but it is still in `cleaned_cars_data_1.csv`. Notebooks 05 and 06 reload that file so they can hold out an entire car model (every year of a 4Runner, for example). Row order matches the modeling table; those notebooks assert that brand and rating line up before they use the model names.

## `modeling.csv` columns

Built by [`scripts/lin_regression_prep.py`](../scripts/lin_regression_prep.py) from `cleaned_cars_data_1.csv`.

| Column | Notes |
|---|---|
| `car brand` | Categorical. 19 brands in the cleaned table. |
| `manufacturing year` | Model year. |
| `rating` | Target. Edmunds stars. |
| `engine_type` | Categorical. Rows whose text started with `Horsepower` were set to `Fuel cell electric` (horsepower text had landed in this column). |
| `horsepower` | Numeric. |
| `torque` | Numeric. |
| `drive_system` | Categorical. |
| `length`, `height`, `width` | Inches. `width` is `overall width without mirrors` with a trailing `in.` removed. Missing widths are filled with the column mean. |
| `curb weight` | Pounds. |
| `cargo capacity, all seats In place` | Cubic feet. The comma is part of the column name. |
| `nhtsa_recalls`, `nhtsa_complaints` | Counts. Missing values filled with the column mean. |
| `epa_city_mpg`, `epa_hwy_mpg`, `epa_comb_mpg` | Nearly redundant. Notebook 06 drops city and highway MPG and the score barely changes. |
| `epa_displacement_l` | Liters. Missing values filled with the column mean. |
| `epa_co2_gpm` | Grams of CO2 per mile. |
| `epa_fuel_type` | Categorical. |
| `epa_class` | EPA vehicle class. Categorical. |
| `epa_n_variants` | Carried through from the expanded file. The join code that defined it is not in the repo. |
| `epa_source_year` | Mostly repeats `manufacturing year`. |
| `gear_count` | Parsed from `transmission`. `5-speed manual` becomes 5. Anything that does not match `N-speed` becomes 0. |
| `is_manual` | 1 if the transmission text contains `manual`, otherwise 0. |

The prep script then drops identifiers and free text: `url`, `car full name`, `full description`, `GPT-2 summarization`, `keywords`, `strengths`, `weaknesses`, `car model`, `epa_fe_score`, both word-count columns, and the original `transmission` column. It refuses to save if any missing values remain.

## GMM columns

`notebooks/02_gmm_clustering.ipynb` fits a Gaussian mixture on the numeric modeling columns, with `rating` held out. Skewed non-negative columns are log-transformed, then scaled. BIC from 1 to 10 components chooses **8** clusters.

| Column | Notes |
|---|---|
| `gmm_cluster` | Hard assignment, 0–7. |
| `gmm_prob_0` … `gmm_prob_7` | Membership probabilities. |

Only the neural-network notebook uses this file. The tree models and the final comparison use `modeling.csv`.
