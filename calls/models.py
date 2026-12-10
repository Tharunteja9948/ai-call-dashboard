from django.db import models


class District(models.Model):
    """Administrative district covered by the call center."""

    name = models.CharField(max_length=100, unique=True)
    code = models.CharField(max_length=16, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "districts"
        ordering = ["name"]

    def __str__(self) -> str:
        return f"{self.name} ({self.code})"


class CallRecord(models.Model):
    """Single inbound helpline call record."""

    class Status(models.TextChoices):
        ANSWERED = "answered", "Answered"
        ABANDONED = "abandoned", "Abandoned"

    external_call_id = models.CharField(max_length=64, unique=True)
    district = models.ForeignKey(
        District,
        on_delete=models.PROTECT,
        related_name="calls",
    )
    call_time = models.DateTimeField(db_index=True)
    issue_type = models.CharField(max_length=80, db_index=True)
    wait_time_seconds = models.PositiveIntegerField()
    duration_seconds = models.PositiveIntegerField()
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        db_index=True,
    )
    resolved = models.BooleanField(default=False)
    is_simulated = models.BooleanField(default=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "calls"
        ordering = ["-call_time"]
        indexes = [
            models.Index(fields=["district", "call_time"], name="idx_calls_district_time"),
            models.Index(fields=["call_time", "status"], name="idx_calls_time_status"),
        ]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(wait_time_seconds__gte=0),
                name="chk_calls_wait_nonneg",
            ),
            models.CheckConstraint(
                condition=models.Q(duration_seconds__gte=0),
                name="chk_calls_duration_nonneg",
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(status="answered")
                    | (models.Q(duration_seconds=0) & models.Q(resolved=False))
                ),
                name="chk_calls_abandoned_zero_dur_unresolved",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.external_call_id} [{self.district.code}] {self.status}"
