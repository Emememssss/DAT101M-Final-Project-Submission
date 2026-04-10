import pandas as pd
import plotly.graph_objects as go
from charts import CENTROIDS

HOVER_FIELDS = {
    "n":      {"label": "Total Number of Samples", "fmt": lambda v: f"{int(v):,}"},
    "yoy":    {"label": "Year-on-Year Change",      "fmt": lambda v: f"{v}%"},
    "region": {"label": "Region",                   "fmt": lambda v: f"{v} Europe"},
    "pop":    {"label": "Population",               "fmt": lambda v: str(v)},
}


def _is_empty(v):
    return pd.isna(v) or str(v).strip() in ("", "nan", "None")


def create_choropleth(df, year, antibiotic, selected_iso=None):
    """Returns a Plotly Figure: choropleth map of Europe with ISO labels."""
    filtered = df[(df["year"] == year) & (df["antibiotic"] == antibiotic)].copy()

    # Build per-row hover text (omits fields with null/empty values)
    hover_texts = []
    for _, row in filtered.iterrows():
        lines = [
            f"<b>{row['country']}</b> ({row['iso3']})",
            f"{row['antibiotic']}, {row['pctR']:.1f}%",
        ]
        for col, cfg in HOVER_FIELDS.items():
            if col in row and not _is_empty(row[col]):
                lines.append(f"{cfg['label']}: {cfg['fmt'](row[col])}")
        hover_texts.append("<br>".join(lines))

    # Choropleth trace
    fig = go.Figure()

    # Border widths: highlight selected country
    marker_line_widths = []
    marker_line_colors = []
    for iso in filtered["iso3"]:
        if selected_iso and iso == selected_iso:
            marker_line_widths.append(3)
            marker_line_colors.append("darkblue")
        else:
            marker_line_widths.append(0.5)
            marker_line_colors.append("white")

    fig.add_trace(go.Choropleth(
        locations=filtered["iso3"],
        z=filtered["pctR"],
        text=hover_texts,
        colorscale=[
            [0,   "pink"],
            [0.5, "tomato"],
            [1,   "darkred"],
        ],
        zmin=0,
        zmax=60,
        marker_line_width=marker_line_widths,
        marker_line_color=marker_line_colors,
        colorbar=dict(title="% R", ticksuffix="%", len=0.6),
        hovertemplate="%{text}<extra></extra>",
    ))

    # ISO3 labels overlay
    lats, lons, texts = [], [], []
    iso_set = set(filtered["iso3"])
    for iso, (lat, lon) in CENTROIDS.items():
        if iso in iso_set:
            lats.append(lat)
            lons.append(lon)
            texts.append(iso)

    text_colors = [
        "darkblue" if (selected_iso and t == selected_iso) else "#333"
        for t in texts
    ]

    fig.add_trace(go.Scattergeo(
        lat=lats,
        lon=lons,
        text=texts,
        mode="text",
        textfont=dict(size=9, color=text_colors, family="Arial Black"),
        showlegend=False,
        hoverinfo="skip",
    ))

    fig.update_geos(
        scope="europe",
        showframe=False,
        showcoastlines=True,
        coastlinecolor="silver",
        showland=True,
        landcolor="whitesmoke",
        projection_type="natural earth",
    )

    fig.update_layout(
        margin=dict(l=0, r=0, t=10, b=0),
        height=520,
    )

    return fig
