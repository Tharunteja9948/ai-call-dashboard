from pathlib import Path

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from calls.cleaning import load_and_clean_csv
from calls.districts import build_district_lookup
from calls.models import CallRecord, District


class Command(BaseCommand):
    help = "Load a calls CSV with pandas, clean/validate rows, and import valid calls."

    def add_arguments(self, parser):
        parser.add_argument("csv_path", help="Path to the input CSV file.")
        parser.add_argument(
            "--rejects-out",
            default="data/rejected_calls.csv",
            help="Path to write rejected rows (if any).",
        )
        parser.add_argument(
            "--real",
            action="store_true",
            help="Mark imported calls without is_simulated column as real (is_simulated=False).",
        )

    def handle(self, *args, **options):
        csv_path = Path(options["csv_path"])
        if not csv_path.exists():
            raise CommandError(f"CSV file not found: {csv_path}")

        districts = list(District.objects.values_list("id", "name", "code"))
        if not districts:
            raise CommandError("No districts found in DB. Run `python manage.py seed_districts` first.")

        district_lookup = build_district_lookup(districts)
        existing_ids = set(CallRecord.objects.values_list("external_call_id", flat=True))

        result = load_and_clean_csv(
            csv_path=csv_path,
            district_lookup=district_lookup,
            existing_call_ids=existing_ids,
            default_is_simulated=not options["real"],
        )

        if not result.rejected_df.empty:
            rejects_path = Path(options["rejects_out"])
            rejects_path.parent.mkdir(parents=True, exist_ok=True)
            result.rejected_df.to_csv(rejects_path, index=False)
            self.stdout.write(
                self.style.WARNING(
                    f"Rejected {len(result.rejected_df)} rows -> {rejects_path}"
                )
            )

        if not result.clean_df.empty:
            records = [
                CallRecord(
                    external_call_id=row["external_call_id"],
                    district_id=int(row["district_id"]),
                    call_time=row["call_time"],
                    issue_type=row["issue_type"],
                    wait_time_seconds=int(row["wait_time_seconds"]),
                    duration_seconds=int(row["duration_seconds"]),
                    status=row["status"],
                    resolved=bool(row["resolved"]),
                    is_simulated=bool(row["is_simulated"]),
                )
                for row in result.clean_df.to_dict(orient="records")
            ]
            with transaction.atomic():
                CallRecord.objects.bulk_create(records, batch_size=500)

        summary = result.summary
        self.stdout.write(
            self.style.SUCCESS(
                f"Import complete: total={summary['total_rows']}, "
                f"accepted={summary['accepted_rows']}, "
                f"rejected={summary['rejected_rows']}, "
                f"reasons={summary['rejection_counts']}"
            )
        )
