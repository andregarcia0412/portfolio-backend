# SinVision — Hackathon ProEnergia 2026 (1st place)

## Quick facts

- **What it is:** an AI solution that forecasts, hour by hour, the electricity load of each region of Brazil's national power grid for the next day and the next week, accounting for rooftop solar generation. It includes an interactive dashboard with an AI assistant.
- **Event:** Hackathon ProEnergia 2026 (ProEnergia Summit), held by IEL Ceará with challenges proposed by Casa dos Ventos, in Fortaleza, Ceará, Brazil, on 23–24 September 2026.
- **Challenge:** Challenge 2.2 — forecasting the load of the SIN (Sistema Interligado Nacional, Brazil's national interconnected grid) per submarket, with and without MMGD (micro and mini distributed generation, mostly rooftop solar).
- **Result:** **1st place.** The team, Equipe Corrupião, won the hackathon.
- **Team (Equipe Corrupião):** João Pedro Cavalcante Araripe e Lima, André Paiva Garcia, Jorge Luis Pereira Monteiro, João Victor Rodrigues Barreto and Guilherme Sales.
- **André Paiva Garcia's role:** built the dashboard front-end in Python (Streamlit) and all the data processing that prepares the data sent to the model.
- **Main technologies:** Python 3.13, uv, pandas, scikit-learn (temporal AutoML with Ridge, Extra Trees, Random Forest and HistGradientBoosting), Streamlit, Ollama (LLM assistant), pytest, Figma.
- **Headline result:** roughly **halved the error** of the official baseline — net-load MAPE of 3.96% vs 7.04% for the next day.
- **Repository:** https://github.com/andregarcia0412/iel-hackathon

## The problem

Brazil's grid operator (ONS) sees the **net load**: the total electricity consumed minus what rooftop solar panels (MMGD) generate locally. Rooftop solar is "behind the meter": it is not measured in real time, only estimated. As solar installations grew, the load curve started to "sink" in the middle of the day (the so-called duck curve), and that is exactly where classic forecasts and the simple baseline fail.

Forecasting load now means forecasting two things at once: **consumption** and **distributed solar generation**. Knowing how much energy each region needs at each hour helps avoid committing too much generation (wasted energy) or too little (expensive last-minute dispatch).

The challenge asked the teams to forecast the hourly load of each of the four submarkets (**SE/CO** Southeast/Centre-West, **S** South, **NE** Northeast and **N** North) for **D+1** (tomorrow) and **D+7** (one week ahead), and to answer: which approach makes smaller errors, forecasting net load directly or forecasting consumption and solar separately?

## The solution

Every day at midnight, the system issues a 24-hour forecast of the net load of each submarket for D+1 and for D+7. It compares two routes and combines them:

| Approach | How it works |
|---|---|
| **Direct** | Forecasts the net load directly |
| **Decomposed** | Forecasts gross consumption and rooftop solar (MMGD) separately, then computes net = gross − MMGD |
| **Final (blend)** | Mixes the two routes with weights chosen per horizon and per time of day (solar hours 08–16h vs other hours) |

### Key modelling ideas

- **Learning the change from last week.** Instead of predicting the load itself, each model predicts how much the load will differ from the same hour one week earlier (the official baseline). The baseline becomes the starting point and the machine-learning model only learns the correction. Values are normalised per submarket so that large regions (SE/CO, around 40 GW) and small ones (N, around 7 GW) can share one model.
- **Six global models:** three targets (net load, gross load and solar MMGD) × two horizons (D+1 and D+7), each trained on all four submarkets together.
- **Temporal AutoML:** model families are chosen by a bounded search over scikit-learn regressors (Ridge, Extra Trees, Random Forest and two HistGradientBoosting configurations), using time-based validation instead of random cross-validation.
- **Choosing the decomposed pair by the final error:** for the decomposed route, the 25 combinations of consumption and solar models are scored by the error of the recombined net load, not by each part's own error.
- **A simple blend with few weights:** only four weights (two horizons × solar/non-solar hours), chosen on a separate validation window, to avoid overfitting.
- **90% prediction bands** estimated from past errors.

### No data leakage

The backtest follows a strict **temporal contract**: each forecast is tied to the moment it would have been issued (midnight of day D), and only information available at that moment can be used. In practice:

- Weather inputs are **forecasts issued before the origin** (D+1 and D+7 weather forecasts), never observed weather.
- Lags and moving averages end at the origin; D+7 forecasts cannot use the previous day's load, which would still be in the future.
- Features come from an allowlist, and automated tests check, for example, that changing data after the origin cannot change a forecast.
- Train, tuning, selection, calibration and test periods are separate in time; the final test is a frozen window from 8 July to 22 September 2026.

### Data and data processing

The sources were public ONS load data (gross, MMGD and net), weather forecasts (Open-Meteo historical forecasts for D+1 and D+7), a holiday calendar (including bridge days), and the hourly energy price (PLD) per submarket, provided in the organisers' data package.

The data processing that prepares everything sent to the model (done by André Paiva Garcia) includes:

- sanitising the raw files and aggregating the half-hourly load data into hourly values;
- converting timestamps from UTC to Brasília time;
- joining load, weather forecasts, calendar and price data by submarket and hour;
- building causal features for each forecast origin, target hour and horizon (weekly lags, moving windows that end at the origin, calendar of the target day and of the previous week, weather forecasts issued before the origin);
- flagging rows that cannot be used (invalid calendar, weather, history or baseline) instead of silently filling them, so every model, including the baseline, is evaluated on the same rows.

## Results

Net-load MAPE (mean absolute percentage error, average of the four submarkets) in the dashboard window, 1–22 September 2026:

| Horizon | Hours | Baseline (same hour last week) | Direct | Decomposed | **Final (blend)** |
|---|---|---|---|---|---|
| D+1 | all hours | 7.04% | 4.10% | 3.94% | **3.96%** |
| D+1 | solar 08–16h | 12.59% | 6.81% | 6.46% | **6.50%** |
| D+7 | all hours | 7.04% | 4.50% | 5.07% | **4.50%** |
| D+7 | solar 08–16h | 12.59% | 7.17% | 8.41% | **7.17%** |

The answer to the challenge's question: **separating consumption from solar helps for the next day, especially during sunny hours; one week ahead, the direct route is better**, because forecasting solar generation with weather seven days out adds too much uncertainty. The blend learned exactly that: for D+1 it uses mostly the decomposed route in solar hours (weight 0.75) and an even mix at other hours; for D+7 it uses only the direct route.

**Business impact:** for each hour, the error avoided compared with the baseline (in MWh) is multiplied by that hour's energy price (PLD) in the submarket, giving the **value of forecast error avoided in R$**.

## The product: dashboard and AI assistant

The dashboard front-end was built by André Paiva Garcia in Python. It is a **Streamlit** dashboard designed in Figma, with a login screen and visual identity based on Casa dos Ventos:

- **Filters:** submarket (SE/CO, S, NE, N) and period (next day or next 7 days).
- **Metric cards:** energy error avoided (GWh), estimated value in R$, and the MAPE of the direct and decomposed approaches.
- **Load forecast chart:** net and gross load over the 24 hours of the day; the gap between them is rooftop solar. It highlights the midday valley and the 16–19h evening ramp.
- **"Data for the period" card:** explains the change in the 13h net load compared with last week, with the drivers used by the model: forecast solar irradiance, installed solar capacity, temperature and type of day (holiday, bridge day, weekend, working day).
- **MAPE heatmap:** submarket × time band (night 0–6h, morning 6–9h, sun 9–16h, ramp 16–19h, evening 19–24h), coloured from green (≤ 2%) to red (> 6%).
- **AI assistant:** a chat panel powered by an LLM through **Ollama** (gemma4 31B), answering in streaming. On every screen update, the current state of the dashboard (filters, cards, chart values and heatmap) is converted to text and given to the model, so it explains exactly what the user is seeing. It answers only about the dashboard, never invents numbers, and refuses off-topic questions with a keyword filter plus instructions in the system prompt. Example question from the pitch: "Why did tomorrow's 13h net load drop?"

A second Streamlit app, a **scenario simulator**, lets the user pick a test day and change the inputs (temperature, irradiance, cloud cover, humidity, holiday) to see how the 24-hour forecast responds, without retraining. The pipeline also exposes an inference function that produces forecasts from external data, the basis for a "subscription per submarket with dashboard + API" business model presented in the pitch.

## Repository structure

- `hackathon_proenergia/` — the forecasting pipeline (`sin_forecast` package), its tests and the challenge documentation.
- `src/iel_hackathon/` — the SinVision Streamlit dashboard (login, cards, chart, filters, heatmap and AI chat), with about 76 pytest tests.
- `scripts/` — exports the test-window predictions used by the dashboard.
- `data/` — predictions, components and solar capacity data.

## Skills demonstrated

Time-series forecasting, feature engineering for energy data, leakage-free backtesting, model selection with temporal AutoML in scikit-learn, ensembling, uncertainty bands, translating model error into business value, Streamlit dashboards, LLM integration with grounding and guardrails, automated testing, teamwork and pitching under hackathon time pressure.

## Links

- Repository: https://github.com/andregarcia0412/iel-hackathon
