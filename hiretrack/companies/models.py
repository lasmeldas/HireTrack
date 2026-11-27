"""Company model — employer profiles linked to job applications."""

from django.conf import settings
from django.db import models


class Company(models.Model):
    """Represents an employer/company that a user has applied to."""

    class CompanySize(models.TextChoices):
        STARTUP    = "startup",    "Startup (1–50)"
        SMALL      = "small",      "Small (51–200)"
        MEDIUM     = "medium",     "Medium (201–1000)"
        LARGE      = "large",      "Large (1001–5000)"
        ENTERPRISE = "enterprise", "Enterprise (5000+)"

    # Ownership — each user manages their own company list
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="companies",
    )

    name        = models.CharField(max_length=200)
    website     = models.URLField(blank=True, default="")
    linkedin    = models.URLField(blank=True, default="")
    industry    = models.CharField(max_length=120, blank=True, default="")
    size        = models.CharField(
        max_length=20, choices=CompanySize.choices,
        blank=True, default="",
    )
    location    = models.CharField(max_length=200, blank=True, default="")
    description = models.TextField(blank=True, default="")
    glassdoor   = models.URLField(blank=True, default="", help_text="Glassdoor company page URL.")
    rating      = models.DecimalField(
        max_digits=3, decimal_places=1, null=True, blank=True,
        help_text="Your personal company rating (1.0 – 5.0).",
    )
    notes       = models.TextField(blank=True, default="", help_text="Private notes about this company.")
    is_favourite = models.BooleanField(default=False)

    created_at  = models.DateTimeField(auto_now_add=True)
    updated_at  = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "Company"
        verbose_name_plural = "Companies"
        unique_together = [("owner", "name")]

    def __str__(self) -> str:
        return self.name

    @property
    def application_count(self) -> int:
        return self.applications.count()
