"""
Usage (paths default relative to the repo root, not the current directory):
    python scripts/lin_regression_prep.py [input_csv] [output_csv]

Default input:  data/intermediate/cleaned_cars_data_1.csv
Default output: data/processed/modeling.csv
"""
import re
import sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent

if len(sys.argv) > 1:
    INPUT = sys.argv[1]
else:
    INPUT = ROOT / "data" / "intermediate" / "cleaned_cars_data_1.csv"

if len(sys.argv) > 2:
    OUTPUT = sys.argv[2]
else:
    OUTPUT = ROOT / "data" / "processed" / "modeling.csv"

df = pd.read_csv(INPUT)

# strip whitespace
for col in df.columns:
    if not pd.api.types.is_numeric_dtype(df[col]):
        df[col] = df[col].str.strip()

# width remove "in" from end
WIDTH = "overall width without mirrors"
df[WIDTH] = pd.to_numeric(df[WIDTH].str.replace("in.", "", regex=False).str.strip(), errors="coerce")
df = df.rename(columns={WIDTH: "width"})

# fill missing values with the column mean
for col in ["nhtsa_recalls", "nhtsa_complaints", "epa_displacement_l", "width"]:
    df[col] = df[col].fillna(df[col].mean())

# fix engine_type rows where horsepower text landed in the column.
bad_engine = df["engine_type"].str.startswith("Horsepower", na=False)
df.loc[bad_engine, "engine_type"] = "Fuel cell electric"

# drop ID / free-text / epa_fe_score columns and car model
df = df.drop(columns=[
    "url",
    "car full name",
    "full description",
    "GPT-2 summarization",
    "keywords",
    "strengths",
    "weaknesses",
    "car model",
    "epa_fe_score",
    "word count for  GPT-2 Summarization",
    "word count for full description"
])

# split transmission into gear count + manual/automatic
def gear_count(t):
    m = re.match(r"(\d+)-speed", str(t))
    if m:
        return int(m.group(1))
    else:
        return 0

def is_manual(t):
    t = str(t).lower()
    if "manual" in t:
        return 1
    else: 
        return 0

df["gear_count"] = df["transmission"].apply(gear_count)
df["is_manual"] = df["transmission"].apply(is_manual)
df = df.drop(columns=["transmission"])

# checks
remaining_na = df.isna().sum()
assert remaining_na.sum() == 0, f"Missing values remain:\n{remaining_na[remaining_na > 0]}"
assert not df["engine_type"].str.startswith("Horsepower").any()

# save
df.to_csv(OUTPUT, index=False)
print(f"Saved {OUTPUT}: {df.shape[0]} rows x {df.shape[1]} columns")