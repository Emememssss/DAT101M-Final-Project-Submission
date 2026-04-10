import pandas as pd
import plotly.graph_objects as go
from charts import CMP_PALETTE


AGE_ORDER = ["0–4", "5–18", "19–64", "65+"]


def create_age_bar(df, countries, antibiotic, year=2024, selected_country=None):
    """Returns a Plotly Figure: grouped bar chart by age group."""
    filtered = df[
        (df["country"].isin(countries))
        & (df["antibiotic"] == antibiotic)
        & (df["year"] == year)
    ].copy()

    fig = go.Figure()

    for i, country in enumerate(countries):
        c_data = filtered[filtered["country"] == country]
        # Order by AGE_ORDER
        c_data = c_data.set_index("ageGroup").reindex(AGE_ORDER).reset_index()

        if c_data["pctR"].isna().all():
            latest = df[
                (df["country"] == country)
                & (df["antibiotic"] == antibiotic)
            ]["year"].max()
            label = (
                f"{country}: no data for {year} (latest: {int(latest)})"
                if pd.notna(latest)
                else f"{country}: no data for {year}"
            )
            fig.add_annotation(
                text=label,
                xref="paper", yref="paper",
                x=0.5, y=0.5 - (0.12 * i),
                showarrow=False,
                font=dict(size=12, color="slategray"),
                align="center",
            )
            continue

        color = CMP_PALETTE[i % len(CMP_PALETTE)]
        opacity = 1.0 if (selected_country is None or country == selected_country) else 0.2

        # Compute deviation from national avg
        deviations = []
        for _, row in c_data.iterrows():
            if "nationalAvg" in c_data.columns and row.get("nationalAvg"):
                diff = round(row["pctR"] - row["nationalAvg"], 1)
                sign = "+" if diff >= 0 else ""
                deviations.append(f"{sign}{diff}%")
            else:
                deviations.append("N/A")

        fig.add_trace(go.Bar(
            x=c_data["ageGroup"],
            y=c_data["pctR"],
            name=country,
            marker=dict(color=color, opacity=opacity),
            customdata=[[d] for d in deviations],
            hovertemplate=(
                f"<b>{country}</b> - Age %{{x}}<br>"
                "vs. National Average: %{customdata[0]}<br>"
                f"{antibiotic}, {year}"
                "<extra></extra>"
            ),
        ))

    fig.update_layout(
        barmode="group",
        xaxis=dict(title="Age Group", categoryorder="array", categoryarray=AGE_ORDER),
        yaxis=dict(ticksuffix="%", rangemode="tozero", title="% Resistant"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
        margin=dict(l=50, r=20, t=40, b=40),
        height=340,
    )

    return fig
