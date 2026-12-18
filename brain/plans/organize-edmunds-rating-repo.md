---
name: Organize ML repo
overview: Reorganize this Edmunds-rating ML project so a newcomer can follow the data lineage and experiment story in order, without rewriting models or throwing away historical notebooks.
todos:
  - id: readme
    content: "Write README.md: question, data lineage, numbered reading order, results table, caveats, how to regenerate the modeling CSV"
    status: pending
  - id: data-docs
    content: "Write docs/DATA.md: sources, 3463→2716 drop, column dictionary, prep-script steps, missing join-code note"
    status: pending
  - id: move-data
    content: git mv CSVs into data/raw, data/intermediate, data/processed (optional clearer names); update paths in prep script and notebooks
    status: pending
  - id: move-notebooks
    content: git mv notebooks into notebooks/ with 01–06 prefixes; add a title markdown cell to notebooks that lack one
    status: pending
  - id: hygiene
    content: Add requirements.txt and .gitignore; include currently untracked Extra Trees and Final notebooks in the new layout
    status: pending
isProject: false
---

# Organize the Edmunds rating project

## What this repo actually is

The project predicts **Edmunds star ratings** from vehicle specs and safety/fuel-economy metadata. The modeling table is **2,716 cars**. There is no README, no reading order, and files from every stage sit mixed together.

The research story already exists in git and notebook dates; it is just unlabeled:

1. Scrape/collect Edmunds reviews
2. Join EPA fuel economy + NHTSA recalls/complaints
3. Clean to a numeric modeling table
4. Try linear regression, GMM clusters, a neural net, then tree ensembles
5. Find Extra Trees is best on random splits (~R² 0.67), then show that score **does not hold** on unseen models, unseen brands, or future years

```mermaid
flowchart TD
  edmunds["cars_descriptions_with_details.csv<br/>3463 Edmunds reviews"]
  epa["data/vehicles.csv<br/>EPA fuel economy"]
  nhtsa["data/nhtsa_cache.json<br/>NHTSA API cache"]
  expanded["data/cars_expanded.csv<br/>3463 rows, joined"]
  cleaned["data/cleaned_cars_data_1.csv<br/>2716 rows, parsed numbers"]
  model["data/cleaned_cars_data_lin_regression.csv<br/>2716 x 25 modeling table"]
  gmm["data/cleaned_cars_data_with_gmm.csv<br/>+ 8 GMM cluster features"]
  edmunds --> expanded
  epa --> expanded
  nhtsa --> expanded
  expanded --> cleaned
  cleaned --> model
  model --> gmm
  model --> lin["Linear_regression.ipynb"]
  model --> rf["Random_Forest.ipynb"]
  model --> extra["Extra_Trees_further_tests.ipynb"]
  model --> final["Final_experiments.ipynb"]
  gmm --> nn["Neural_network_rating.ipynb"]
  model --> gmmNb["GMM_clustering.ipynb"]
```

## What is currently confusing

- **No map.** Six notebooks and six CSVs at mixed locations, with names like `cleaned_cars_data_1.csv` that do not say what stage they are.
- **Raw Edmunds file is at the repo root** (`cars_descriptions_with_details.csv`, ~30 MB) while later stages live in `data/`.
- **Missing join code.** The Edmunds → EPA/NHTSA merge that produced `cars_expanded.csv` is not in the repo. Only the last prep step exists: [lin_regression_prep.py](lin_regression_prep.py).
- **Duplicate EDA.** [Linear_regression.ipynb](Linear_regression.ipynb) and [Random_Forest.ipynb](Random_Forest.ipynb) share the same early cells (same cell IDs). A reader will think they are two independent analyses.
- **GMM is a side path, not the main model.** GMM features are used in the neural net notebook, but the capstone notebooks ([Final_experiments.ipynb](Final_experiments.ipynb), Extra Trees) use the non-GMM table. That is easy to miss.
- **The strongest results are untracked.** `Extra_Trees_further_tests.ipynb` and `Final_experiments.ipynb` are not committed. `Random_Forest.ipynb` has uncommitted edits.
- **Early notebooks have no title markdown.** Linear, RF, NN, and GMM start as raw code, so you have to reverse-engineer the question.

Headline numbers already in the notebooks (for the README results table):

