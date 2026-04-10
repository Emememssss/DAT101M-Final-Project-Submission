import plotly.graph_objects as go
from charts import CMP_PALETTE


def create_trend_line(df, countries, antibiotic, selected_country=None):
    """Returns a Plotly Figure: line chart of %R over years with rich hover."""
    filtered = df[
        (df["country"].isin(countries)) & (df["antibiotic"] == antibiotic)
    ]

    fig = go.Figure()

    for i, country in enumerate(countries):
        c_data = filtered[filtered["country"] == country].sort_values("year")
        color = CMP_PALETTE[i % len(CMP_PALETTE)]
        is_selected = selected_country is None or country == selected_country
        opacity = 1.0 if is_selected else 0.15
        line_width = 2 if is_selected else 1

        # Build customdata for hover
        customdata_cols = ["n", "yoy"]
        for col in customdata_cols:
            if col not in c_data.columns:
                c_data = c_data.copy()
                c_data[col] = ""
        customdata = c_data[customdata_cols].values

        fig.add_trace(go.Scatter(
            x=c_data["year"],
            y=c_data["pctR"],
            name=country,
            mode="lines+markers",
            opacity=opacity,
            line=dict(color=color, width=line_width),
            marker=dict(size=7, color="white", symbol="circle", line=dict(color="black", width=2)),
            customdata=customdata,
            hovertemplate=(
                f"<b>{country}</b> - %{{x}}<br>"
                "Total Number of Samples: %{customdata[0]:,}<br>"
                "Year-on-Year Change: %{customdata[1]}%<br>"
                f"{antibiotic}"
                "<extra></extra>"
            ),
        ))

    fig.update_layout(
        xaxis=dict(dtick=2, title="Year"),
        yaxis=dict(ticksuffix="%", rangemode="tozero", title="% Resistant"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
        margin=dict(l=50, r=20, t=40, b=40),
        height=340,
    )

    return fig
