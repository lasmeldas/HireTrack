"""
Job Application model — tracks the full lifecycle of a job application.
Status flow:  SAVED → APPLIED → SCREENING → INTERVIEW → OFFER → ACCEPTED
                                                              ↘ REJECTED / WITHDRAWN
"""

from django.conf import settings
from django.db import models
from django.utils import timezone

from hiretrack.companies.models import Company


class Application(models.Model):
    """Core model: one job application from application to offer/rejection."""

    class Status(models.TextChoices):
        SAVED      = "saved",      "Saved"
        APPLIED    = "applied",    "Applied"
        SCREENING  = "screening",  "Screening"
        INTERVIEW  = "interview",  "Interview"
        OFFER      = "offer",      "Offer Received"
        ACCEPTED   = "accepted",   "Offer Accepted"
        REJECTED   = "rejected",   "Rejected"
        WITHDRAWN  = "withdrawn",  "Withdrawn"
        GHOSTED    = "ghosted",    "Ghosted"

    class WorkMode(models.TextChoices):
        REMOTE   = "remote",   "Remote"
        ONSITE   = "onsite",   "On-site"
        HYBRID   = "hybrid",   "Hybrid"

    class JobType(models.TextChoices):
        FULL_TIME  = "full_time",  "Full-time"
        PART_TIME  = "part_time",  "Part-time"
        CONTRACT   = "contract",   "Contract"
        INTERNSHIP = "internship", "Internship"
        FREELANCE  = "freelance",  "Freelance"

    # Relationships
    owner   = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="applications"
    )
    company = models.ForeignKey(
        Company, on_delete=models.SET_NULL, null=True, blank=True, related_name="applications"
    )

    # Job details
    job_title    = models.CharField(max_length=200)
    company_name = models.CharField(
        max_length=200, blank=True, default="",
        help_text="Fallback when no Company object is linked.",
    )
    job_url      = models.URLField(blank=True, default="", help_text="Link to the original job posting.")
    job_type     = models.CharField(max_length=20, choices=JobType.choices, default=JobType.FULL_TIME)
    work_mode    = models.CharField(max_length=10, choices=WorkMode.choices, default=WorkMode.HYBRID)
    location     = models.CharField(max_length=200, blank=True, default="")

    # Compensation
    salary_min   = models.PositiveIntegerField(null=True, blank=True, help_text="Min salary offered (USD/year).")
    salary_max   = models.PositiveIntegerField(null=True, blank=True, help_text="Max salary offered (USD/year).")
    equity       = models.CharField(max_length=50, blank=True, default="", help_text="Equity offered (e.g. '0.1%').")

    # Status & dates
    status       = models.CharField(max_length=20, choices=Status.choices, default=Status.SAVED)
    applied_date = models.DateField(null=True, blank=True)
    deadline     = models.DateField(null=True, blank=True, help_text="Application or offer deadline.")
    follow_up_date = models.DateField(null=True, blank=True, help_text="When to send a follow-up.")

    # Content
    description  = models.TextField(blank=True, default="", help_text="Job description copy.")
    cover_letter = models.TextField(blank=True, default="")
    notes        = models.TextField(blank=True, default="", help_text="Private notes and thoughts.")
    tags         = models.CharField(
        max_length=500, blank=True, default="",
        help_text="Comma-separated tags, e.g. 'python,django,remote'.",
    )

    # Tracking
    excitement_level = models.PositiveSmallIntegerField(
        null=True, blank=True,
        help_text="How excited are you? 1 (low) – 5 (dream job).",
    )
    referral       = models.BooleanField(default=False, help_text="Did you have an internal referral?")
    source         = models.CharField(
        max_length=100, blank=True, default="",
        help_text="Where you found the job: LinkedIn, company site, etc.",
    )

    created_at   = models.DateTimeField(auto_now_add=True)
    updated_at   = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]
        verbose_name = "Application"
        verbose_name_plural = "Applications"

    def __str__(self) -> str:
        company = self.company.name if self.company else self.company_name or "Unknown"
        return f"{self.job_title} @ {company} [{self.get_status_display()}]"

    def get_display_company(self) -> str:
        return self.company.name if self.company else self.company_name

    @property
    def days_since_applied(self) -> int | None:
        if self.applied_date:
            return (timezone.now().date() - self.applied_date).days
        return None

    @property
    def tag_list(self) -> list:
        return [t.strip() for t in self.tags.split(",") if t.strip()]


class InterviewRound(models.Model):
    """Represents one round of interviews within a job application."""

    class RoundType(models.TextChoices):
        PHONE_SCREEN  = "phone_screen",  "Phone Screen"
        TECHNICAL     = "technical",     "Technical Interview"
        SYSTEM_DESIGN = "system_design", "System Design"
        BEHAVIORAL    = "behavioral",    "Behavioral"
        HR            = "hr",            "HR Round"
        TAKE_HOME     = "take_home",     "Take-Home Assignment"
        FINAL         = "final",         "Final Round"
        OFFER_CALL    = "offer_call",    "Offer Call"

    class Outcome(models.TextChoices):
        PENDING  = "pending",  "Pending"
        PASSED   = "passed",   "Passed"
        FAILED   = "failed",   "Failed"
        DEFERRED = "deferred", "Deferred"

    application  = models.ForeignKey(Application, on_delete=models.CASCADE, related_name="interview_rounds")
    round_type   = models.CharField(max_length=20, choices=RoundType.choices)
    round_number = models.PositiveSmallIntegerField(default=1)
    scheduled_at = models.DateTimeField(null=True, blank=True)
    duration_min = models.PositiveSmallIntegerField(null=True, blank=True, help_text="Duration in minutes.")
    interviewer  = models.CharField(max_length=200, blank=True, default="")
    outcome      = models.CharField(max_length=20, choices=Outcome.choices, default=Outcome.PENDING)
    notes        = models.TextField(blank=True, default="")
    questions    = models.TextField(blank=True, default="", help_text="Questions asked during this round.")
    created_at   = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["round_number", "scheduled_at"]
        verbose_name = "Interview Round"
        verbose_name_plural = "Interview Rounds"

    def __str__(self) -> str:
        return f"{self.application.job_title} — Round {self.round_number}: {self.get_round_type_display()}"
