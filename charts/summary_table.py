from charts import COLOR_RESISTANCE_HIGH, COLOR_RESISTANCE_MED, COLOR_RESISTANCE_LOW


def resistance_color(pctR):
    """Return color based on resistance thresholds."""
    if pctR > 50:
        return COLOR_RESISTANCE_HIGH
    elif pctR > 35:
        return COLOR_RESISTANCE_MED
    return COLOR_RESISTANCE_LOW


def _yoy_indicator(yoy):
    """Return a plain-text YoY indicator with Unicode arrows."""
    if yoy is None or yoy == "" or (isinstance(yoy, float) and str(yoy) == "nan"):
        return "N/A"
    yoy = float(yoy)
    if yoy > 0:
        return f"▲ +{yoy}%"
    elif yoy < 0:
        return f"▼ {yoy}%"
    return "● 0.0%"


def _is_empty(v):
    """Return True if value is None, NaN, or blank string."""
    if v is None:
        return True
    if isinstance(v, float) and str(v) in ("nan", "inf"):
        return True
    return str(v).strip() in ("", "nan", "None")


def build_tooltip_data(df_all, year, data_rows):
    """Build per-row tooltips showing all antibiotics for each country."""
    tooltip_data = []

    for row in data_rows:
        iso = row["ISO"]

        # Get all antibiotics for this country+year
        country_data = df_all[(df_all["iso3"] == iso) & (df_all["year"] == year)]
        if country_data.empty:
            tooltip_data.append({"Country": {"value": "", "type": "markdown"}})
            continue

        first = country_data.iloc[0]
        country_name = first["country"]
        region = first.get("region", "")
        pop = first.get("pop", "")

        # build tooltip text
        lines = [f"**{country_name}** ({iso})  "]
        if not _is_empty(region):
            lines.append(f"Region: {region} Europe  ")
        if not _is_empty(pop):
            lines.append(f"Population: {pop}  ")
        lines.append(f"Year: {year}  ")
        lines.extend(["", "---", "", "**ALL ANTIBIOTIC CLASSES**", ""])

        for _, r in country_data.iterrows():
            yoy_text = _yoy_indicator(r.get("yoy", None))
            lines.append(f"{r['antibiotic']}: **{r['pctR']}%** {yoy_text}  ")

        lines.extend(["", "---", "", "Source: European surveillance atlas of infectious diseases"])

        tooltip_data.append({
            "Country": {"value": "\n".join(lines), "type": "markdown"},
        })

    return tooltip_data


def create_summary_table(df, year, antibiotic):
    """Returns (columns, data, style_data_conditional, tooltip_data) for a dash_table.DataTable."""
    filtered = df[(df["year"] == year) & (df["antibiotic"] == antibiotic)].copy()
    filtered = filtered.sort_values("pctR", ascending=False)

    display = filtered[["country", "iso3", "pctR", "n"]].copy()
    display.columns = ["Country", "ISO", "% Resistant", "N Isolates"]
    display["% Resistant"] = display["% Resistant"].round(1)

    columns = [
        {"name": "Country", "id": "Country"},
        {"name": "% Resistant", "id": "% Resistant", "type": "numeric"},
    ]
    if display["N Isolates"].notna().any():
        columns.append({"name": "N Isolates", "id": "N Isolates", "type": "numeric"})
    data = display.to_dict("records")

    # Conditional styling: color-code the % Resistant cells
    style_data_conditional = []
    for row in data:
        pct = row["% Resistant"]
        color = resistance_color(pct)
        style_data_conditional.append({
            "if": {
                "filter_query": f'{{ISO}} = "{row["ISO"]}"',
                "column_id": "% Resistant",
            },
            "color": "black",
            "fontWeight": "bold",
        })

    # Build rich tooltips showing all antibiotics per country
    tooltips = build_tooltip_data(df, year, data)

    return columns, data, style_data_conditional, tooltips
