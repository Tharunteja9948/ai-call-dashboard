"""Daily call volume forecasting per district vs. last-week baseline (Step 7)."""

from __future__ import annotations

from collections import defaultdict
from datetime import date, timedelta
from typing import TYPE_CHECKING, Any
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

if TYPE_CHECKING:
    from django.db.models import QuerySet
    from .models import CallRecord

IST = ZoneInfo("Asia/Kolkata")
MIN_DAYS_FOR_FORECAST = 15


class ForecastError(ValueError):
    """Raised when there is insufficient history to train/evaluate a forecast."""


def _mae(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    return round(float(np.mean(np.abs(y_true - y_pred))), 2)


def _rmse(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    return round(float(np.sqrt(np.mean((y_true - y_pred) ** 2))), 2)


def _build_daily_district_grid(queryset: QuerySet[CallRecord]) -> pd.DataFrame:
    """Return a complete (district_id, date, call_count) DataFrame with 0-filled gaps."""
    counts: dict[tuple[int, date], int] = defaultdict(int)
    district_meta: dict[int, tuple[str, str]] = {}
    dates: list[date] = []

    rows = queryset.values_list(
        "district_id",
        "district__name",
        "district__code",
        "call_time",
    )
    for d_id, d_name, d_code, call_time in rows:
        day = call_time.astimezone(IST).date()
        counts[(d_id, day)] += 1
        district_meta[d_id] = (d_name, d_code)
        dates.append(day)

    if not dates:
        raise ForecastError("No call records available for forecasting.")

    min_day, max_day = min(dates), max(dates)
    total_days = (max_day - min_day).days + 1
    if total_days < MIN_DAYS_FOR_FORECAST:
        raise ForecastError(
            f"At least {MIN_DAYS_FOR_FORECAST} calendar days of data are required "
            f"(found {total_days})."
        )

    all_days = [min_day + timedelta(days=offset) for offset in range(total_days)]
    grid_rows = []
    for d_id, (d_name, d_code) in sorted(district_meta.items(), key=lambda item: item[1][0]):
        for day in all_days:
            grid_rows.append(
                {
                    "district_id": d_id,
                    "district_name": d_name,
                    "district_code": d_code,
                    "date": day,
                    "calls": counts[(d_id, day)],
                }
            )
    return pd.DataFrame(grid_rows)


def _assemble_features(
    grid_df: pd.DataFrame,
    district_ids: list[int],
) -> pd.DataFrame:
    """Add lag-1, lag-7, rolling-7d mean, and calendar features without leakage."""
    frames = []
    for d_id, group in grid_df.groupby("district_id", sort=False):
        g = group.sort_values("date").copy()
        g["lag_1"] = g["calls"].shift(1)
        g["lag_7"] = g["calls"].shift(7)
        g["rolling_mean_7"] = g["calls"].shift(1).rolling(7).mean()
        g["is_weekend"] = g["date"].apply(lambda d: 1.0 if d.weekday() >= 5 else 0.0)
        frames.append(g)

    feat_df = pd.concat(frames, ignore_index=True).dropna(
        subset=["lag_1", "lag_7", "rolling_mean_7"]
    )
    for d_id in district_ids:
        feat_df[f"dist_{d_id}"] = (feat_df["district_id"] == d_id).astype(float)
    return feat_df


def _fit_ridge(X: np.ndarray, y: np.ndarray, alpha: float = 1.0) -> np.ndarray:
    """Closed-form Ridge regression with an unpenalized intercept column."""
    ones = np.ones((X.shape[0], 1), dtype=float)
    X_aug = np.hstack([ones, X])
    reg = np.eye(X_aug.shape[1], dtype=float) * alpha
    reg[0, 0] = 0.0
    weights = np.linalg.solve(X_aug.T @ X_aug + reg, X_aug.T @ y)
    return weights


def _predict_ridge(X: np.ndarray, weights: np.ndarray) -> np.ndarray:
    ones = np.ones((X.shape[0], 1), dtype=float)
    preds = np.hstack([ones, X]) @ weights
    return np.clip(preds, 0.0, None)


def run_daily_volume_forecast(
    queryset: QuerySet[CallRecord],
    test_days: int = 10,
) -> dict[str, Any]:
    """Train on older dates, evaluate on newer dates against a last-week baseline."""
    grid_df = _build_daily_district_grid(queryset)
    district_ids = sorted(grid_df["district_id"].unique().tolist())
    feat_df = _assemble_features(grid_df, district_ids)

    unique_dates = sorted(feat_df["date"].unique())
    if len(unique_dates) < 6:
        raise ForecastError("Not enough post-lag dates to split into train and test windows.")

    actual_test_days = min(max(3, test_days), max(3, len(unique_dates) // 3))
    split_date = unique_dates[-actual_test_days]

    train_df = feat_df[feat_df["date"] < split_date].copy()
    test_df = feat_df[feat_df["date"] >= split_date].copy()

    feature_cols = ["lag_1", "lag_7", "rolling_mean_7", "is_weekend"] + [
        f"dist_{d_id}" for d_id in district_ids
    ]

    X_train = train_df[feature_cols].to_numpy(dtype=float)
    y_train = train_df["calls"].to_numpy(dtype=float)
    X_test = test_df[feature_cols].to_numpy(dtype=float)
    y_test = test_df["calls"].to_numpy(dtype=float)

    weights = _fit_ridge(X_train, y_train, alpha=2.0)
    y_pred = _predict_ridge(X_test, weights)
    y_baseline = test_df["lag_7"].to_numpy(dtype=float)

    model_mae = _mae(y_test, y_pred)
    model_rmse = _rmse(y_test, y_pred)
    baseline_mae = _mae(y_test, y_baseline)
    baseline_rmse = _rmse(y_test, y_baseline)

    test_df["model_pred"] = y_pred
    test_df["baseline_pred"] = y_baseline

    # Aggregate test window by date (summed across selected district(s)) for plotting.
    daily_agg = (
        test_df.groupby("date", as_index=False)[["calls", "model_pred", "baseline_pred"]]
        .sum()
        .sort_values("date")
    )
    test_series = [
        {
            "date": row["date"].isoformat(),
            "actual_calls": int(row["calls"]),
            "predicted_calls": round(float(row["model_pred"]), 1),
            "baseline_calls": round(float(row["baseline_pred"]), 1),
        }
        for row in daily_agg.to_dict(orient="records")
    ]

    # Refit on all available feature dates to forecast the next calendar day.
    weights_full = _fit_ridge(
        feat_df[feature_cols].to_numpy(dtype=float),
        feat_df["calls"].to_numpy(dtype=float),
        alpha=2.0,
    )
    max_date = grid_df["date"].max()
    target_date = max_date + timedelta(days=1)
    next_weekend = 1.0 if target_date.weekday() >= 5 else 0.0

    next_rows = []
    for d_id, group in grid_df.groupby("district_id", sort=False):
        g = group.sort_values("date")
        last_1 = float(g.iloc[-1]["calls"])
        last_7 = float(g.iloc[-7]["calls"])
        roll_7 = float(g.iloc[-7:]["calls"].mean())
        row_vec = [last_1, last_7, roll_7, next_weekend] + [
            1.0 if d_id == other_id else 0.0 for other_id in district_ids
        ]
        pred_val = float(_predict_ridge(np.array([row_vec], dtype=float), weights_full)[0])
        next_rows.append(
            {
                "district_id": int(d_id),
                "district_name": str(g.iloc[-1]["district_name"]),
                "district_code": str(g.iloc[-1]["district_code"]),
                "predicted_calls": round(pred_val, 1),
                "last_week_calls": int(last_7),
            }
        )

    next_rows.sort(key=lambda r: r["predicted_calls"], reverse=True)

    return {
        "model_name": "Ridge Lag Regression (lag-1, lag-7, 7d-mean, weekend + district)",
        "baseline_name": "Last week same day (t - 7)",
        "split": {
            "train_start": train_df["date"].min().isoformat(),
            "train_end": train_df["date"].max().isoformat(),
            "test_start": test_df["date"].min().isoformat(),
            "test_end": test_df["date"].max().isoformat(),
            "train_rows": len(train_df),
            "test_rows": len(test_df),
        },
        "metrics": {
            "model_mae": model_mae,
            "model_rmse": model_rmse,
            "baseline_mae": baseline_mae,
            "baseline_rmse": baseline_rmse,
            "mae_improvement": round(baseline_mae - model_mae, 2),
        },
        "test_series": test_series,
        "next_day_forecast": {
            "target_date": target_date.isoformat(),
            "total_predicted_calls": round(sum(r["predicted_calls"] for r in next_rows), 1),
            "total_last_week_calls": sum(r["last_week_calls"] for r in next_rows),
            "per_district": next_rows,
        },
    }
