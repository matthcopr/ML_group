# Fold-ins: improvement ideas round 2

Plan: [`brain/plans/improvement-ideas-2.md`](../plans/improvement-ideas-2.md).

Implemented in [`notebooks/08_followups.ipynb`](../../notebooks/08_followups.ipynb). Notebooks 01–07 were not edited. A one-off runner executed the notebook and was deleted. Re-running does not change `modeling.csv`.

The catalog line that said notebook 08 was not in the repo was updated after the run.

## Deviations

- **Plan 1 used sample weights only.** The plan also allowed a pinball/quantile loss. That alternative was not fit. Weights are inverse bin frequency on three bins (below 4.0, 4.0–4.4, 4.5 and up): `n / (3 * count of that bin)` inside each training fold.
- **Plan 3 did not add a residual forest on top of the detector.** The plan said not to feed the predicted class into a residual model unless that combination beat plain Extra Trees. The check used the training-fold mean of the predicted class (below 4.0 vs not). That check lost on every split, so no residual model was added.
- **Plan 4 residual is fit on in-sample global predictions** for training SUVs. Held-out SUVs are still the scored rows. The notebook says this in the section intro.
- **Plan 5 calibration is one car-model `GroupKFold` slice** of the training fold (about 20%), not a random 20%. The half-width is the split-conformal rank `ceil((n_cal + 1) * 0.90)`, capped at the largest calibration residual. The plan's formula `(1 − α)(1 + 1/n)` is the same idea.
- **Tiny EPA classes were not given their own forests.** The plan said pickups and vans cannot support one. Only the two small-SUV classes were modeled (311 cars).

## Results

**1. Reweighting.** Almost no change. Random-split MAE on cars below 4.0 goes from 0.311 to 0.305, and bias from −0.241 to −0.234. Overall R² falls from 0.670 to 0.669. On unseen models and on 2016–2021 the below-4.0 MAE barely moves, and MAE on 4.5+ cars gets slightly worse. Inverse-frequency weights do not fix the tail.

**2. Brand × year map.** After 2018, the most negative mean residuals (model too high) are Jeep (−0.10, n=23) and Infiniti (−0.09, n=18). Audi is only −0.06 across 99 cars. GMC’s brand average is slightly positive (+0.01) even though individual 2021 Yukons are among the worst single misses. There is no clean “Audi and GMC turned harsh after 2018” block. The heatmap is in the notebook.

**3. Below-4.0 detector.** Random split: precision 0.70, recall 0.60, F1 0.65. Unseen models: recall falls to 0.27. Future years: recall 0.49. The class-mean regressor is much worse than plain Extra Trees on every split (random MAE 0.28 vs 0.17). The notebook 07 Audi/Jeep misses (ratings 2.0–3.0) are not flagged; predicted probability of “below 4.0” is about 0.19–0.43. The 2021 Yukon XL (actual 4.9, predicted 2.8) is flagged, which is the opposite error.

**4. Small SUVs.** Global Extra Trees is best or tied. Random-split MAE: global 0.260, SUV-only 0.265, residual 0.262. Unseen-model MAE: 0.320 vs 0.333 vs 0.320. Future-year R² is negative for all three. A separate small-SUV forest does not help.

**5. Intervals.** Nominal 90% coverage. Random split covers 94.6% with mean width 1.06 stars. Unseen models cover 89.9% (on target) at a similar width. Future years cover only 81.8%. Cars below 4.0 are under-covered on every split (82%, 65%, 68%). The bands are about a star wide, and they miss the low-rated cars the point model already gets wrong.
