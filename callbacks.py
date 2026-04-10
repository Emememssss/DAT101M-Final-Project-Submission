"""
Callbacks - wires user interactions to chart updates.
Includes map and table linking, country chips, year slider, and empty state.
"""

import pandas as pd
from dash import callback, Input, Output, State, no_update, html, dcc, ctx

from data_loader import df_resistance, df_age, df_gender
from charts import CMP_PALETTE
from charts.choropleth import create_choropleth
from charts.summary_table import create_summary_table
from charts.trend_line import create_trend_line
from charts.age_bar import create_age_bar
from charts.gender_bar import create_gender_bar, create_gender_collation_bar
from charts.raw_tables import (
    create_raw_resistance_table,
    create_raw_age_table,
    create_raw_gender_table,
    create_raw_master_table,
)


# tab routing
@callback(Output("tab-content", "children"), Input("main-tabs", "value"))
def render_tab(tab):
    from app import tab1_layout, tab2_layout, tab3_layout

    if tab == "tab-overview":
        return tab1_layout
    elif tab == "tab-comparison":
        return tab2_layout
    elif tab == "tab-raw":
        return tab3_layout
    return no_update


# Tab 1 year badge
@callback(
    Output("overview-year-badge", "children"),
    Input("overview-year", "value"),
)
def update_year_badge(year):
    return str(year)


# Tab 1 choropleth map
@callback(
    Output("choropleth-map", "figure"),
    Input("overview-year", "value"),
    Input("overview-antibiotic", "value"),
    Input("selected-country-store", "data"),
)
def update_choropleth(year, antibiotic, selected_iso):
    return create_choropleth(df_resistance, year, antibiotic, selected_iso)


# Tab 1 summary table
@callback(
    Output("summary-table", "columns"),
    Output("summary-table", "data"),
    Output("summary-table", "style_data_conditional"),
    Output("summary-table", "tooltip_data"),
    Output("summary-table", "tooltip_delay"),
    Output("summary-table", "tooltip_duration"),
    Input("overview-year", "value"),
    Input("overview-antibiotic", "value"),
    Input("selected-country-store", "data"),
)
def update_summary_table(year, antibiotic, selected_iso):
    cols, data, style_cond, tooltip_data = create_summary_table(df_resistance, year, antibiotic)
    if selected_iso:
        style_cond.append({
            "if": {"filter_query": f'{{ISO}} = "{selected_iso}"'},
            "backgroundColor": "lightblue",
            "color": "black",
        })
    return cols, data, style_cond, tooltip_data, 200, None


@callback(
    Output("summary-table", "selected_rows"),
    Input("summary-table", "active_cell"),
    prevent_initial_call=True,
)
def select_row_on_cell_click(active_cell):
    if active_cell is None:
        return no_update
    return [active_cell["row"]]


# Tab 1 map and table linking via store
@callback(
    Output("selected-country-store", "data"),
    Input("choropleth-map", "clickData"),
    Input("summary-table", "selected_rows"),
    State("selected-country-store", "data"),
    State("summary-table", "data"),
)
def sync_selection(map_click, table_rows, current_iso, table_data):
    triggered = ctx.triggered_id

    if triggered == "choropleth-map" and map_click:
        clicked_iso = map_click["points"][0].get("location", None)
        if clicked_iso == current_iso:
            return None  # deselect
        return clicked_iso

    if triggered == "summary-table" and table_rows and table_data:
        row = table_data[table_rows[0]]
        iso = row.get("ISO", None)
        if iso == current_iso:
            return None
        return iso

    return no_update


# Tab 2 year badge
@callback(
    Output("compare-year-badge", "children"),
    Input("compare-year", "value"),
)
def update_compare_year_badge(year):
    return str(year)


# Tab 2 country chips
@callback(
    Output("country-chips", "children"),
    Input("compare-countries", "value"),
)
def render_chips(countries):
    if not countries:
        return []
    chips = []
    for i, c in enumerate(countries):
        color = CMP_PALETTE[i % len(CMP_PALETTE)]
        chips.append(html.Span(
            c,
            className="chip",
            style={
                "backgroundColor": color + "20",
                "color": color,
                "borderLeft": f"3px solid {color}",
            },
        ))
    return chips


# Tab 2 populate highlight dropdown
@callback(
    Output("highlight-country", "options"),
    Output("highlight-country", "value"),
    Input("compare-countries", "value"),
    State("highlight-country", "value"),
)
def update_highlight_options(countries, current_highlight):
    if not countries:
        return [], None
    options = [{"label": c, "value": c} for c in countries]
    # Clear highlight if the highlighted country is no longer in the selection
    value = current_highlight if current_highlight in (countries or []) else None
    return options, value


