# Improvement ideas (round 2)

Another large jump in **random-split R²** on the current 2,716-row spec table is unlikely. Extra Trees is already about 0.67 there ([`notebooks/06_final_comparison.ipynb`](../../notebooks/06_final_comparison.ipynb)). Notebook 07 showed that clipping, rounding, and a three-bin two-stage model do not help. The leftover error is structural: the model pulls low-rated cars toward about 4 stars (MAE 0.31 on the 498 cars below 4.0).

The scores that can still move are **unseen-model R² (~0.37)** and **future-year MAE (~0.31)**, plus *why* later Audi/GMC rows are scored as average cars.

Round-1 items 1–5 (review text, group-aware training, rating-scale drift, recovering dropped rows, spec engineering) are still open and still the higher-value accuracy work. They are in [`improvement-ideas.md`](improvement-ideas.md). The five plans below do not repeat those. They are implemented in [`notebooks/08_followups.ipynb`](../../notebooks/08_followups.ipynb). Notebooks 01–07 are unchanged. Deviations and results are in [`brain/fold-ins/improvement-ideas-2.md`](../fold-ins/improvement-ideas-2.md).

Each accuracy idea is scored on random 5-fold, unseen-model `GroupKFold`, and train-through-2015 / test 2016–2021.

## 1. Reweight the 498 cars below 4.0

**Why.** Notebook 07: MAE 0.31 and bias −0.24 on cars below 4.0 (random split); worse on unseen models.

**What.** Extra Trees with sample weights inverse to rating-bin frequency (below 4.0 / 4.0–4.4 / 4.5 and up). Same hyperparameters as notebooks 05–07.

**Score.** Overall MAE/R² and MAE on the below-4.0 subset, on all three splits.

**Risk.** Inflating error on the common 4.5+ cars.

## 2. Brand × year residual map

**Why.** Worst misses in notebook 07 are later cars scored near 4 stars: Audi A7 2019/2020, Q5/Q3 2019–2021, GMC Yukon/Yukon-XL 2021.

**What.** Mean residual (actual − predicted) by brand and year from unweighted out-of-fold Extra Trees. Heatmap. Insight only: do not add brand×year interactions to the model.

**Score.** None. This is a description of residuals, not a new predictor.

**Risk.** Brand×year features would leak on random splits and fail on future years.

## 3. Binary “below 4.0” detector

**Why.** Notebook 07’s two-stage regressor lost on every split. A classifier (dud vs not) can still be useful.

**What.** Extra Trees classifier, same tree settings. Precision, recall, and F1 on each split. Confusion on the Audi/GMC rows from notebook 07. Do not feed the predicted class into a residual regressor unless the classifier plus a simple adjustment beats plain Extra Trees on group and year splits.

**Score.** Precision/recall/F1, plus that optional regression comparison.

**Risk.** A rare-class detector can look good on accuracy and still miss the duds.

## 4. Separate models for hard EPA classes

**Why.** Small SUVs have about 0.26 random-split MAE; two-seaters and cargo vans are about 0.06.

**What.** The same Extra Trees trained only on `Small Sport Utility Vehicle 2WD` and `4WD`. Also a class-specific residual on top of the global model. Score only inside those classes.

**Score.** Group and year splits restricted to small SUVs.

**Risk.** Small classes (pickups, vans) cannot support their own forest; this plan does not train those.

## 5. Prediction intervals instead of another point score

**Why.** Future-year MAE is already about 0.31 stars.

**What.** Inductive conformal intervals from Extra Trees absolute residuals, calibrated on training data only (90% nominal coverage). Report coverage and mean interval width on 2016–2021 and on unseen models.

**Score.** Coverage and width, not R².

**Risk.** A split conformal interval is exchangeable only if the test cars look like the calibration cars. Future years may under-cover.
