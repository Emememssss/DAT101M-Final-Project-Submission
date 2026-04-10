"""Shared constants for all chart modules."""

# comparison palette - used across chips, line chart, and bar charts
CMP_PALETTE = [
    "tomato", "cornflowerblue", "mediumseagreen", "goldenrod",
    "mediumpurple", "lightseagreen", "darkorange", "slategray",
]


## Saved for backtracking purposes; but we removed this feature already.
# resistance severity thresholds for cell color coding
COLOR_RESISTANCE_HIGH = "firebrick"   # >50% resistant
COLOR_RESISTANCE_MED  = "darkorange"  # >35% resistant
COLOR_RESISTANCE_LOW  = "seagreen"    # <=35% resistant

# gender bar chart colors
COLOR_GENDER_MALE   = "steelblue"
COLOR_GENDER_FEMALE = "firebrick"

# Country centroids for ISO labels on choropleth
CENTROIDS = {
    "FRA": (46.6, 2.2),   "DEU": (51.1, 10.4),  "ITA": (42.5, 12.5),
    "ESP": (40.0, -3.7),  "GRC": (38.3, 23.7),  "PRT": (39.6, -8.0),
    "CYP": (35.0, 33.2),  "MLT": (35.9, 14.4),  "ROU": (45.9, 24.9),
    "BGR": (42.7, 25.5),  "HUN": (47.2, 19.5),  "POL": (51.9, 19.1),
    "CZE": (49.8, 15.5),  "SVK": (48.7, 19.7),  "HRV": (45.1, 15.2),
    "SVN": (46.1, 14.8),  "LTU": (55.2, 23.9),  "LVA": (56.9, 24.1),
    "EST": (58.6, 25.0),  "BEL": (50.6, 4.3),   "NLD": (52.2, 5.3),
    "AUT": (47.5, 14.6),  "IRL": (53.4, -8.2),  "LUX": (49.6, 6.1),
    "SWE": (62.0, 15.0),  "DNK": (56.0, 9.5),   "FIN": (61.9, 25.7),
    "NOR": (60.5, 8.5),   "ISL": (64.9, -19.0),
}
