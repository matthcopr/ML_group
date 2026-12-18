# Fold-ins: improvement ideas, plans 1–5

Plan: [`brain/plans/improvement-ideas.md`](../plans/improvement-ideas.md), items 1–5.

Implemented in [`notebooks/09_round1_plans.ipynb`](../../notebooks/09_round1_plans.ipynb). Notebooks 01–08 were not edited. [`README.md`](../../README.md) gained one row so the notebook is in the reading order. A one-off builder and a one-off runner were used to write and execute the notebook, then deleted. Re-running does not change `modeling.csv`.

The spec Extra Trees baseline inside this notebook matches notebook 05: random R² 0.670, unseen-model R² 0.368, train through 2015 then test 2016–2021 (973 cars) R² 0.221 and MAE 0.315.

## Deviations

- **New notebook instead of editing 01–06.** Those notebooks stay the historical trail.
- **Plan 1 used TF-IDF, not raw counts.** Strengths and weaknesses are concatenated. The vectorizer allows unigrams and bigrams, drops English stop words, and keeps at most 4,000 terms. It is fit on the training fold only. Keywords and the full description are not used. Text-only is a ridge regression (alpha 1). A second text-only model is Extra Trees on 80 SVD components of that TF-IDF, also fit inside the fold. Specs plus text is Extra Trees on the spec columns stacked with those components.
- **Plan 2 searched a small grid, then refit.** Extra Trees search used 150 trees. The published Extra Trees row uses 500. Histogram gradient boosting search used `max_iter=200`; the published row uses 300. Brand treatments are one-hot, dropped, or target-encoded. Target encoding is the mean rating of the brand from the other inner training folds; test rows get the mean from the whole training fold; an unseen brand gets the training-fold mean. Ridge is standardized inside each fold. A random forest with the notebook 06 settings (`max_features=0.2`, `min_samples_leaf=1`, `max_depth=20`, 500 trees) is scored on the same three splits as a reference. It was not part of the search.
- **Plan 3 uses one future cutoff.** Train through 2015, test 2016–2021, as in notebooks 07 and 08. "Same-year" is the random 5-fold, where other cars from the test year are usually in training. Decade dummies and year bins replace the numeric year. The bins are 1990–2004, 2005–2010, 2011–2015, and 2016–2021. When a future year has no training rows, the residual model adds back the mean rating of the last three training years, not a fitted line. The post-2005 run trains on 2006–2015 only.
- **Plan 4 does not loosen the model year.** The name match is looser. Punctuation is stripped. Hybrid, plug-in, CNG, electric, and diesel variants are dropped unless the Edmunds name contains that word. After the slug, only a body or drive suffix is allowed (`pickup`, `2wd`, `wagon`, and similar). Rows need a parsed rating, a parsed horsepower, and a model year from 1990 through 2021. Other missing specs are filled with the training fold's mean, and a missingness flag is kept. `nhtsa_overall_stars` is taken from `cars_expanded.csv` (first row when the key is duplicated) and, for new rows, from `nhtsa_cache.json` when the expanded value is empty. The original EPA join is inferred, not recovered from source code: on rows that already have city MPG, this matcher agrees within 0.05 mpg on 1,939 of 2,733 and misses 603; the median absolute difference is 0. The learning curve holds out the first `GroupKFold` slice of the original cars. Training grows through nested subsets of the other original cars, then adds recovered cars. None of the 142 recovered cars shared a model with that test slice, so all 142 were eligible. A second comparison trains through 2015 with and without recovered cars from those years, and tests 2016–2021 on original cars only. Both of those models include stars, missingness flags, and a loose-match flag, so the "original only" row is not the plain spec Extra Trees from notebooks 05–08. That keeps the comparison to extra rows, not to extra columns.
- **Plan 5 uses the saved GMM probabilities, not a mixture refit inside each fold.** `modeling_with_gmm.csv` was fit on all 2,716 rows with the rating held out, so a test row influenced its own cluster. The hard cluster id is not added. `log1p` of the raw complaint count replaces the mean-filled complaints column; missing complaints become 0 and keep a missingness flag. City MPG, highway MPG, and `epa_source_year` are dropped. Permutation importance (5 repeats) and the two partial-dependence curves use the first random fold, not the full cross-validation. Partial dependence is computed by column index because the matrix passed to scikit-learn is a NumPy array.

## Results

**1. Review text.** The short review fields are a lower ceiling than the spec table, not a higher one. Text-only Ridge: random R² 0.459, unseen models 0.158, future years 0.075. Extra Trees on the text SVD is similar or worse (future R² −0.069). Specs plus text: random R² 0.651 (below 0.670), unseen 0.377 (above 0.368), future 0.230 (above 0.221). MAE on the two harder splits barely moves. Strengths and weaknesses do not contain a rating signal the specs are missing.

**2. Unseen car models.** Dropping brand hurts every family. Target-encoded brand is the best treatment for both tree models. Published scores, after the refit:

| Model | R² random | MAE random | R² unseen | MAE unseen | R² future | MAE future |
|---|---:|---:|---:|---:|---:|---:|
| Extra Trees, notebook 05 settings | 0.670 | 0.170 | 0.368 | 0.258 | 0.221 | 0.315 |
| Extra Trees, target-encoded brand, `max_features=1`, `min_samples_leaf=5`, unlimited depth | 0.641 | 0.185 | 0.435 | 0.244 | 0.217 | 0.320 |
| Histogram gradient boosting, target-encoded brand, learning rate 0.05, depth 6, `min_samples_leaf=20` | 0.651 | 0.183 | 0.440 | 0.241 | 0.250 | 0.315 |
| Ridge, one-hot brand, alpha 100 | 0.434 | 0.243 | 0.354 | 0.264 | 0.181 | 0.336 |
| Random forest, notebook 06 settings | 0.668 | 0.175 | 0.420 | 0.247 | 0.311 | 0.300 |

Unseen-model R² moves from about 0.37 to about 0.44. Random R² falls. Future-year MAE does not. The random forest reference still has the lowest future MAE in this notebook.

**3. Drift.** On 2016–2021, decade dummies give MAE 0.312 and the year-mean residual gives MAE 0.311 (R² 0.254). The numeric year is MAE 0.315. Training only on 2006–2015 is MAE 0.317. Year bins that put 2016–2021 in a column the training rows never vary on are worse (MAE 0.343, R² 0.075). The ~0.3 star future error does not shrink in any useful way. Same-year (random) scores get slightly worse when the numeric year is replaced.

**4. Recovered rows.** 142 cars come back. 126 are loose name matches that had no EPA city MPG; the other 16 already had EPA numbers and were dropped anyway (several have no transmission string). Their mean rating is 4.42, against 4.32 on the original table. Mazda, Honda, and Ford account for most of them. On one unseen-model fold of the original cars, MAE goes from 0.2413 with all original training rows to 0.2405 after adding the 142. R² goes from 0.402 to 0.400. On 2016–2021 original cars, MAE goes from 0.3203 to 0.3206. Extra cars do not help.

**5. Expanded specs.** Random R² 0.660, unseen 0.358, future 0.206. All three are worse than the spec Extra Trees. On one holdout, `log_complaints` and `gmm_prob_4` are in the top 12 permutation importances. The other new columns are near zero. The partial-dependence curves are in the notebook. Features the trees had not seen do not buy accuracy on this table, including on the random split.
