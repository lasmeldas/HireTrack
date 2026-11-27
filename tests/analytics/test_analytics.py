"""Tests for analytics endpoints — dashboard, funnel, timeline, insights."""

import pytest
from datetime import date, timedelta
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from hiretrack.applications.models import Application
from tests.factories import ApplicationFactory, CompanyFactory, UserFactory


@pytest.fixture
def user(db):
    return UserFactory()


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def auth_client(api_client, user):
    resp = api_client.post(
        reverse("auth-login"),
        {"email": user.email, "password": "TestP@ss123!"},
    )
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {resp.data['access']}")
    return api_client


def _seed_applications(user, count=10):
    """Create a diverse set of applications for analytics testing."""
    statuses = ["applied", "screening", "interview", "offer", "accepted", "rejected", "ghosted"]
    apps = []
    for i in range(count):
        apps.append(
            ApplicationFactory(
                owner=user,
                status=statuses[i % len(statuses)],
                applied_date=date.today() - timedelta(days=i * 3),
                source=["LinkedIn", "Indeed", "Referral"][i % 3],
                referral=(i % 4 == 0),
                tags=f"python,tag{i}",
            )
        )
    return apps


# ───────────────── Dashboard Summary ─────────────────────────────────────────

@pytest.mark.django_db
class TestDashboardSummary:
    URL = reverse("analytics-summary")

    def test_empty_dashboard(self, auth_client):
        resp = auth_client.get(self.URL)
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["total_applications"] == 0

    def test_populated_dashboard(self, auth_client, user):
        _seed_applications(user, 10)
        resp = auth_client.get(self.URL)
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["total_applications"] == 10
        assert "status_breakdown" in resp.data
        assert "response_rate_pct" in resp.data

    def test_unauthenticated_blocked(self, api_client):
        resp = api_client.get(self.URL)
        assert resp.status_code == status.HTTP_401_UNAUTHORIZED


# ───────────────── Funnel ────────────────────────────────────────────────────

@pytest.mark.django_db
class TestFunnel:
    URL = reverse("analytics-funnel")

    def test_funnel_data(self, auth_client, user):
        _seed_applications(user, 14)
        resp = auth_client.get(self.URL)
        assert resp.status_code == status.HTTP_200_OK
        assert "funnel" in resp.data
        assert len(resp.data["funnel"]) == 5  # applied → accepted
        assert "rejected" in resp.data


# ───────────────── Timeline ──────────────────────────────────────────────────

@pytest.mark.django_db
class TestTimeline:
    URL = reverse("analytics-timeline")

    def test_weekly_timeline(self, auth_client, user):
        _seed_applications(user, 8)
        resp = auth_client.get(f"{self.URL}?granularity=week&days=90")
        assert resp.status_code == status.HTTP_200_OK
        assert "timeline" in resp.data
        assert resp.data["granularity"] == "week"

    def test_monthly_timeline(self, auth_client, user):
        _seed_applications(user, 8)
        resp = auth_client.get(f"{self.URL}?granularity=month")
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["granularity"] == "month"


# ───────────────── Insights ──────────────────────────────────────────────────

@pytest.mark.django_db
class TestInsights:
    URL = reverse("analytics-insights")

    def test_insights_data(self, auth_client, user):
        _seed_applications(user, 12)
        resp = auth_client.get(self.URL)
        assert resp.status_code == status.HTTP_200_OK
        assert "top_sources" in resp.data
        assert "salary" in resp.data
        assert "referral_impact" in resp.data
        assert "tag_cloud" in resp.data
        assert "work_mode_distribution" in resp.data
