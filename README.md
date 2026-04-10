# REACH EU: Resistance in E-coli Antibiotic Comparative Hub

E. coli antibiotic resistance (AMR) surveillance dashboard built with Dash + Plotly, using European surveillance atlas of infectious diseases datasets.

## Prerequisites

- Python 3.9+
- Git

## Quick Start

```bash
# 1. Clone the repository
git clone https://github.com/Emememssss/DAT101M-AntibioticResistance-Dashboard.git
cd DAT101M-AntibioticResistance-Dashboard

# 2. Create and activate a virtual environment
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the app
python app.py
```

Open http://127.0.0.1:8050/ in your browser. \
or "localhost:8050"


## Jupyter Notebook

To explore charts without running the Dash app:

```bash
pip install notebook
jupyter notebook notebooks/main.ipynb
```

## Project Structure

```
dat101m-dash/
├── app.py                  # Dash app layout — entry point
├── callbacks.py            # Dash callback functions
├── data_loader.py          # Loads CSVs, computes derived columns
├── requirements.txt
├── assets/
│   └── style.css
│   └── tooltip_fix.js
├── charts/
│   ├── choropleth.py
│   ├── trend_line.py
│   ├── age_bar.py
│   ├── gender_bar.py
│   ├── summary_table.py
│   └── raw_tables.py
├── data/
│   └── real/
│        └── resistance.csv
│        └── resistance_age.csv
│        └── resistance_gender.csv
└── notebooks/
    └── main.ipynb         # Standalone for charts
```

## Dependencies

| Package  | Version  |
|----------|----------|
| dash     | >=2.14   |
| pandas   | >=2.0    |
| plotly   | >=5.18   |
