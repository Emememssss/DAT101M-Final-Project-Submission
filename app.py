"""
DATA101M - Final Project Dashboard: REACH EU: Resistance in E-coli Antibiotic Comparative Hub
Main Dash application: layout, tabs, and controls.

Group 3

Run with:  python app.py
"""

from dash import Dash, html, dcc, dash_table
from data_loader import ALL_COUNTRIES, ALL_ANTIBIOTICS, YEAR_MIN, YEAR_MAX
import callbacks

## This web analytics was setup by Vercel Agent itself
## Vercel is used to deploy our dashboard on public url
app = Dash(
    __name__,
    suppress_callback_exceptions=True,
    external_scripts=[
        # Vercel Web Analytics
        {"src": "https://cdn.vercel-insights.com/v1/script.js", "defer": True}
    ]
)

app.title = "REACH EU: Resistance in E-coli Antibiotic Comparative Hub"
server = app.server  # WSGI entry point for Vercel

# Configure Vercel Speed Insights
# The script is automatically provided by Vercel at /_vercel/speed-insights/script.js
# when Speed Insights is enabled in the Vercel dashboard
app.index_string = '''
<!DOCTYPE html>
<html>
    <head>
        {%metas%}
        <title>{%title%}</title>
        {%favicon%}
        {%css%}
        <script>
            window.si = window.si || function () { (window.siq = window.siq || []).push(arguments); };
        </script>
        <script defer src="/_vercel/speed-insights/script.js"></script>
    </head>
    <body>
        {%app_entry%}
        <footer>
            {%config%}
            {%scripts%}
            {%renderer%}
        </footer>
    </body>
</html>
'''

# tab 1 - overview
tab1_controls = html.Div([
    html.Div([
        html.Label("Year"),
        html.Div([
            html.Div([
                dcc.Slider(
                    id="overview-year",
                    min=YEAR_MIN, max=YEAR_MAX, step=1, value=YEAR_MAX,
                    marks={y: str(y) for y in range(YEAR_MIN, YEAR_MAX + 1, 3)},
                    tooltip={"placement": "bottom", "always_visible": False},
                ),
            ], style={"flex": "1", "minWidth": "180px"}),
            html.Span(str(YEAR_MAX), id="overview-year-badge", className="year-badge"),
        ], className="year-slider-wrap"),
    ], className="control-group"),
    html.Div([
        html.Label("Antibiotic"),
        dcc.Dropdown(
            id="overview-antibiotic",
            options=[{"label": a, "value": a} for a in ALL_ANTIBIOTICS],
            value=ALL_ANTIBIOTICS[0], clearable=False,
        ),
    ], className="control-group"),
    html.Div([
        html.Label("Pathogen"),
        dcc.Dropdown(
            id="pathogen-select",
            options=[{"label": "Escherichia coli", "value": "ecoli"}],
            value="ecoli", clearable=False, disabled=True,
        ),
    ], className="control-group"),
], className="controls-row")

tab1_layout = html.Div([
    html.Div([tab1_controls], className="card"),

    # Map + Table grid
    html.Div([
        html.Div([
            html.H3("Country Resistance Summary"),
            dash_table.DataTable(
                id="summary-table",
                sort_action="native",
                row_selectable="single",
                style_table={"overflowY": "auto", "maxHeight": "520px"},
                style_cell={"textAlign": "left", "padding": "7px 10px", "fontSize": "13px"},
                style_header={
                    "fontWeight": "600", "backgroundColor": "whitesmoke",
                    "borderBottom": "2px solid lightgray", "color": "dimgray",
                },
            ),
            html.Div("Source: European surveillance atlas of infectious diseases", className="source-badge"),
        ], className="card", style={"maxHeight": "580px", "overflowY": "auto"}),
        html.Div([
            html.H3("Geospatial Distribution - % Resistance across Europe"),
            dcc.Graph(id="choropleth-map", config={"displayModeBar": False}),
            html.Div("Source: European surveillance atlas of infectious diseases", className="source-badge"),
        ], className="card"),
    ], className="grid-2col"),

    dcc.Store(id="selected-country-store", data=None),
])

