from datetime import datetime
from zoneinfo import ZoneInfo

import pytest
from django.contrib.auth import get_user_model
from django.test import Client
from rest_framework.test import APIClient

from calls.kpis import calculate_kpis_from_queryset, calculate_kpis_from_records
from calls.models import CallRecord, District

IST = ZoneInfo("Asia/Kolkata")


@pytest.fixture
def auth_user(db):
    User = get_user_model()
    return User.objects.create_user(username="tester", password="test-password-123")


@pytest.fixture
def auth_api_client(auth_user):
    client = APIClient()
    client.force_authenticate(user=auth_user)
    return client


@pytest.fixture
def hand_calculated_calls(db):
    """Insert a 5-call sample whose KPIs are verified by hand in docs/KPI_DEFINITIONS.md."""
    vsp = District.objects.create(name="Visakhapatnam", code="VSP")
    gnt = District.objects.create(name="Guntur", code="GNT")

    records = [
        CallRecord(
            external_call_id="H-1",
            district=vsp,
            call_time=datetime(2026, 12, 1, 9, 0, tzinfo=IST),
            issue_type="Power Outage",
            wait_time_seconds=10,
            duration_seconds=120,
            status="answered",
            resolved=True,
            is_simulated=True,
        ),
        CallRecord(
            external_call_id="H-2",
            district=vsp,
            call_time=datetime(2026, 12, 1, 14, 0, tzinfo=IST),
            issue_type="Water Supply",
            wait_time_seconds=20,
            duration_seconds=180,
            status="answered",
            resolved=True,
            is_simulated=True,
        ),
        CallRecord(
            external_call_id="H-3",
            district=gnt,
            call_time=datetime(2026, 12, 2, 10, 0, tzinfo=IST),
            issue_type="Power Outage",
            wait_time_seconds=30,
            duration_seconds=300,
            status="answered",
            resolved=False,
            is_simulated=True,
        ),
        CallRecord(
            external_call_id="H-4",
            district=gnt,
            call_time=datetime(2026, 12, 2, 11, 0, tzinfo=IST),
            issue_type="Road Repair",
            wait_time_seconds=20,
            duration_seconds=200,
            status="answered",
            resolved=True,
            is_simulated=True,
        ),
        CallRecord(
            external_call_id="H-5",
            district=gnt,
            call_time=datetime(2026, 12, 2, 16, 0, tzinfo=IST),
            issue_type="Power Outage",
            wait_time_seconds=120,
            duration_seconds=0,
            status="abandoned",
            resolved=False,
            is_simulated=True,
        ),
    ]
    CallRecord.objects.bulk_create(records)
    return {"vsp": vsp, "gnt": gnt}


def test_hand_calculated_kpis_match_python_queryset_and_api(
    auth_api_client, hand_calculated_calls
):
    expected = {
        "total_calls": 5,
        "answered_calls": 4,
        "abandoned_calls": 1,
        "resolved_calls": 3,
        "answer_rate_pct": 80.0,
        "abandonment_rate_pct": 20.0,
        "avg_wait_seconds": 40.0,
        "answered_avg_wait_seconds": 20.0,
        "abandoned_avg_wait_seconds": 120.0,
        "avg_handling_time_seconds": 200.0,
        "resolution_rate_pct": 75.0,
    }

    py_kpis = calculate_kpis_from_records(
        CallRecord.objects.values("wait_time_seconds", "duration_seconds", "status", "resolved")
    )
    qs_kpis = calculate_kpis_from_queryset(CallRecord.objects.all())
    assert py_kpis == expected
    assert qs_kpis == expected

    kpi_res = auth_api_client.get("/api/kpis/")
    assert kpi_res.status_code == 200
    assert kpi_res.json()["kpis"] == expected

    dash_res = auth_api_client.get("/api/dashboard/")
    assert dash_res.status_code == 200
    payload = dash_res.json()
    assert payload["kpis"] == expected
    assert payload["meta"]["includes_simulated"] is True
    assert payload["daily_trend"] == [
        {"date": "2026-12-01", "total_calls": 2, "answered_calls": 2, "abandoned_calls": 0},
        {"date": "2026-12-02", "total_calls": 3, "answered_calls": 2, "abandoned_calls": 1},
    ]
    assert payload["issue_breakdown"][0]["issue_type"] == "Power Outage"
    assert payload["issue_breakdown"][0]["total_calls"] == 3


def test_dashboard_filters_by_date_and_district(auth_api_client, hand_calculated_calls):
    # Filter to Guntur on 2026-12-02 -> H-3, H-4, H-5 (2 answered, 1 abandoned, 1 resolved)
    res = auth_api_client.get(
        "/api/dashboard/?start_date=2026-12-02&end_date=2026-12-02&district=GNT"
    )
    assert res.status_code == 200
    kpis = res.json()["kpis"]
    assert kpis == {
        "total_calls": 3,
        "answered_calls": 2,
        "abandoned_calls": 1,
        "resolved_calls": 1,
        "answer_rate_pct": 66.67,
        "abandonment_rate_pct": 33.33,
        "avg_wait_seconds": 56.67,
        "answered_avg_wait_seconds": 25.0,
        "abandoned_avg_wait_seconds": 120.0,
        "avg_handling_time_seconds": 250.0,
        "resolution_rate_pct": 50.0,
    }


def test_dashboard_filter_validation_and_empty_state(auth_api_client, hand_calculated_calls):
    assert auth_api_client.get("/api/kpis/?start_date=not-a-date").status_code == 400
    assert (
        auth_api_client.get("/api/kpis/?start_date=2026-12-05&end_date=2026-12-01").status_code
        == 400
    )
    assert auth_api_client.get("/api/kpis/?district=UNKNOWN").status_code == 400

    empty = auth_api_client.get("/api/kpis/?start_date=2026-01-01&end_date=2026-01-02")
    assert empty.status_code == 200
    assert empty.json()["kpis"]["total_calls"] == 0
    assert empty.json()["kpis"]["answer_rate_pct"] == 0.0
    assert empty.json()["kpis"]["avg_handling_time_seconds"] == 0.0


def test_authentication_guards_and_login_flow(auth_user, hand_calculated_calls):
    anon_api = APIClient()
    assert anon_api.get("/api/kpis/").status_code in (401, 403)
    assert anon_api.get("/api/dashboard/").status_code in (401, 403)
    assert anon_api.get("/api/forecast/").status_code in (401, 403)

    web_client = Client()
    redir = web_client.get("/")
    assert redir.status_code == 302
    assert "/login/" in redir["Location"]

    login_page = web_client.get("/login/")
    assert login_page.status_code == 200

    logged_in = web_client.post(
        "/login/",
        {"username": "tester", "password": "test-password-123"},
        follow=True,
    )
    assert logged_in.status_code == 200
    assert b"Helpline Calls Dashboard" in logged_in.content
