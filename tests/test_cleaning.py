import pandas as pd

from calls.cleaning import clean_calls_dataframe
from calls.districts import build_district_lookup


def _district_lookup():
    return build_district_lookup(
        [
            (1, "Visakhapatnam", "VSP"),
            (2, "Guntur", "GNT"),
        ]
    )


def test_clean_calls_accepts_valid_and_aliases_and_rejects_dirty_rows():
    raw = pd.DataFrame(
        [
            # Valid canonical row
            {
                "call_id": "C-1",
                "district": "Guntur",
                "call_time": "2026-12-01T10:15:00+05:30",
                "issue_type": "Power Outage",
                "wait_time_seconds": "15",
                "duration_seconds": "120",
                "status": "ANSWERED",
                "resolved": "true",
            },
            # Valid alias ("Vizag" -> Visakhapatnam) and abandoned
            {
                "call_id": "C-2",
                "district": "Vizag",
                "call_time": "2026-12-01T11:00:00+05:30",
                "issue_type": "Water Supply",
                "wait_time_seconds": "90",
                "duration_seconds": "0",
                "status": "abandoned",
                "resolved": "false",
            },
            # Duplicate in CSV
            {
                "call_id": "C-1",
                "district": "Guntur",
                "call_time": "2026-12-01T10:15:00+05:30",
                "issue_type": "Power Outage",
                "wait_time_seconds": "15",
                "duration_seconds": "120",
                "status": "answered",
                "resolved": "true",
            },
            # Duplicate already in DB
            {
                "call_id": "C-EXISTING",
                "district": "Guntur",
                "call_time": "2026-12-01T10:20:00+05:30",
                "issue_type": "Power Outage",
                "wait_time_seconds": "10",
                "duration_seconds": "60",
                "status": "answered",
                "resolved": "false",
            },
            # Missing value
            {
                "call_id": "C-3",
                "district": "",
                "call_time": "2026-12-01T12:00:00+05:30",
                "issue_type": "Sanitation",
                "wait_time_seconds": "20",
                "duration_seconds": "100",
                "status": "answered",
                "resolved": "true",
            },
            # Unknown district
            {
                "call_id": "C-4",
                "district": "Atlantis",
                "call_time": "2026-12-01T12:10:00+05:30",
                "issue_type": "Sanitation",
                "wait_time_seconds": "20",
                "duration_seconds": "100",
                "status": "answered",
                "resolved": "true",
            },
            # Negative duration
            {
                "call_id": "C-5",
                "district": "GNT",
                "call_time": "2026-12-01T12:20:00+05:30",
                "issue_type": "Road Repair",
                "wait_time_seconds": "10",
                "duration_seconds": "-5",
                "status": "answered",
                "resolved": "false",
            },
            # Negative wait time
            {
                "call_id": "C-6",
                "district": "GNT",
                "call_time": "2026-12-01T12:25:00+05:30",
                "issue_type": "Road Repair",
                "wait_time_seconds": "-2",
                "duration_seconds": "90",
                "status": "answered",
                "resolved": "true",
            },
            # Invalid abandoned state (duration > 0)
            {
                "call_id": "C-7",
                "district": "VSP",
                "call_time": "2026-12-01T12:30:00+05:30",
                "issue_type": "Healthcare",
                "wait_time_seconds": "50",
                "duration_seconds": "45",
                "status": "abandoned",
                "resolved": "false",
            },
        ]
    )

    result = clean_calls_dataframe(
        raw_df=raw,
        district_lookup=_district_lookup(),
        existing_call_ids={"C-EXISTING"},
    )

    assert result.summary["total_rows"] == 9
    assert result.summary["accepted_rows"] == 2
    assert result.summary["rejected_rows"] == 7
    assert result.summary["rejection_counts"] == {
        "duplicate_in_csv": 1,
        "duplicate_in_db": 1,
        "missing_required_value": 1,
        "unknown_district": 1,
        "negative_duration": 1,
        "negative_wait_time": 1,
        "invalid_abandoned_state": 1,
    }
    assert list(result.clean_df["external_call_id"]) == ["C-1", "C-2"]
    assert list(result.clean_df["district_id"]) == [2, 1]
