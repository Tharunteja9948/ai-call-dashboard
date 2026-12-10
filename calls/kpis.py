"""Server-side filtering, KPI calculation, and dashboard aggregation helpers."""

from __future__ import annotations

from collections import defaultdict
from datetime import date, datetime, time
from typing import TYPE_CHECKING, Any, Iterable, Mapping
from zoneinfo import ZoneInfo

from django.db.models import Avg, Count, Max, Min, Q
from rest_framework.exceptions import ValidationError

if TYPE_CHECKING:
    from django.db.models import QuerySet
    from .models import CallRecord

IST = ZoneInfo("Asia/Kolkata")


def _pct(numerator: int, denominator: int) -> float:
    if denominator == 0:
        return 0.0
    return round((numerator / denominator) * 100.0, 2)


def _round_float(value: float | None) -> float:
    if value is None:
        return 0.0
    return round(float(value), 2)


def parse_date_param(raw: str | None, param_name: str) -> date | None:
    """Parse an ISO YYYY-MM-DD query parameter or raise a DRF ValidationError."""
    if raw is None or raw.strip() == "":
        return None
    try:
        return date.fromisoformat(raw.strip())
    except ValueError as exc:
        raise ValidationError({param_name: f"Invalid date '{raw}'. Expected YYYY-MM-DD."}) from exc


def filter_calls_queryset(
    queryset: QuerySet[CallRecord],
    start_date: date | None = None,
    end_date: date | None = None,
    district_param: str | None = None,
) -> tuple[QuerySet[CallRecord], dict[str, Any]]:
    """Filter CallRecord queryset by IST date bounds and district id/code."""
    from .models import District

    if start_date and end_date and start_date > end_date:
        raise ValidationError({"date_range": "start_date must be on or before end_date."})

    filtered = queryset
    applied_district: dict[str, Any] | None = None

    if start_date is not None:
        start_dt = datetime.combine(start_date, time.min, tzinfo=IST)
        filtered = filtered.filter(call_time__gte=start_dt)

    if end_date is not None:
        end_dt = datetime.combine(end_date, time.max, tzinfo=IST)
        filtered = filtered.filter(call_time__lte=end_dt)

    if district_param is not None and district_param.strip() not in ("", "all"):
        token = district_param.strip()
        if token.isdigit():
            district_obj = District.objects.filter(id=int(token)).first()
        else:
            district_obj = District.objects.filter(code__iexact=token).first()

        if district_obj is None:
            raise ValidationError({"district": f"Unknown district '{token}'."})

        filtered = filtered.filter(district_id=district_obj.id)
        applied_district = {
            "id": district_obj.id,
            "name": district_obj.name,
            "code": district_obj.code,
        }

    applied_filters = {
        "start_date": start_date.isoformat() if start_date else None,
        "end_date": end_date.isoformat() if end_date else None,
        "district": applied_district,
    }
    return filtered, applied_filters


def calculate_kpis_from_records(records: Iterable[Mapping[str, Any]]) -> dict[str, Any]:
    """Compute KPIs in Python from an iterable of call-record mappings."""
    total_calls = 0
    answered_calls = 0
    abandoned_calls = 0
    resolved_calls = 0

    wait_total_sum = 0
    wait_answered_sum = 0
    wait_abandoned_sum = 0
    duration_answered_sum = 0

    for rec in records:
        total_calls += 1
        wait = int(rec["wait_time_seconds"])
        duration = int(rec["duration_seconds"])
        status = str(rec["status"]).lower()
        resolved = bool(rec["resolved"])

        wait_total_sum += wait
        if status == "answered":
            answered_calls += 1
            wait_answered_sum += wait
            duration_answered_sum += duration
            if resolved:
                resolved_calls += 1
        elif status == "abandoned":
            abandoned_calls += 1
            wait_abandoned_sum += wait

    return {
        "total_calls": total_calls,
        "answered_calls": answered_calls,
        "abandoned_calls": abandoned_calls,
        "resolved_calls": resolved_calls,
        "answer_rate_pct": _pct(answered_calls, total_calls),
        "abandonment_rate_pct": _pct(abandoned_calls, total_calls),
        "avg_wait_seconds": round(wait_total_sum / total_calls, 2) if total_calls else 0.0,
        "answered_avg_wait_seconds": (
            round(wait_answered_sum / answered_calls, 2) if answered_calls else 0.0
        ),
        "abandoned_avg_wait_seconds": (
            round(wait_abandoned_sum / abandoned_calls, 2) if abandoned_calls else 0.0
        ),
        "avg_handling_time_seconds": (
            round(duration_answered_sum / answered_calls, 2) if answered_calls else 0.0
        ),
        "resolution_rate_pct": _pct(resolved_calls, answered_calls),
    }


