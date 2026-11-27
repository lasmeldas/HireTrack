from django.contrib import admin
from .models import Application, InterviewRound


class InterviewRoundInline(admin.TabularInline):
    model = InterviewRound
    extra = 0
    fields = ["round_number", "round_type", "scheduled_at", "interviewer", "outcome"]


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ["job_title", "get_display_company", "owner", "status", "applied_date", "excitement_level", "referral"]
    list_filter = ["status", "job_type", "work_mode", "referral"]
    search_fields = ["job_title", "company_name", "company__name"]
    readonly_fields = ["created_at", "updated_at", "days_since_applied"]
    inlines = [InterviewRoundInline]
    date_hierarchy = "applied_date"


@admin.register(InterviewRound)
class InterviewRoundAdmin(admin.ModelAdmin):
    list_display = ["application", "round_number", "round_type", "scheduled_at", "outcome"]
    list_filter = ["round_type", "outcome"]