# Tab 2 country comparison
tab2_controls = html.Div([
    html.Div([
        html.Label("Compare Countries"),
        dcc.Dropdown(
            id="compare-countries",
            options=[{"label": c, "value": c} for c in ALL_COUNTRIES],
            value=(["France", "Sweden"] if "France" in ALL_COUNTRIES and "Sweden" in ALL_COUNTRIES
                   else ALL_COUNTRIES[:2]),
            multi=True,
        ),
        html.Div(id="country-chips", className="chips-container"),
    ], className="control-group", style={"minWidth": "220px", "flex": "1"}),
    html.Div([
        html.Label("Antibiotic"),
        dcc.Dropdown(
            id="compare-antibiotic",
            options=[{"label": a, "value": a} for a in ALL_ANTIBIOTICS],
            value=ALL_ANTIBIOTICS[0], clearable=False,
        ),
    ], className="control-group"),
    html.Div([
        html.Label("Highlight Country"),
        dcc.Dropdown(
            id="highlight-country",
            options=[],
            value=None,
            clearable=True,
            placeholder="None (show all)",
        ),
    ], className="control-group"),
    html.Div([
        html.Label("Year (for age/gender charts)"),
        html.Div([
            html.Div([
                dcc.Slider(
                    id="compare-year",
                    min=YEAR_MIN, max=YEAR_MAX, step=1, value=YEAR_MAX,
                    marks={y: str(y) for y in range(YEAR_MIN, YEAR_MAX + 1, 3)},
                    tooltip={"placement": "bottom", "always_visible": False},
                ),
            ], style={"flex": "1", "minWidth": "180px"}),
            html.Span(str(YEAR_MAX), id="compare-year-badge", className="year-badge"),
        ], className="year-slider-wrap"),
    ], className="control-group"),
], className="controls-row")

tab2_layout = html.Div([
    html.Div([tab2_controls], className="card"),
    html.Div(id="comparison-content"),
])

# Tab 3 raw datasets
raw_table_style_cell = {"textAlign": "left", "padding": "5px 8px", "fontSize": "12px", "minWidth": "80px"}
raw_table_style_header = {
    "fontWeight": "600", "backgroundColor": "whitesmoke", "borderBottom": "1px solid lightgray",
    "fontSize": "11px", "textTransform": "uppercase", "letterSpacing": "0.3px", "color": "gray",
}

tab3_layout = html.Div([
    html.Div([
        html.H3(["Unified Master Dataset ", html.Span("All segments combined · long format", className="source-badge")]),
        html.Div([
            html.Button("Export to CSV", id="btn-download-master", className="btn-export"),
            dcc.Download(id="download-master"),
        ], className="table-toolbar"),
        html.Div([
            dash_table.DataTable(id="raw-table-master", sort_action="native", filter_action="native", page_size=20,
                                 style_table={"overflowX": "auto"}, style_cell=raw_table_style_cell, style_header=raw_table_style_header),
        ], className="raw-scroll"),
    ], className="card"),
    html.Div([
        html.H3(["E. coli Resistance per Antibiotic ", html.Span("European surveillance atlas of infectious diseases", className="source-badge")]),
        html.Div([
            html.Button("Export to CSV", id="btn-download-resistance", className="btn-export"),
            dcc.Download(id="download-resistance"),
        ], className="table-toolbar"),
        html.Div([
            dash_table.DataTable(id="raw-table-resistance", sort_action="native", filter_action="native", page_size=20,
                                 style_table={"overflowX": "auto"}, style_cell=raw_table_style_cell, style_header=raw_table_style_header),
        ], className="raw-scroll"),
    ], className="card"),
    html.Div([
        html.H3(["Age and (%) Resistance ", html.Span("European surveillance atlas of infectious diseases", className="source-badge")]),
        html.Div([
            html.Button("Export to CSV", id="btn-download-age", className="btn-export"),
            dcc.Download(id="download-age"),
        ], className="table-toolbar"),
        html.Div([
            dash_table.DataTable(id="raw-table-age", sort_action="native", filter_action="native", page_size=20,
                                 style_table={"overflowX": "auto"}, style_cell=raw_table_style_cell, style_header=raw_table_style_header),
        ], className="raw-scroll"),
    ], className="card"),
    html.Div([
        html.H3(["Gender and (%) Resistance ", html.Span("European surveillance atlas of infectious diseases", className="source-badge")]),
        html.Div([
            html.Button("Export to CSV", id="btn-download-gender", className="btn-export"),
            dcc.Download(id="download-gender"),
        ], className="table-toolbar"),
        html.Div([
            dash_table.DataTable(id="raw-table-gender", sort_action="native", filter_action="native", page_size=20,
                                 style_table={"overflowX": "auto"}, style_cell=raw_table_style_cell, style_header=raw_table_style_header),
        ], className="raw-scroll"),
    ], className="card"),
], className="raw-data-grid")

# main layout
app.layout = html.Div([
    html.Div([
        html.H1("REACH EU: Resistance in E-coli Antibiotic Comparative Hub"),
    ], className="navbar"),

    dcc.Tabs(id="main-tabs", value="tab-overview", children=[
        dcc.Tab(label="Overview", value="tab-overview"),
        dcc.Tab(label="Country Comparison", value="tab-comparison"),
        dcc.Tab(label="Raw Datasets", value="tab-raw"),
    ], className="tab-bar"),

    html.Div(id="tab-content", className="content"),
])

if __name__ == "__main__":
    import os as _os
    app.run(debug=_os.environ.get("DASH_DEBUG", "false").lower() == "true")
