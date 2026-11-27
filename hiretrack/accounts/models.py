"""Custom User model for HireTrack."""

from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """
    Extended user with profile fields for the job seeker.
    Inherits: username, email, password, first_name, last_name from AbstractUser.
    """

    email = models.EmailField(unique=True, help_text="Primary contact and login email.")
    bio = models.TextField(blank=True, default="", help_text="Short professional bio.")
    location = models.CharField(max_length=120, blank=True, default="")
    linkedin_url = models.URLField(blank=True, default="")
    github_url = models.URLField(blank=True, default="")
    target_role = models.CharField(
        max_length=120, blank=True, default="",
        help_text="Desired job title, e.g. 'Backend Engineer'.",
    )
    target_salary_min = models.PositiveIntegerField(
        null=True, blank=True,
        help_text="Minimum desired salary (USD/year).",
    )
    target_salary_max = models.PositiveIntegerField(
        null=True, blank=True,
        help_text="Maximum desired salary (USD/year).",
    )
    is_open_to_work = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username"]

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "User"
        verbose_name_plural = "Users"

    def __str__(self) -> str:
        return f"{self.get_full_name() or self.username} <{self.email}>"
