"""Tests for job applications CRUD, status transitions, and interview rounds."""

import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from hiretrack.applications.models import Application
from tests.factories import ApplicationFactory, CompanyFactory, InterviewRoundFactory, UserFactory


@pytest.fixture
def user(db):
    return UserFactory()


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def auth_client(api_client, user):
    url = reverse("auth-login")
    resp = api_client.post(url, {"email": user.email, "password": "TestP@ss123!"})
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {resp.data['access']}")
    return api_client


@pytest.fixture
def company(user):
    return CompanyFactory(owner=user)


@pytest.fixture
def application(user, company):
    return ApplicationFactory(owner=user, company=company)


# ───────────────── Application CRUD ──────────────────────────────────────────

@pytest.mark.django_db
class TestApplicationCRUD:
    LIST_URL = reverse("application-list")

    def test_create_application(self, auth_client, company):
        payload = {
            "job_title": "Senior Python Developer",
            "company": company.id,
            "status": "applied",
            "job_type": "full_time",
            "work_mode": "remote",
            "applied_date": "2026-11-01",
            "salary_min": 90000,
            "salary_max": 130000,
            "tags": "python,django,senior",
            "source": "LinkedIn",
        }
        resp = auth_client.post(self.LIST_URL, payload)
        assert resp.status_code == status.HTTP_201_CREATED
        assert resp.data["job_title"] == "Senior Python Developer"

    def test_list_applications(self, auth_client, application):
        resp = auth_client.get(self.LIST_URL)
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["count"] >= 1

    def test_retrieve_application(self, auth_client, application):
        url = reverse("application-detail", args=[application.id])
        resp = auth_client.get(url)
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["id"] == application.id

    def test_update_application(self, auth_client, application):
        url = reverse("application-detail", args=[application.id])
        resp = auth_client.patch(url, {"job_title": "Updated Title"})
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["job_title"] == "Updated Title"

    def test_delete_application(self, auth_client, application):
        url = reverse("application-detail", args=[application.id])
        resp = auth_client.delete(url)
        assert resp.status_code == status.HTTP_204_NO_CONTENT

    def test_isolation_between_users(self, api_client, application):
        """User A cannot see User B's applications."""
        other_user = UserFactory()
        resp = api_client.post(
            reverse("auth-login"),
            {"email": other_user.email, "password": "TestP@ss123!"},
        )
        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {resp.data['access']}")
        url = reverse("application-detail", args=[application.id])
        resp = api_client.get(url)
        assert resp.status_code == status.HTTP_404_NOT_FOUND


# ───────────────── Status Transition ─────────────────────────────────────────

@pytest.mark.django_db
class TestStatusUpdate:
    def test_quick_status_update(self, auth_client, application):
        url = reverse("application-status", args=[application.id])
        resp = auth_client.patch(url, {"status": "interview"}, format="json")
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["status"] == "interview"

    def test_invalid_status(self, auth_client, application):
        url = reverse("application-status", args=[application.id])
        resp = auth_client.patch(url, {"status": "banana"}, format="json")
        assert resp.status_code == status.HTTP_400_BAD_REQUEST


# ───────────────── Duplicate ─────────────────────────────────────────────────

@pytest.mark.django_db
class TestDuplicate:
    def test_duplicate_application(self, auth_client, application):
        url = reverse("application-duplicate", args=[application.id])
        resp = auth_client.post(url)
        assert resp.status_code == status.HTTP_201_CREATED
        assert "(copy)" in resp.data["job_title"]
        assert resp.data["status"] == "saved"


# ───────────────── Interview Rounds ──────────────────────────────────────────

@pytest.mark.django_db
class TestInterviewRounds:
    def test_add_interview_round(self, auth_client, application):
        url = reverse("application-interviews", args=[application.id])
        payload = {
            "round_type": "technical",
            "round_number": 1,
            "interviewer": "Jane Smith",
            "duration_min": 45,
            "notes": "Data structures and algorithms",
        }
        resp = auth_client.post(url, payload)
        assert resp.status_code == status.HTTP_201_CREATED

    def test_list_interview_rounds(self, auth_client, application):
        InterviewRoundFactory(application=application, round_number=1)
        InterviewRoundFactory(application=application, round_number=2, round_type="behavioral")
        url = reverse("application-interviews", args=[application.id])
        resp = auth_client.get(url)
        assert resp.status_code == status.HTTP_200_OK
        assert len(resp.data) == 2


# ───────────────── Filtering ─────────────────────────────────────────────────

@pytest.mark.django_db
class TestFiltering:
    def test_filter_by_status(self, auth_client, user):
        ApplicationFactory(owner=user, status="applied")
        ApplicationFactory(owner=user, status="interview")
        ApplicationFactory(owner=user, status="rejected")
        resp = auth_client.get(f"{reverse('application-list')}?status=interview")
        assert resp.status_code == status.HTTP_200_OK
        assert all(r["status"] == "interview" for r in resp.data["results"])

    def test_search_by_title(self, auth_client, user):
        ApplicationFactory(owner=user, job_title="Machine Learning Engineer")
        ApplicationFactory(owner=user, job_title="Frontend Developer")
        resp = auth_client.get(f"{reverse('application-list')}?search=Machine")
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["count"] >= 1


# ───────────────── Validation ────────────────────────────────────────────────

@pytest.mark.django_db
class TestValidation:
    def test_salary_min_gt_max_rejected(self, auth_client, company):
        payload = {
            "job_title": "Test",
            "company": company.id,
            "salary_min": 150000,
            "salary_max": 100000,
        }
        resp = auth_client.post(reverse("application-list"), payload)
        assert resp.status_code == status.HTTP_400_BAD_REQUEST
