from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from calls.forecasting import ForecastError, run_daily_volume_forecast
from calls.models import CallRecord, District

IST = ZoneInfo("Asia/Kolkata")


@pytest.fixture
def weekly_series_calls(db):
    """Create 25 days of deterministic weekly-patterned calls across 2 districts."""
    vsp = District.objects.create(name="Visakhapatnam", code="VSP")
    gnt = District.objects.create(name="Guntur", code="GNT")
    start = datetime(2026, 11, 1, 10, 0, tzinfo=IST)

    records = []
    idx = 0
    for day_offset in range(25):
        day_dt = start + timedelta(days=day_offset)
        # Deterministic weekly pattern: higher volume on weekdays, lower on weekends
        vsp_count = 2 if day_dt.weekday() >= 5 else 5
        gnt_count = 1 if day_dt.weekday() >= 5 else 3

        for _ in range(vsp_count):
            idx += 1
            records.append(
                CallRecord(
                    external_call_id=f"F-{idx}",
                    district=vsp,
                    call_time=day_dt,
                    issue_type="Power Outage",
                    wait_time_seconds=20,
                    duration_seconds=150,
                    status="answered",
                    resolved=True,
                    is_simulated=True,
                )
            )
        for _ in range(gnt_count):
            idx += 1
            records.append(
                CallRecord(
                    external_call_id=f"F-{idx}",
                    district=gnt,
                    call_time=day_dt,
                    issue_type="Water Supply",
                    wait_time_seconds=25,
                    duration_seconds=140,
                    status="answered",
                    resolved=True,
                    is_simulated=True,
                )
            )

    CallRecord.objects.bulk_create(records)
    return {"vsp": vsp, "gnt": gnt}


def test_forecast_temporal_split_and_baseline_comparison(weekly_series_calls):
    result = run_daily_volume_forecast(CallRecord.objects.all(), test_days=5)

    split = result["split"]
    assert split["train_end"] < split["test_start"]
    assert split["train_rows"] > 0
    assert split["test_rows"] == 10  # 5 test days * 2 districts

    metrics = result["metrics"]
    assert metrics["baseline_mae"] == 0.0  # Exact weekly pattern -> last week is exact
    assert metrics["model_mae"] >= 0.0
    assert metrics["model_mae"] < 1.0

    assert len(result["test_series"]) == 5
    assert len(result["next_day_forecast"]["per_district"]) == 2


def test_forecast_api_and_insufficient_history_error(db, weekly_series_calls):
    User = get_user_model()
    user = User.objects.create_user(username="forecaster", password="pw")
    client = APIClient()
    client.force_authenticate(user=user)

    ok = client.get("/api/forecast/?district=VSP&test_days=5")
    assert ok.status_code == 200
    body = ok.json()
    assert body["filters"]["district"]["code"] == "VSP"
    assert len(body["next_day_forecast"]["per_district"]) == 1
    assert "simulated" in body["meta"]["disclaimer"].lower()

    # Too few days -> clean HTTP 400
    CallRecord.objects.all().delete()
    CallRecord.objects.create(
        external_call_id="SHORT-1",
        district=weekly_series_calls["vsp"],
        call_time=datetime(2026, 12, 1, 10, 0, tzinfo=IST),
        issue_type="Other",
        wait_time_seconds=10,
        duration_seconds=60,
        status="answered",
        resolved=True,
        is_simulated=True,
    )
    with pytest.raises(ForecastError):
        run_daily_volume_forecast(CallRecord.objects.all())

    bad = client.get("/api/forecast/")
    assert bad.status_code == 400
