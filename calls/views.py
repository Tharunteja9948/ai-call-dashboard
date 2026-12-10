from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from rest_framework.exceptions import ValidationError
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from .forecasting import ForecastError, run_daily_volume_forecast
from .kpis import (
    build_dashboard_meta,
    build_dashboard_payload,
    calculate_kpis_from_queryset,
    filter_calls_queryset,
    parse_date_param,
)
from .models import CallRecord, District
from .serializers import DistrictSerializer


def _filtered_calls_from_request(request: Request):
    start_date = parse_date_param(request.query_params.get("start_date"), "start_date")
    end_date = parse_date_param(request.query_params.get("end_date"), "end_date")
    district_param = request.query_params.get("district")
    return filter_calls_queryset(
        CallRecord.objects.all(),
        start_date=start_date,
        end_date=end_date,
        district_param=district_param,
    )


class DistrictListView(APIView):
    """Return canonical districts and overall available call date bounds."""

    def get(self, request: Request) -> Response:
        districts = DistrictSerializer(District.objects.all(), many=True).data
        meta = build_dashboard_meta(CallRecord.objects.all())
        return Response({"districts": districts, "meta": meta})


class KpiSummaryView(APIView):
    """Return server-calculated KPIs for the requested date and district filters."""

    def get(self, request: Request) -> Response:
        filtered, applied_filters = _filtered_calls_from_request(request)
        return Response(
            {
                "filters": applied_filters,
                "kpis": calculate_kpis_from_queryset(filtered),
                "meta": build_dashboard_meta(filtered),
            }
        )


class DashboardDataView(APIView):
    """Return KPIs and aggregated chart series for the dashboard."""

    def get(self, request: Request) -> Response:
        filtered, applied_filters = _filtered_calls_from_request(request)
        return Response(build_dashboard_payload(filtered, applied_filters))


class ForecastView(APIView):
    """Train on older dates and evaluate daily volume predictions on newer dates."""

    def get(self, request: Request) -> Response:
        district_param = request.query_params.get("district")
        raw_test_days = request.query_params.get("test_days", "10")
        try:
            test_days = int(raw_test_days)
            if test_days < 3 or test_days > 60:
                raise ValueError
        except ValueError as exc:
            raise ValidationError({"test_days": "test_days must be an integer between 3 and 60."}) from exc

        filtered, applied_filters = filter_calls_queryset(
            CallRecord.objects.all(),
            district_param=district_param,
        )
        try:
            forecast = run_daily_volume_forecast(filtered, test_days=test_days)
        except ForecastError as exc:
            raise ValidationError({"detail": str(exc)}) from exc

        meta = build_dashboard_meta(filtered)
        meta["disclaimer"] = (
            "Forecasts on simulated records show pipeline functionality only, "
            "not actual Andhra Pradesh call volumes."
            if meta["includes_simulated"]
            else "Forecast trained on historical call records."
        )
        return Response({"filters": applied_filters, **forecast, "meta": meta})


@login_required
def dashboard_page(request):
    """Render the Chart.js analytics dashboard."""
    return render(request, "calls/dashboard.html")
