# F1 Data Analysis

## Quick facts

- **What it is:** an interactive Formula 1 dashboard that explores 75 seasons of championship data (1950–2024) from three angles: drivers, Grands Prix and circuits.
- **Author:** André Paiva Garcia — personal project, developed solo.
- **Context:** study project to learn Streamlit, pandas and data visualization with Apache ECharts.
- **Started:** August 2026.
- **Type:** data dashboard (Python web app).
- **Main technologies:** Python 3.13, Streamlit 1.61, pandas 3, NumPy, Apache ECharts (streamlit-echarts), requests, uv.
- **Live app:** https://formula-1-data-analysis.streamlit.app/
- **Repository:** https://github.com/andregarcia0412/f1-data-analysis
- **License:** MIT (the dataset is CC BY 4.0).

## Summary

F1 Data Analysis turns raw Formula 1 race results into answers to questions a fan would ask: where did a driver's wins come from, how did they do against each teammate, how much faster has a circuit become over the decades, and how often does starting first turn into a win? Each page is driven by a sidebar filter and shows headline metrics plus interactive charts.

The data is the **Formula 1 World Championship (1950–2024)** dataset by Rohan Rao on Kaggle, a snapshot of the retired Ergast API, stored as CSV files in the repository. All the aggregation logic lives in one module (`metrics.py`), separated from the page code that draws the charts.

## Features

### Drivers page

Career record for one driver, chosen from the full list of drivers:

- Headline metrics: races won, win rate, races started and average finishing position.
- Wins and starts from first place broken down by Grand Prix.
- Championship points per season.
- Top retirement reasons, with the long tail grouped as "Other".
- Distribution of finishing positions over the career.
- **Season-by-season teammate duels**: ahead, behind, or neither car classified, as a diverging stacked bar chart.
- The driver's portrait, fetched from Wikipedia, with an initials fallback.

### Races page

History of one Grand Prix:

- Headline metrics: driver with the most wins, fastest lap time, fastest lap speed and most successful constructor.
- Evolution of the fastest lap time across every edition.
- Wins by starting grid position, showing how much the grid decides the result.
- Retirement (DNF) rate per year.

### Circuits page

Every circuit that has hosted a championship race, filterable by country:

- Headline metrics: number of circuits, countries and races held.
- World map with one bubble per circuit, sized by the number of races hosted.
- Sortable table with location, altitude and a progress bar for races held.

## How it works

### Architecture

- `main.py` configures the app and declares the three pages with Streamlit's `st.navigation`.
- `metrics.py` contains every data-loading and aggregation function as plain pandas code that takes DataFrames and returns results, with no UI calls.
- `pages/` holds one script per page that reads the sidebar filter, calls the metric functions and builds the charts.

### Data handling with pandas

- The CSV files are loaded once and cached with `@st.cache_data`; the dataset's `\N` markers are read as missing values.
- Typical operations: boolean filtering with `isin`, joins with `merge`, `groupby` aggregations, `value_counts`, and `reindex` to show empty categories as zero.
- A car counts as "classified" if its status is "Finished" or "+N Laps", and that rule is reused by several metrics.
- **Teammate duels** are computed by merging the results table with itself on race and team, which pairs each driver with their teammates in every race, then counting who finished ahead when both cars were classified.
- The DNF rate excludes entries that never started (did not qualify, withdrew) and is computed as the mean of a boolean column per year.
- Lap times stored as text (`M:SS.mmm`) are converted to seconds to find the fastest lap of each year.

### Visualization

- Charts use **Apache ECharts** through `streamlit-echarts`, configured as Python dictionaries, with custom JavaScript formatters for tooltips and axis labels where needed (for example, to show negative "behind" values as positive counts).
- Chart heights adapt to the amount of data, and every chart has a subtitle explaining what is and isn't counted.
- The circuit map uses `st.map`, with bubble sizes growing with the square root of the race count so that the bubble area reflects the count.
- Each chart sits in a styled "card", done by giving Streamlit containers a key and targeting their generated CSS class.

### Theme

The whole visual identity (dark background, F1-red primary colour, fonts, heading sizes, borders and chart colour palettes) is declared once in `.streamlit/config.toml`, so pages do not repeat styling.

### Driver portraits

Portraits come from the Wikipedia REST API (page summary endpoint), requested with a descriptive User-Agent, and cached for 24 hours per driver. If no image is found, a circle with the driver's initials is shown.

## Running locally

Requires Python 3.13+ and uv. Clone the repository and run `uv run streamlit run main.py`; uv creates the virtual environment and installs the locked dependencies on first run. The app opens at `http://localhost:8501`.

## Skills demonstrated

Data analysis with pandas (filtering, joins, self-joins, group-by aggregations), building multipage data apps with Streamlit, caching, interactive data visualization with Apache ECharts, maps, dashboard design and theming, consuming a public REST API, Python dependency management with uv, and deploying on Streamlit Community Cloud.

## Links

- Live app: https://formula-1-data-analysis.streamlit.app/
- Repository: https://github.com/andregarcia0412/f1-data-analysis
- Dataset: https://www.kaggle.com/datasets/rohanrao/formula-1-world-championship-1950-2020
