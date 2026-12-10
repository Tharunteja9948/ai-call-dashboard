"""Simulated Andhra Pradesh call-center CSV generator.

NOTE: All generated rows are explicitly labeled `is_simulated=True`.
Simulated data is for validating the data pipeline and models, NOT real AP statistics.
"""

from __future__ import annotations

import random
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import pandas as pd

from .districts import AP_DISTRICTS

IST = ZoneInfo("Asia/Kolkata")

ISSUE_TYPES = [
    ("Power Outage", 0.24),
    ("Water Supply", 0.20),
    ("Road Repair", 0.16),
    ("Sanitation", 0.14),
    ("Healthcare", 0.11),
    ("Billing & Tax", 0.09),
    ("Other", 0.06),
]

# Higher weights for larger population centers so district comparisons look realistic.
DISTRICT_WEIGHTS: dict[str, float] = {
    "VSP": 2.2,
    "NTR": 2.0,
    "GNT": 1.9,
    "TPT": 1.7,
    "KNL": 1.6,
    "NLR": 1.5,
    "EGD": 1.5,
    "ATP": 1.4,
    "KKD": 1.4,
    "YSR": 1.3,
}


def generate_simulated_calls_csv(
    output_path: str | Path,
    num_valid_rows: int = 1500,
    days: int = 60,
    include_dirty_rows: bool = True,
    seed: int = 42,
) -> Path:
    """Generate a simulated AP calls CSV file, optionally injecting dirty rows for testing."""
    rng = random.Random(seed)
    end_date = datetime(2026, 12, 10, 18, 0, tzinfo=IST)
    start_date = end_date - timedelta(days=days)

    district_names = [name for name, _ in AP_DISTRICTS]
    district_weights = [DISTRICT_WEIGHTS.get(code, 1.0) for _, code in AP_DISTRICTS]
    issue_names = [name for name, _ in ISSUE_TYPES]
    issue_weights = [weight for _, weight in ISSUE_TYPES]

    rows: list[dict[str, object]] = []
    for i in range(1, num_valid_rows + 1):
        district = rng.choices(district_names, weights=district_weights, k=1)[0]
        issue = rng.choices(issue_names, weights=issue_weights, k=1)[0]

        day_offset = rng.randint(0, days - 1)
        # Daytime peak (8:00 - 20:00 IST)
        hour = rng.choices(
            list(range(24)),
            weights=[1 if h < 7 or h > 21 else 5 for h in range(24)],
            k=1,
        )[0]
        minute = rng.randint(0, 59)
        second = rng.randint(0, 59)
        call_dt = (start_date + timedelta(days=day_offset)).replace(
            hour=hour, minute=minute, second=second
        )

        # ~15% abandoned
        is_abandoned = rng.random() < 0.15
        if is_abandoned:
            status = "abandoned"
            wait_time = rng.randint(45, 240)
            duration = 0
            resolved = False
        else:
            status = "answered"
            wait_time = rng.randint(5, 95)
            duration = rng.randint(60, 600)
            resolved = rng.random() < 0.82

        rows.append(
            {
                "call_id": f"SIM-AP-{i:06d}",
                "district": district,
                "call_time": call_dt.isoformat(),
                "issue_type": issue,
                "wait_time_seconds": wait_time,
                "duration_seconds": duration,
                "status": status,
                "resolved": resolved,
                "is_simulated": True,
            }
        )

    if include_dirty_rows and rows:
        dirty_rows = [
            # Duplicate call_id
            {**rows[0]},
            {**rows[1]},
            # Missing values
            {
                "call_id": "SIM-DIRTY-001",
                "district": "",
                "call_time": rows[2]["call_time"],
                "issue_type": "Water Supply",
                "wait_time_seconds": 20,
                "duration_seconds": 120,
                "status": "answered",
                "resolved": True,
                "is_simulated": True,
            },
            {
                "call_id": "SIM-DIRTY-002",
                "district": "Guntur",
                "call_time": "",
                "issue_type": "Power Outage",
                "wait_time_seconds": 15,
                "duration_seconds": 90,
                "status": "answered",
                "resolved": False,
                "is_simulated": True,
            },
            # Unknown district name
            {
                "call_id": "SIM-DIRTY-003",
                "district": "Unknown Pradesh",
                "call_time": rows[3]["call_time"],
                "issue_type": "Road Repair",
                "wait_time_seconds": 30,
                "duration_seconds": 180,
                "status": "answered",
                "resolved": True,
                "is_simulated": True,
            },
            # Negative duration & negative wait time
            {
                "call_id": "SIM-DIRTY-004",
                "district": "Visakhapatnam",
                "call_time": rows[4]["call_time"],
                "issue_type": "Sanitation",
                "wait_time_seconds": 25,
                "duration_seconds": -45,
                "status": "answered",
                "resolved": True,
                "is_simulated": True,
            },
            {
                "call_id": "SIM-DIRTY-005",
                "district": "Tirupati",
                "call_time": rows[5]["call_time"],
                "issue_type": "Healthcare",
                "wait_time_seconds": -10,
                "duration_seconds": 150,
                "status": "answered",
                "resolved": False,
                "is_simulated": True,
            },
            # Invalid abandoned state (duration > 0)
            {
                "call_id": "SIM-DIRTY-006",
                "district": "Kurnool",
                "call_time": rows[6]["call_time"],
                "issue_type": "Billing & Tax",
                "wait_time_seconds": 60,
                "duration_seconds": 110,
                "status": "abandoned",
                "resolved": False,
                "is_simulated": True,
            },
        ]
        rows.extend(dirty_rows)

    out_path = Path(output_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(out_path, index=False)
    return out_path
