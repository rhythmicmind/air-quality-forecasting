# Air Quality Time Series Forecasting

**Carbon monoxide forecasting using the Box–Jenkins methodology**

Course: Time Series Analysis | Instructor: Prof. Karunagaran Deverajan

## Objective
Forecast daily ambient CO concentration (mg/m³) at Mundka DPCC, Delhi, using only historical measurements from that station. This is a reproducible project implementation, not a claim of completed coursework or measured forecasting accuracy.

## Methodology
```mermaid
flowchart TD
 A[Single station CO observations] --> B[Daily aggregation and data audit]
 B --> C[Chronological holdout]
 C --> D[Identification: ADF, KPSS, ACF, PACF]
 D --> E[Estimation: candidate ARIMA models]
 E --> F[Diagnostics: residuals and Ljung-Box]
 F -->|Inadequate| D
 F -->|Adequate| G[Forecast and prediction intervals]
 G --> H[Compare with persistence baseline]
```

## Data
[Delhi Hourly Air Quality Reports — Mundka DPCC](https://data.opencity.in/dataset/delhi-hourly-air-quality-reports/resource/1b9533a8-5ad8-4711-b82d-fac05bbf47b6), sourced from CPCB. Catalog period 2017–2023; actual coverage must be audited. See [data instructions](data/README.md). No raw data or fabricated results are included.

## Run locally
```bash
python -m pip install -r requirements.txt
python run.py data/mundka.csv --horizon 30
python -m pytest -q
```
Open `notebooks/air_quality_arima.ipynb` for an interactive walkthrough. If long gaps remain, use `--start YYYY-MM-DD --end YYYY-MM-DD` to select a justified continuous period before evaluation. If stationarity tests disagree, inspect them and specify `--d 0`, `--d 1` or `--d 2` with justification.

## Experimental design
- Daily mean requires at least 18 observed hourly bins. Negative/non-numeric values treated as missing; duplicate timestamps averaged.
- Last 30 calendar days held out; short training gaps forward-filled, no test imputation. Selection uses training data only.
- ADF and KPSS inform differencing; ACF/PACF inform candidate orders. Small grid of ARIMA models compared by AIC/BIC and residual Ljung–Box test. If none pass, results are explicitly provisional.
- Fixed-origin multi-step forecast compared with persistence on observed holdout days; MAE and RMSE, 95% model-based prediction intervals.
- Weekly STL is exploratory; seasonal ARIMA is a possible extension if residual seasonality remains.

## Results
Pending real-data execution. `results/` will contain stationarity tests, candidate rankings, model summary, forecast metrics and diagnostic plots. Do not claim any model wins before running the experiment.

## Limitations
Daily averages obscure hourly spikes. Missingness, structural breaks and seasonal effects can affect forecasts. Ambient CO cannot be attributed to an individual factory from this univariate analysis. Forecasts are not validated public-health alerts.
