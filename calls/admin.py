from django.contrib import admin

from .models import CallRecord, District


@admin.register(District)
class DistrictAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "created_at")
    search_fields = ("name", "code")


@admin.register(CallRecord)
class CallRecordAdmin(admin.ModelAdmin):
    list_display = (
        "external_call_id",
        "district",
        "call_time",
        "issue_type",
        "wait_time_seconds",
        "duration_seconds",
        "status",
        "resolved",
        "is_simulated",
    )
    list_filter = ("status", "resolved", "is_simulated", "district", "issue_type")
    search_fields = ("external_call_id", "issue_type", "district__name")