# Tab 2 comparison content
@callback(
    Output("comparison-content", "children"),
    Input("compare-countries", "value"),
    Input("compare-antibiotic", "value"),
    Input("compare-year", "value"),
    Input("highlight-country", "value"),
)
def update_comparison(countries, antibiotic, year, selected_country):
    if not countries:
        return html.Div(
            "Select at least one country to compare.",
            className="empty-state",
        )

    def card_opacity_style(country):
        if selected_country and country != selected_country:
            return {"opacity": "0.3"}
        return {}

    return html.Div([
        html.Div([
            html.Div([
                html.H3("Resistance Rate Over Time"),
                dcc.Graph(
                    figure=create_trend_line(df_resistance, countries, antibiotic, selected_country),
                    config={"displayModeBar": False},
                ),
                html.Div("Source: European surveillance atlas of infectious diseases", className="source-badge"),
            ], className="card"),

            html.Div([
                html.H3("Age Distribution of % Resistance"),
                dcc.Graph(
                    figure=create_age_bar(df_age, countries, antibiotic, year, selected_country),
                    config={"displayModeBar": False},
                ),
                html.Div("Source: European surveillance atlas of infectious diseases", className="source-badge"),
            ], className="card"),
        ], className="grid-2x2"),

        html.Div(
            [
                html.Div([
                    html.H3("Female Gender Distribution (All Countries)", className="card-title"),
                    dcc.Graph(
                        figure=create_gender_collation_bar(df_gender, countries, antibiotic, year, "Female", selected_country),
                        config={"displayModeBar": False},
                    ),
                    html.Div(
                        "Source: European surveillance atlas of infectious diseases",
                        className="source-badge",
                    ),
                ], className="card", style={"gridColumn": "1 / -1"}),

                html.Div([
                    html.H3("Male Gender Distribution (All Countries)", className="card-title"),
                    dcc.Graph(
                        figure=create_gender_collation_bar(df_gender, countries, antibiotic, year, "Male", selected_country),
                        config={"displayModeBar": False},
                    ),
                    html.Div(
                        "Source: European surveillance atlas of infectious diseases",
                        className="source-badge",
                    ),
                ], className="card", style={"gridColumn": "1 / -1"}),

                *[
                    html.Div([
                        html.H3(f"{country} - Gender Distribution", className="card-title"),
                        dcc.Graph(
                            figure=create_gender_bar(df_gender, country, antibiotic, year),
                            config={"displayModeBar": False},
                        ),
                        html.Div(
                            "Source: European surveillance atlas of infectious diseases",
                            className="source-badge",
                        ),
                    ],
                    className="card",
                    style={
                        **({"gridColumn": "1 / -1"} if len(countries) == 1 else {}),
                        **card_opacity_style(country),
                    },
                    )
                    for country in countries
                ],
            ],
            className="grid-2x2",
        ),
    ])


# Tab 3 raw data tables
@callback(
    Output("raw-table-resistance", "columns"),
    Output("raw-table-resistance", "data"),
    Input("main-tabs", "value"),
)
def update_raw_resistance(tab):
    if tab != "tab-raw":
        return no_update, no_update
    return create_raw_resistance_table(df_resistance)


@callback(
    Output("raw-table-age", "columns"),
    Output("raw-table-age", "data"),
    Input("main-tabs", "value"),
)
def update_raw_age(tab):
    if tab != "tab-raw":
        return no_update, no_update
    return create_raw_age_table(df_age)


@callback(
    Output("raw-table-gender", "columns"),
    Output("raw-table-gender", "data"),
    Input("main-tabs", "value"),
)
def update_raw_gender(tab):
    if tab != "tab-raw":
        return no_update, no_update
    return create_raw_gender_table(df_gender)


# Tab 3 CSV downloads
@callback(
    Output("download-resistance", "data"),
    Input("btn-download-resistance", "n_clicks"),
    State("raw-table-resistance", "data"),
    prevent_initial_call=True,
)
def download_resistance(_, table_data):
    df = pd.DataFrame(table_data)
    return dcc.send_data_frame(df.to_csv, "Ecoli_Resistance_per_Antibiotic_main.csv", index=False)


@callback(
    Output("download-age", "data"),
    Input("btn-download-age", "n_clicks"),
    State("raw-table-age", "data"),
    prevent_initial_call=True,
)
def download_age(_, table_data):
    df = pd.DataFrame(table_data)
    return dcc.send_data_frame(df.to_csv, "Ecoli_Resistance_per_Antibiotic_age_dataset.csv", index=False)


@callback(
    Output("download-gender", "data"),
    Input("btn-download-gender", "n_clicks"),
    State("raw-table-gender", "data"),
    prevent_initial_call=True,
)
def download_gender(_, table_data):
    df = pd.DataFrame(table_data)
    return dcc.send_data_frame(df.to_csv, "Ecoli_Resistance_per_Antibiotic_gender_dataset.csv", index=False)


@callback(
    Output("raw-table-master", "columns"),
    Output("raw-table-master", "data"),
    Input("main-tabs", "value"),
)
def update_raw_master(tab):
    if tab != "tab-raw":
        return no_update, no_update
    return create_raw_master_table(df_resistance, df_age, df_gender)


@callback(
    Output("download-master", "data"),
    Input("btn-download-master", "n_clicks"),
    State("raw-table-master", "data"),
    prevent_initial_call=True,
)
def download_master(_, table_data):
    df = pd.DataFrame(table_data)
    return dcc.send_data_frame(df.to_csv, "Ecoli_Resistance_Master_Dataset.csv", index=False)