- Mean baseline: R² ≈ 0
- Linear regression: R² 0.44 (random CV); 0.35 unseen models; 0.13 unseen brands
- Neural net: R² 0.56 random; collapses on unseen brands (R² −1.58)
- Extra Trees (tuned): R² **0.67** random, MAE 0.17; **0.37** unseen models; **0.28** unseen brands
- Year-trend hybrid does not fix future-year drift (~0.3 star error)

## Target layout

Keep original filenames in git history, but put them in stage folders and number notebooks so the folder listing *is* the reading order.

```
README.md
docs/DATA.md
requirements.txt
.gitignore
scripts/lin_regression_prep.py
notebooks/
  01_linear_regression.ipynb          # was Linear_regression.ipynb
  02_gmm_clustering.ipynb
  03_neural_network.ipynb
  04_random_forest.ipynb
  05_extra_trees_diagnostics.ipynb
  06_final_comparison.ipynb
data/
  raw/
    edmunds_reviews.csv               # was cars_descriptions_with_details.csv
    epa_vehicles.csv                  # was data/vehicles.csv
    nhtsa_cache.json
  intermediate/
    cars_expanded.csv
    cleaned_cars_data_1.csv
  processed/
    modeling.csv                      # was cleaned_cars_data_lin_regression.csv
    modeling_with_gmm.csv
```

If renaming the CSVs feels too disruptive, keep the current CSV names and only move them into `raw/` / `intermediate/` / `processed/`. Numbering the notebooks is the important part.

**Out of scope:** rewriting models, deleting historical notebooks, re-running experiments, reconstructing the missing EPA/NHTSA join script.

## What to add so someone can follow along

### 1. README as the project map

Write [README.md](README.md) with:

- One-paragraph question: can specs + EPA + NHTSA predict Edmunds rating?
- Data lineage (the diagram above, in prose + a small table of file → rows → role)
- **Read these notebooks in this order** (01–06), one sentence each on what the notebook *concludes*
- Results table (random CV vs unseen model vs unseen brand)
- Honest caveats already in the notebooks: random-split R² is inflated by seeing the same car model across years; ratings drifted after ~2005; trees cannot extrapolate that drift
- How to regenerate the modeling table: `python scripts/lin_regression_prep.py`

### 2. Data dictionary

Write [docs/DATA.md](docs/DATA.md) covering:

- Sources: Edmunds reviews, EPA `vehicles.csv`, NHTSA cache keyed like `jeep|wrangler|1998`
- Drop from 3,463 → 2,716 (rows that could not be cleaned/joined)
- Modeling columns (the 25 in the lin-regression table, plus GMM extras)
- What [lin_regression_prep.py](lin_regression_prep.py) does: parse width, fill means, fix `engine_type`, drop text/IDs, split transmission into `gear_count` / `is_manual`
- Note that the Edmunds→EPA/NHTSA join code is **not in the repo**; only the outputs are

### 3. Number and introduce notebooks (light edits only)

Use `git mv` so history is preserved. At the top of each notebook that lacks one, add a short markdown cell: purpose, input CSV, and “read this after / before.”

| New name | Role |
|---|---|
| 01 linear | EDA + OLS; R² ~0.38–0.44. Shared EDA that RF later copied. |
| 02 GMM | 8 clusters by BIC; writes the GMM CSV. Side path. |
| 03 NN | MLP on GMM table; best “Wide 128” ~R² 0.53–0.56. |
| 04 RF | Tuning; Extra Trees edges RF (~0.67). |
| 05 Extra Trees | Importance, PDP, leave-one-brand-out, year split, unseen models. |
| 06 Final | Fair comparison on the same folds; generalization table. **Start here if you only have time for one notebook.** |

Update `read_csv` / `to_csv` paths after the data move. Do not strip stored outputs.

### 4. Small repo hygiene

- `requirements.txt`: pandas, numpy, scikit-learn, matplotlib, seaborn
- `.gitignore`: `__pycache__/`, `.ipynb_checkpoints/`, `.DS_Store`
- Commit the two currently untracked notebooks as part of the move (they *are* the capstone)

Do not gitignore the large CSVs; they are already tracked and the project cannot be understood without them.

## What this will feel like after

Someone opening the repo reads the README, then either jumps to `06_final_comparison.ipynb` for conclusions or walks 01→06 to see how the ideas accumulated. Data folders answer “where did this table come from?” without opening every notebook.
