import os
import pandas as pd

# data directory paths
_BASE = os.path.dirname(__file__)
# _DATA_DIR = os.path.join(_BASE, "data", "mock")
_DATA_DIR = os.path.join(_BASE, "data", "real")

# column name mapping
COLUMN_MAP = {
    "RegionName": "country",   # ECDC country name field
    "N":          "n",         # N-isolates (uppercase in real data)
}

# load dataframes
_STR_COLS = {"iso2": str, "iso3": str, "country": str, "antibiotic": str}

df_resistance = pd.read_csv(os.path.join(_DATA_DIR, "resistance.csv"))
df_resistance = df_resistance.rename(columns=COLUMN_MAP)
for _col in ["n", "ciLo", "ciHi", "region", "pop", "source"]:
    if _col not in df_resistance.columns:
        df_resistance[_col] = None
df_resistance = df_resistance.dropna(subset=["iso3", "country", "antibiotic", "year", "pctR"], how="all")
df_resistance = df_resistance[df_resistance["antibiotic"] != "aminopenicillins"]

df_age = pd.read_csv(os.path.join(_DATA_DIR, "resistance_age.csv"),
                     dtype={**_STR_COLS, "ageGroup": str})
df_age = df_age.rename(columns=COLUMN_MAP)
df_age = df_age.loc[:, ~df_age.columns.str.startswith("Unnamed")]
# normalize ageGroup format to match AGE_ORDER
df_age["ageGroup"] = (
    df_age["ageGroup"]
    .str.replace(r"^Ages\s+", "", regex=True)
    .str.replace("-", "–")
)
if "n" not in df_age.columns:
    df_age["n"] = None
df_age = df_age.dropna(subset=["iso3", "country", "antibiotic", "year", "pctR"], how="all")
df_age = df_age[df_age["antibiotic"] != "aminopenicillins"]

df_gender = pd.read_csv(os.path.join(_DATA_DIR, "resistance_gender.csv"),
                        dtype={**_STR_COLS, "gender": str})
df_gender = df_gender.rename(columns=COLUMN_MAP)
df_gender = df_gender.loc[:, ~df_gender.columns.str.startswith("Unnamed")]
if "n" not in df_gender.columns:
    df_gender["n"] = None
df_gender = df_gender.dropna(subset=["iso3", "country", "antibiotic", "year", "pctR"], how="all")
df_gender = df_gender[df_gender["antibiotic"] != "aminopenicillins"]

# compute year-on-year change if not in data
if "yoy" not in df_resistance.columns:
    df_resistance = df_resistance.sort_values(["iso3", "antibiotic", "year"])
    df_resistance["yoy"] = (
        df_resistance.groupby(["iso3", "antibiotic"])["pctR"]
        .diff()
        .round(1)
    )

# compute national average if not in data
if "nationalAvg" not in df_age.columns or "nationalAvg" not in df_gender.columns:
    avg_map = (
        df_resistance[["iso3", "year", "antibiotic", "pctR"]]
        .drop_duplicates(["iso3", "year", "antibiotic"])
        .rename(columns={"pctR": "nationalAvg"})
    )
    if "nationalAvg" not in df_age.columns:
        df_age = df_age.merge(avg_map, on=["iso3", "year", "antibiotic"], how="left")
    if "nationalAvg" not in df_gender.columns:
        df_gender = df_gender.merge(avg_map, on=["iso3", "year", "antibiotic"], how="left")

# derived lookups for dropdowns
ALL_COUNTRIES = sorted(df_resistance["country"].unique())
ALL_ANTIBIOTICS = sorted(df_resistance["antibiotic"].unique())
ALL_YEARS = sorted(df_resistance["year"].unique())
YEAR_MIN = int(min(ALL_YEARS))
YEAR_MAX = int(max(ALL_YEARS))
