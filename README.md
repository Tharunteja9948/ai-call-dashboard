# Calls Dashboard

Analytics and forecasting web app for district-level helpline call records, built with **Django**, **Django REST Framework**, **pandas**, **MySQL** (with `DB_ENGINE=sqlite` local fallback), **Chart.js**, and **pytest**.

> **Simulated Data Notice:** Generated sample records are explicitly labeled `is_simulated=True`, and the dashboard displays a Simulated Data banner whenever simulated records are included. Metrics and forecasts on simulated data validate that the pipeline works end-to-end and do not represent actual Andhra Pradesh call-center statistics.

## Build Summary (Steps 1–8)

1. **Data Model** ([calls/models.py](calls/models.py), [docs/SCHEMA.sql](docs/SCHEMA.sql))
   - `District`: 26 canonical Andhra Pradesh districts (`name`, `code`).
   - `CallRecord`: `external_call_id`, `district`, `call_time`, `issue_type`, `wait_time_seconds`, `duration_seconds`, `status` (`answered` / `abandoned`), `resolved`, `is_simulated`, with check constraints and indexes.
2. **Import & Cleaning** ([calls/cleaning.py](calls/cleaning.py), [calls/sample_data.py](calls/sample_data.py))
   - Loads CSVs with `pandas`, normalizes district aliases and timestamps (`Asia/Kolkata`), and rejects duplicates, missing values, unknown districts, negative durations/wait times, and invalid abandoned states to `data/rejected_calls.csv`.
3. **KPI Definitions** ([docs/KPI_DEFINITIONS.md](docs/KPI_DEFINITIONS.md), [calls/kpis.py](calls/kpis.py))
   - **Answer Rate** & **Abandonment Rate** use all calls; **AHT** and **Resolution Rate** use answered calls only; **Wait Time** reports overall plus answered/abandoned breakdowns.
4. **Backend API (DRF)** ([calls/views.py](calls/views.py), [calls/urls.py](calls/urls.py))
   - `GET /api/districts/` — canonical districts and call date bounds.
   - `GET /api/kpis/` — server-calculated KPIs with `start_date`, `end_date`, and `district` filters.
   - `GET /api/dashboard/` — KPIs plus daily trend, district comparison, and issue breakdown.
   - `GET /api/forecast/` — daily call volume forecast per district vs. last-week baseline.
5. **Frontend (Chart.js)** ([dashboard.html](calls/templates/calls/dashboard.html), [dashboard.js](calls/static/calls/dashboard.js))
   - KPI cards, Daily Call Trend (line), District Comparison (stacked bar), Issue Types (doughnut), Forecast comparison (line), date/district filters, and 30s / 60s auto-refresh.
6. **Tests (pytest)** ([tests/test_cleaning.py](tests/test_cleaning.py), [tests/test_kpis_and_api.py](tests/test_kpis_and_api.py), [tests/test_forecasting.py](tests/test_forecasting.py))
   - Verifies CSV cleaning, auth guards, temporal forecast split vs. last-week baseline, and server KPI calculations against hand-calculated values.
7. **Prediction** ([calls/forecasting.py](calls/forecasting.py))
   - Trains a Ridge lag regression (`lag_1`, `lag_7`, `rolling_mean_7`, `is_weekend`, district indicator) on older dates, tests on newer held-out dates, and compares MAE & RMSE against a last-week (`t - 7`) baseline.
8. **Finishing** ([login.html](calls/templates/calls/login.html), [seed_demo_user.py](calls/management/commands/seed_demo_user.py))
   - Session authentication (`/login/`, `/logout/`), API validation & error banners, and verified live demo screenshot in [docs/screenshots/dashboard-forecast.png](docs/screenshots/dashboard-forecast.png).

## Quickstart & Live Demo

```powershell
# Using SQLite fallback (or configure .env and start MYSQL80 for MySQL)
$env:DB_ENGINE="sqlite"
python manage.py migrate
python manage.py seed_districts
python manage.py seed_demo_user
python manage.py generate_simulated_calls
python manage.py import_calls data/simulated_ap_calls_raw.csv

# Run pytest suite
python -m pytest -v

# Start local live demo at http://127.0.0.1:8000
python manage.py runserver 127.0.0.1:8000
```

Local demo login: `demo` / `demo1234` (created by `seed_demo_user`).

![Dashboard Charts and Forecast Screenshot](docs/screenshots/dashboard-forecast.png)
