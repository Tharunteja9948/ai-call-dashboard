from django.core.management.base import BaseCommand

from calls.sample_data import generate_simulated_calls_csv


class Command(BaseCommand):
    help = "Generate simulated Andhra Pradesh call-center CSV data (labeled is_simulated=True)."

    def add_arguments(self, parser):
        parser.add_argument(
            "--output",
            default="data/simulated_ap_calls_raw.csv",
            help="Destination CSV path.",
        )
        parser.add_argument(
            "--rows",
            type=int,
            default=1500,
            help="Number of valid simulated rows to generate.",
        )
        parser.add_argument(
            "--days",
            type=int,
            default=60,
            help="Number of past days to span.",
        )
        parser.add_argument(
            "--no-dirty",
            action="store_true",
            help="Skip injecting sample dirty rows.",
        )

    def handle(self, *args, **options):
        path = generate_simulated_calls_csv(
            output_path=options["output"],
            num_valid_rows=options["rows"],
            days=options["days"],
            include_dirty_rows=not options["no_dirty"],
        )
        self.stdout.write(
            self.style.SUCCESS(
                f"Generated simulated AP call CSV (is_simulated=True) at: {path}"
            )
        )
