import pandas as pd


def create_raw_resistance_table(df):
    """Returns (columns, data) for the resistance DataTable."""
    display = df.sort_values(["country", "antibiotic", "year"])[
        ["country", "iso3", "year", "antibiotic", "pctR", "n", "yoy"]
    ].copy()
    display.columns = ["Country", "ISO", "Year", "Antibiotic", "%R", "N Isolates", "% YoY"]

    columns = [{"name": c, "id": c} for c in display.columns]
    data = display.to_dict("records")
    return columns, data


def create_raw_age_table(df):
    """Returns (columns, data) for the age DataTable."""
    display = df.sort_values(["country", "antibiotic", "year", "ageGroup"])[
        ["country", "iso3", "year", "antibiotic", "ageGroup", "pctR", "nationalAvg"]
    ].copy()
    display.columns = ["Country", "ISO", "Year", "Antibiotic", "Age Group", "%R", "National Avg %R"]

    columns = [{"name": c, "id": c} for c in display.columns]
    data = display.to_dict("records")
    return columns, data


def create_raw_gender_table(df):
    """Returns (columns, data) for the gender DataTable."""
    display = df.sort_values(["country", "antibiotic", "year", "gender"])[
        ["country", "iso3", "year", "antibiotic", "gender", "pctR", "nationalAvg"]
    ].copy()
    display.columns = ["Country", "ISO", "Year", "Antibiotic", "Gender", "%R", "National Avg %R"]

    columns = [{"name": c, "id": c} for c in display.columns]
    data = display.to_dict("records")
    return columns, data


def create_raw_master_table(df_resistance, df_age, df_gender):
    """Returns (columns, data) for the master DataTable combining all three datasets."""
    # overall national rows
    overall = df_resistance[["country", "iso3", "year", "antibiotic", "pctR", "n", "yoy"]].copy()
    overall["ageGroup"] = None
    overall["gender"] = None
    overall["nationalAvg"] = None
    overall = overall[["country", "iso3", "year", "antibiotic", "ageGroup", "gender",
                        "pctR", "n", "nationalAvg", "yoy"]]

    # age group rows
    age = df_age[["country", "iso3", "year", "antibiotic", "ageGroup", "pctR", "n", "nationalAvg"]].copy()
    age["gender"] = None
    age["yoy"] = None
    age = age[["country", "iso3", "year", "antibiotic", "ageGroup", "gender",
               "pctR", "n", "nationalAvg", "yoy"]]

    # gender rows
    gen = df_gender[["country", "iso3", "year", "antibiotic", "gender", "pctR", "n", "nationalAvg"]].copy()
    gen["ageGroup"] = None
    gen["yoy"] = None
    gen = gen[["country", "iso3", "year", "antibiotic", "ageGroup", "gender",
               "pctR", "n", "nationalAvg", "yoy"]]

    # stack and sort
    master = pd.concat([overall, age, gen], ignore_index=True)
    master = master.sort_values(
        ["country", "year", "antibiotic", "ageGroup", "gender"],
        na_position="first",
    )

    master.columns = [
        "Country", "ISO", "Year", "Antibiotic",
        "Age Group", "Gender", "%R", "N Isolates",
        "National Avg %R", "% YoY",
    ]

    columns = [{"name": c, "id": c} for c in master.columns]
    data = master.to_dict("records")
    return columns, data
