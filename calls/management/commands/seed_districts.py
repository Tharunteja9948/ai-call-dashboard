from django.core.management.base import BaseCommand

from calls.districts import AP_DISTRICTS
from calls.models import District


class Command(BaseCommand):
    help = "Seed canonical Andhra Pradesh districts into the database."

    def handle(self, *args, **options):
        created_count = 0
        for name, code in AP_DISTRICTS:
            _, created = District.objects.get_or_create(
                code=code,
                defaults={"name": name},
            )
            if created:
                created_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Seeded districts: {created_count} created, {District.objects.count()} total."
            )
        )
