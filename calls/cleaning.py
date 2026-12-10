"""CSV import and cleaning pipeline for call records using pandas."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

import pandas as pd

IST = ZoneInfo("Asia/Kolkata")

REQUIRED_COLUMNS = (
    "call_id",
    "district",
    "call_time",
    "issue_type",
    "wait_time_seconds",
    "duration_seconds",
    "status",
    "resolved",
)

TRUE_VALUES = {"true", "1", "yes", "y"}
FALSE_VALUES = {"false", "0", "no", "n"}
VALID_STATUSES = {"answered", "abandoned"}


@dataclass
class CleaningResult:
    clean_df: pd.DataFrame
    rejected_df: pd.DataFrame
    summary: dict[str, Any]


def _clean_str(value: Any) -> str:
    if value is None or pd.isna(value):
        return ""
    return " ".join(str(value).strip().split())


def _parse_int(value: str) -> int | None:
    try:
        parsed = float(value)
    except ValueError:
        return None
    if not parsed.is_integer():
        return None
    return int(parsed)


def _parse_bool(value: str) -> bool | None:
    lowered = value.lower()
    if lowered in TRUE_VALUES:
        return True
    if lowered in FALSE_VALUES:
        return False
    return None


def _parse_timestamp(value: str) -> pd.Timestamp | None:
    ts = pd.to_datetime(value, errors="coerce")
    if pd.isna(ts):
        return None
    if ts.tzinfo is None:
        ts = ts.tz_localize(IST)
    else:
        ts = ts.tz_convert(IST)
    return ts


def clean_calls_dataframe(
    raw_df: pd.DataFrame,
    district_lookup: dict[str, int],
    existing_call_ids: set[str] | None = None,
    default_is_simulated: bool = True,
) -> CleaningResult:
    """Validate and clean raw call records, separating accepted and rejected rows."""
    missing_cols = [col for col in REQUIRED_COLUMNS if col not in raw_df.columns]
    if missing_cols:
        raise ValueError(f"Missing required CSV columns: {', '.join(missing_cols)}")

    existing_ids = existing_call_ids or set()
    seen_in_csv: set[str] = set()
    has_sim_col = "is_simulated" in raw_df.columns

    clean_rows: list[dict[str, Any]] = []
    rejected_rows: list[dict[str, Any]] = []
    rejection_counts: dict[str, int] = {}

    def reject(row_dict: dict[str, Any], row_num: int, reason: str) -> None:
        rejection_counts[reason] = rejection_counts.get(reason, 0) + 1
        rejected_rows.append({"row_number": row_num, "rejection_reason": reason, **row_dict})

    for idx, row in raw_df.iterrows():
        row_num = int(idx) + 2  # 1-based CSV line number accounting for header
        raw_dict = row.to_dict()

        cleaned_fields = {col: _clean_str(row[col]) for col in REQUIRED_COLUMNS}
        if any(cleaned_fields[col] == "" for col in REQUIRED_COLUMNS):
            reject(raw_dict, row_num, "missing_required_value")
            continue

        call_id = cleaned_fields["call_id"]
        if call_id in seen_in_csv:
            reject(raw_dict, row_num, "duplicate_in_csv")
            continue
        seen_in_csv.add(call_id)

        if call_id in existing_ids:
            reject(raw_dict, row_num, "duplicate_in_db")
            continue

        district_key = cleaned_fields["district"].lower()
        district_id = district_lookup.get(district_key)
        if district_id is None:
            reject(raw_dict, row_num, "unknown_district")
            continue

        call_time = _parse_timestamp(cleaned_fields["call_time"])
        if call_time is None:
            reject(raw_dict, row_num, "invalid_call_time")
            continue

        wait_time = _parse_int(cleaned_fields["wait_time_seconds"])
        if wait_time is None:
            reject(raw_dict, row_num, "invalid_wait_time")
            continue
        if wait_time < 0:
            reject(raw_dict, row_num, "negative_wait_time")
            continue

        duration = _parse_int(cleaned_fields["duration_seconds"])
        if duration is None:
            reject(raw_dict, row_num, "invalid_duration")
            continue
        if duration < 0:
            reject(raw_dict, row_num, "negative_duration")
            continue

        status = cleaned_fields["status"].lower()
        if status not in VALID_STATUSES:
            reject(raw_dict, row_num, "invalid_status")
            continue

        resolved = _parse_bool(cleaned_fields["resolved"])
        if resolved is None:
            reject(raw_dict, row_num, "invalid_resolved_flag")
            continue

        if status == "abandoned" and (duration > 0 or resolved):
            reject(raw_dict, row_num, "invalid_abandoned_state")
            continue

        is_simulated = default_is_simulated
        if has_sim_col:
            sim_str = _clean_str(row["is_simulated"])
            if sim_str != "":
                parsed_sim = _parse_bool(sim_str)
                if parsed_sim is None:
                    reject(raw_dict, row_num, "invalid_is_simulated_flag")
                    continue
                is_simulated = parsed_sim

        clean_rows.append(
            {
                "external_call_id": call_id,
                "district_id": district_id,
                "call_time": call_time.to_pydatetime(),
                "issue_type": cleaned_fields["issue_type"],
                "wait_time_seconds": wait_time,
                "duration_seconds": duration,
                "status": status,
                "resolved": resolved,
                "is_simulated": is_simulated,
            }
        )

    clean_df = pd.DataFrame(clean_rows)
    rejected_df = pd.DataFrame(rejected_rows)
    summary = {
        "total_rows": len(raw_df),
        "accepted_rows": len(clean_rows),
        "rejected_rows": len(rejected_rows),
        "rejection_counts": rejection_counts,
    }
    return CleaningResult(clean_df=clean_df, rejected_df=rejected_df, summary=summary)


def load_and_clean_csv(
    csv_path: str | Path,
    district_lookup: dict[str, int],
    existing_call_ids: set[str] | None = None,
    default_is_simulated: bool = True,
) -> CleaningResult:
    """Read a CSV file with pandas and run the cleaning/validation pipeline."""
    raw_df = pd.read_csv(csv_path, dtype=object, keep_default_na=True)
    return clean_calls_dataframe(
        raw_df=raw_df,
        district_lookup=district_lookup,
        existing_call_ids=existing_call_ids,
        default_is_simulated=default_is_simulated,
    )
