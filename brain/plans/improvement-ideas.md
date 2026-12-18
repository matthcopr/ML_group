# Improvement ideas (round 1)

Extra Trees is about **R² 0.67** on a random split and about **0.37 / 0.28** on unseen car models / brands ([`notebooks/06_final_comparison.ipynb`](../../notebooks/06_final_comparison.ipynb)). Chasing random-split R² further on the current spec table is the wrong target. Score new work on unseen-model `GroupKFold` and at least one temporal split.

**Status:** items 1–5 are implemented in [`notebooks/09_round1_plans.ipynb`](../../notebooks/09_round1_plans.ipynb). Deviations and scores are in [`brain/fold-ins/improvement-ideas.md`](../fold-ins/improvement-ideas.md). Item 6 is in [`notebooks/07_error_structure.ipynb`](../../notebooks/07_error_structure.ipynb). A second catalog, already run in notebook 08, is [`improvement-ideas-2.md`](improvement-ideas-2.md).

## 1. Review text as a ceiling, not as a fair spec model

**Why.** [`scripts/lin_regression_prep.py`](../../scripts/lin_regression_prep.py) drops `full description`, `GPT-2 summarization`, `keywords`, `strengths`, and `weaknesses`. Those fields are the review that produced the rating.

**What.** Bag-of-words or TF-IDF on strengths/weaknesses. Compare text-only vs specs-only vs both.

**Score.** Same group and year splits as notebooks 05–06.

**Risk.** Using the review that assigned the stars is leakage. A text model is a language ceiling, not a better spec model.

## 2. Train and select models for unseen car models

**Why.** Random R² is inflated because years of the same model leak across folds (notebook 05).

**What.** Tune Extra Trees / HistGradientBoosting / linear with `GroupKFold` on `car model` (still in [`data/intermediate/cleaned_cars_data_1.csv`](../../data/intermediate/cleaned_cars_data_1.csv)). Try dropping `car brand` one-hot, or out-of-fold target encoding of brand.

**Score.** Success is raising unseen-model R² from ~0.37, even if random R² falls.

**Risk.** Brand encoding fitted on the full table leaks.

## 3. Model rating-scale drift without a straight line

**Why.** Notebook 06’s year-trend hybrid failed because ratings rose until ~2005 then fell.

**What.** Year bins / decade dummies; train only on post-2005; residual from the training window’s year-specific mean; report a same-year vs future-year score separately.

**Score.** Shrink the ~0.3-star future-year error, or show that it cannot shrink.

**Risk.** A line through all years is nearly flat and will not continue.

## 4. Recover rows, missingness, and the missing join

**Why.** 3,463 → 2,716 is mostly missing EPA city MPG and missing ratings ([`docs/DATA.md`](../../docs/DATA.md)). Mean-fill hides which NHTSA/width/displacement values were missing.

**What.** Rebuild or document the EPA/NHTSA join; missingness indicators; keep `nhtsa_overall_stars`; a looser EPA match so more rows survive.

**Score.** Learning curve with real extra cars, not duplicated years (notebook 05).

**Risk.** A looser join can attach the wrong EPA variant.

## 5. Spec engineering that trees never got

**Why.** GMM clusters exist only on the neural-net path. Trees never saw power-to-weight, log(complaints), missingness flags, or a de-duplicated MPG set.

**What.** Extra Trees on that expanded spec set. Read permutation importance and partial dependence as in notebook 05.

**Score.** Random, unseen-model, and year splits on the same 2,716 rows.

**Risk.** New features that only help random CV are memorizing.

## 6. Error structure and ordinal ratings (done)

Implemented in notebook 07. Clipping does not help. Rounding barely helps. A three-bin two-stage model is worse. Leftover error is cars below 4.0 stars, which the model scores too high. See [`brain/fold-ins/error-structure.md`](../fold-ins/error-structure.md).
