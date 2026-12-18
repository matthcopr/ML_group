# Fold-ins: error structure (plan 6)

Plan this follows: item 6 in the improvement catalog, "Error structure and ordinal ratings." That catalog was agreed as a plan and was not written out as its own file under `brain/plans`. Plans 1–5 were not part of this notebook. They were implemented later in [`notebooks/09_round1_plans.ipynb`](../../notebooks/09_round1_plans.ipynb); see [`brain/fold-ins/improvement-ideas.md`](improvement-ideas.md).

The work is [`notebooks/07_error_structure.ipynb`](../../notebooks/07_error_structure.ipynb). Notebooks 01–06 were not edited. [`README.md`](../../README.md) gained one row so the new notebook is in the reading order.

## What the notebook does

It keeps the tuned Extra Trees from notebook 05 (`max_features=0.2`, `min_samples_leaf=1`, `max_depth=20`, 500 trees) and scores four predictors:

- plain continuous prediction
- clipped to the training fold's minimum and maximum rating
- rounded to the nearest tenth, then clipped the same way
- a two-stage model: classify below 4.0 / 4.0–4.4 / 4.5 and up, then add a residual. The test class is the classifier's prediction, not the true rating

Each one is scored on random 5-fold, unseen car models (`GroupKFold`), and one future-year split: train through 2015, test 2016–2021.

It also breaks plain-model absolute error down by rating bin and by `epa_class`, checks whether `gear_count == 0` and `engine_type == "Fuel cell electric"` are over-represented in the worst 5% of errors, and lists the 15 largest residuals with the original transmission text from `cleaned_cars_data_1.csv`.

## Changes from the plan wording

- **New notebook instead of extending notebook 05.** Notebook 05 already has a short "where are the errors" section. Putting this in notebook 07 keeps that historical run intact.
- **No separate ordinal-regression library.** Clipping, nearest-tenth rounding, and the two-stage class-plus-residual model are the ordinal treatments. `mord` was not added to `requirements.txt`.
- **One year cutoff, not a sweep.** The cutoff is 2015, chosen as a round year after the post-2005 rating decline, with every later year held out together.
- **Bin edges are fixed, not learned.** 4.5 starts the top bin. Ratings in this table are tenths of a star, so the middle bin is 4.0, 4.1, 4.2, 4.3, and 4.4.
- **The two-stage residual model sees a numeric class code.** On training rows that code is the true bin. On test rows it is the predicted bin. The class mean added back is the training-fold mean of the predicted bin.

## After the notebook was run

The first attempt to execute it failed because the terminal hung. It was run later, and the saved outputs are in the notebook. A one-off runner script was used to execute the cells and was deleted afterward. Re-running does not change `modeling.csv`.

One sentence in the notebook was corrected after the run. Bias is actual minus predicted, so low-rated cars have a **negative** bias when the model scores them too high. The draft had called that a positive bias.

What the run showed:

- Plain Extra Trees matches notebook 05 on a random split: R² 0.670, MAE 0.170. Unseen car models: R² 0.368, MAE 0.258. Train through 2015 and test later years (973 cars): R² 0.221, MAE 0.315.
- Clipping to the training rating range changes nothing. Predictions were already inside the star scale.
- Rounding to the nearest tenth lowers random-split MAE only from 0.170 to 0.167, and does not help the harder splits.
- The two-stage class-plus-residual model is worse on every split (random MAE 0.189, unseen-model MAE 0.283, future-year MAE 0.348).
- On the random split, cars below 4.0 stars (498 of them) have MAE 0.311 and bias −0.241. Cars from 4.0 to 4.4 have MAE 0.147. Cars at 4.5 and up have MAE 0.130 and bias +0.101. The same middle-seeking pattern is larger on unseen models and on the future-year split.
- Among EPA classes with more than a handful of cars, small SUVs have the highest random-split MAE (about 0.26). Two-seaters and cargo vans are the easiest (about 0.06).
- `gear_count == 0` is 7.3% of rows and 6.6% of the worst 5% of errors. It is not the problem. The nine `Fuel cell electric` rows (the horsepower-text fix) have MAE 0.55 and are over-represented in the worst 5% (2.2% vs 0.3%), but there are only nine of them. The largest misses are low-rated later cars, including several Audi and GMC rows the model scores near 4 stars.
