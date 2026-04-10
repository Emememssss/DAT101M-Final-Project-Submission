import pandas as pd
import plotly.graph_objects as go
from charts import COLOR_GENDER_MALE, COLOR_GENDER_FEMALE

GENDER_COLORS = {"Male": COLOR_GENDER_MALE, "Female": COLOR_GENDER_FEMALE}
GENDER_ORDER = ["Male", "Female"]


def create_gender_collation_bar(df, countries, antibiotic, year, gender, selected_country=None):
    """Returns a Plotly Figure showing one bar per country for a single gender."""
    g_data = df[
        (df["antibiotic"] == antibiotic)
        & (df["year"] == year)
        & (df["gender"] == gender)
        & (df["country"].isin(countries))
    ].copy()

    color = GENDER_COLORS.get(gender, "darkgray")

    if g_data.empty:
        fig = go.Figure()
        fig.update_layout(
            xaxis=dict(title="Country", showticklabels=False),
            yaxis=dict(title="% Resistant", showticklabels=False),
            margin=dict(l=50, r=20, t=40, b=40),
            height=340,
            annotations=[dict(
                text=f"No {gender} data available for {year}.",
                xref="paper", yref="paper",
                x=0.5, y=0.5,
                showarrow=False,
                font=dict(size=14, color="slategray"),
                align="center",
            )],
        )
        return fig

    # Preserve selection order
    g_data["country"] = pd.Categorical(g_data["country"], categories=countries, ordered=True)
    g_data = g_data.sort_values("country")

    if selected_country is None:
        opacities = 0.85
    else:
        opacities = [1.0 if c == selected_country else 0.2 for c in g_data["country"]]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=g_data["country"],
        y=g_data["pctR"],
        name=gender,
        marker=dict(color=color, opacity=opacities),
        hovertemplate=(
            "<b>%{x}</b><br>"
            f"{gender} Resistance: %{{y:.1f}}%<br>"
            f"{antibiotic}, {year}"
            "<extra></extra>"
        ),
    ))

    fig.update_layout(
        xaxis=dict(title="Country"),
        yaxis=dict(ticksuffix="%", rangemode="tozero", title="% Resistant"),
        margin=dict(l=50, r=20, t=40, b=40),
        height=340,
        showlegend=False,
    )

    return fig


def create_gender_bar(df, country, antibiotic, year=2024):
    """Returns a Plotly Figure showing Male vs Female %R for a single country."""
    c_data = df[
        (df["country"] == country)
        & (df["antibiotic"] == antibiotic)
        & (df["year"] == year)
    ].copy()

    if c_data.empty:
        latest = df[
            (df["country"] == country)
            & (df["antibiotic"] == antibiotic)
        ]["year"].max()
        note = (
            f"No data available for {year}.<br>Latest available: {int(latest)}"
            if pd.notna(latest)
            else f"No data available for {year}."
        )
        fig = go.Figure()
        fig.update_layout(
            xaxis=dict(title="Gender", showticklabels=False),
            yaxis=dict(title="% Resistant", showticklabels=False),
            margin=dict(l=50, r=20, t=40, b=40),
            height=340,
            annotations=[dict(
                text=note,
                xref="paper", yref="paper",
                x=0.5, y=0.5,
                showarrow=False,
                font=dict(size=14, color="slategray"),
                align="center",
            )],
        )
        return fig

    c_data = c_data.set_index("gender").reindex(GENDER_ORDER).reset_index()

    fig = go.Figure()

    for gender in GENDER_ORDER:
        g_data = c_data[c_data["gender"] == gender]

        deviations = []
        for _, row in g_data.iterrows():
            if "nationalAvg" in g_data.columns and row.get("nationalAvg"):
                diff = round(row["pctR"] - row["nationalAvg"], 1)
                sign = "+" if diff >= 0 else ""
                deviations.append(f"{sign}{diff}%")
            else:
                deviations.append("N/A")

        fig.add_trace(go.Bar(
            x=g_data["gender"],
            y=g_data["pctR"],
            name=gender,
            marker_color=GENDER_COLORS.get(gender, "darkgray"),
            marker_opacity=0.85,
            customdata=[[d] for d in deviations],
            hovertemplate=(
                f"<b>{country}</b> - %{{x}}<br>"
                "vs. National Average: %{customdata[0]}<br>"
                f"{antibiotic}, {year}"
                "<extra></extra>"
            ),
        ))

    fig.update_layout(
        barmode="group",
        xaxis=dict(title="Gender"),
        yaxis=dict(ticksuffix="%", rangemode="tozero", title="% Resistant"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
        margin=dict(l=50, r=20, t=40, b=40),
        height=340,
    )

    return fig