def calculate_kpis_from_queryset(queryset: QuerySet[CallRecord]) -> dict[str, Any]:
    """Compute KPIs on the database server from a filtered CallRecord QuerySet."""
    agg = queryset.aggregate(
        total_calls=Count("id"),
        answered_calls=Count("id", filter=Q(status="answered")),
        abandoned_calls=Count("id", filter=Q(status="abandoned")),
        resolved_calls=Count("id", filter=Q(status="answered", resolved=True)),
        avg_wait_seconds=Avg("wait_time_seconds"),
        answered_avg_wait_seconds=Avg("wait_time_seconds", filter=Q(status="answered")),
        abandoned_avg_wait_seconds=Avg("wait_time_seconds", filter=Q(status="abandoned")),
        avg_handling_time_seconds=Avg("duration_seconds", filter=Q(status="answered")),
    )

    total_calls = agg["total_calls"] or 0
    answered_calls = agg["answered_calls"] or 0
    abandoned_calls = agg["abandoned_calls"] or 0
    resolved_calls = agg["resolved_calls"] or 0

    return {
        "total_calls": total_calls,
        "answered_calls": answered_calls,
        "abandoned_calls": abandoned_calls,
        "resolved_calls": resolved_calls,
        "answer_rate_pct": _pct(answered_calls, total_calls),
        "abandonment_rate_pct": _pct(abandoned_calls, total_calls),
        "avg_wait_seconds": _round_float(agg["avg_wait_seconds"]),
        "answered_avg_wait_seconds": _round_float(agg["answered_avg_wait_seconds"]),
        "abandoned_avg_wait_seconds": _round_float(agg["abandoned_avg_wait_seconds"]),
        "avg_handling_time_seconds": _round_float(agg["avg_handling_time_seconds"]),
        "resolution_rate_pct": _pct(resolved_calls, answered_calls),
    }


def build_daily_trend(queryset: QuerySet[CallRecord]) -> list[dict[str, Any]]:
    """Aggregate daily call counts in IST without requiring MySQL tzinfo tables."""
    buckets: dict[str, dict[str, int]] = defaultdict(
        lambda: {"total": 0, "answered": 0, "abandoned": 0}
    )

    for call_time, status in queryset.values_list("call_time", "status"):
        day_key = call_time.astimezone(IST).date().isoformat()
        buckets[day_key]["total"] += 1
        if status == "answered":
            buckets[day_key]["answered"] += 1
        elif status == "abandoned":
            buckets[day_key]["abandoned"] += 1

    return [
        {
            "date": day_key,
            "total_calls": counts["total"],
            "answered_calls": counts["answered"],
            "abandoned_calls": counts["abandoned"],
        }
        for day_key, counts in sorted(buckets.items())
    ]


def build_district_comparison(queryset: QuerySet[CallRecord]) -> list[dict[str, Any]]:
    """Aggregate call counts and rates per district on the server."""
    rows = (
        queryset.values("district__id", "district__name", "district__code")
        .annotate(
            total_calls=Count("id"),
            answered_calls=Count("id", filter=Q(status="answered")),
            abandoned_calls=Count("id", filter=Q(status="abandoned")),
            resolved_calls=Count("id", filter=Q(status="answered", resolved=True)),
        )
        .order_by("-total_calls", "district__name")
    )

    return [
        {
            "district_id": row["district__id"],
            "district_name": row["district__name"],
            "district_code": row["district__code"],
            "total_calls": row["total_calls"],
            "answered_calls": row["answered_calls"],
            "abandoned_calls": row["abandoned_calls"],
            "answer_rate_pct": _pct(row["answered_calls"], row["total_calls"]),
            "resolution_rate_pct": _pct(row["resolved_calls"], row["answered_calls"]),
        }
        for row in rows
    ]


def build_issue_breakdown(queryset: QuerySet[CallRecord]) -> list[dict[str, Any]]:
    """Aggregate call counts by issue type on the server."""
    rows = (
        queryset.values("issue_type")
        .annotate(
            total_calls=Count("id"),
            answered_calls=Count("id", filter=Q(status="answered")),
            resolved_calls=Count("id", filter=Q(status="answered", resolved=True)),
        )
        .order_by("-total_calls", "issue_type")
    )

    grand_total = sum(row["total_calls"] for row in rows)
    return [
        {
            "issue_type": row["issue_type"],
            "total_calls": row["total_calls"],
            "share_pct": _pct(row["total_calls"], grand_total),
            "resolution_rate_pct": _pct(row["resolved_calls"], row["answered_calls"]),
        }
        for row in rows
    ]


def build_dashboard_meta(queryset: QuerySet[CallRecord]) -> dict[str, Any]:
    """Return data provenance and date span metadata for the filtered calls."""
    stats = queryset.aggregate(
        simulated_count=Count("id", filter=Q(is_simulated=True)),
        real_count=Count("id", filter=Q(is_simulated=False)),
        min_time=Min("call_time"),
        max_time=Max("call_time"),
    )
    sim_count = stats["simulated_count"] or 0
    real_count = stats["real_count"] or 0
    min_time = stats["min_time"]
    max_time = stats["max_time"]

    return {
        "includes_simulated": sim_count > 0,
        "simulated_count": sim_count,
        "real_count": real_count,
        "min_date": min_time.astimezone(IST).date().isoformat() if min_time else None,
        "max_date": max_time.astimezone(IST).date().isoformat() if max_time else None,
        "last_updated": datetime.now(IST).isoformat(timespec="seconds"),
    }


def build_dashboard_payload(
    queryset: QuerySet[CallRecord],
    applied_filters: dict[str, Any],
) -> dict[str, Any]:
    """Assemble full server-computed dashboard response payload."""
    return {
        "filters": applied_filters,
        "kpis": calculate_kpis_from_queryset(queryset),
        "daily_trend": build_daily_trend(queryset),
        "district_comparison": build_district_comparison(queryset),
        "issue_breakdown": build_issue_breakdown(queryset),
        "meta": build_dashboard_meta(queryset),
    }
