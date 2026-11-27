"""Tests for the accounts app — registration, login, profile, password change."""

import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from tests.factories import UserFactory


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def user(db):
    return UserFactory()


@pytest.fixture
def auth_client(api_client, user):
    """An API client authenticated via JWT."""
    url = reverse("auth-login")
    resp = api_client.post(url, {"email": user.email, "password": "TestP@ss123!"})
    token = resp.data["access"]
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
    return api_client


# ───────────────── Registration ──────────────────────────────────────────────

@pytest.mark.django_db
class TestRegistration:
    URL = reverse("auth-register")

    def test_register_success(self, api_client):
        payload = {
            "email": "new@example.com",
            "username": "newuser",
            "first_name": "Test",
            "last_name": "User",
            "password": "Str0ngP@ss!",
            "password_confirm": "Str0ngP@ss!",
        }
        resp = api_client.post(self.URL, payload)
        assert resp.status_code == status.HTTP_201_CREATED
        assert resp.data["email"] == "new@example.com"
        assert "password" not in resp.data  # password not leaked

    def test_register_password_mismatch(self, api_client):
        payload = {
            "email": "fail@example.com",
            "username": "failuser",
            "password": "Str0ngP@ss!",
            "password_confirm": "WrongP@ss!",
        }
        resp = api_client.post(self.URL, payload)
        assert resp.status_code == status.HTTP_400_BAD_REQUEST

    def test_register_duplicate_email(self, api_client, user):
        payload = {
            "email": user.email,
            "username": "anotheruser",
            "password": "Str0ngP@ss!",
            "password_confirm": "Str0ngP@ss!",
        }
        resp = api_client.post(self.URL, payload)
        assert resp.status_code == status.HTTP_400_BAD_REQUEST


# ───────────────── Login / JWT ───────────────────────────────────────────────

@pytest.mark.django_db
class TestLogin:
    URL = reverse("auth-login")

    def test_login_success(self, api_client, user):
        resp = api_client.post(self.URL, {"email": user.email, "password": "TestP@ss123!"})
        assert resp.status_code == status.HTTP_200_OK
        assert "access" in resp.data
        assert "refresh" in resp.data
        assert resp.data["user"]["email"] == user.email

    def test_login_wrong_password(self, api_client, user):
        resp = api_client.post(self.URL, {"email": user.email, "password": "WrongPass!"})
        assert resp.status_code == status.HTTP_401_UNAUTHORIZED


# ───────────────── Profile ───────────────────────────────────────────────────

@pytest.mark.django_db
class TestProfile:
    URL = reverse("auth-profile")

    def test_get_profile(self, auth_client, user):
        resp = auth_client.get(self.URL)
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["email"] == user.email

    def test_update_profile(self, auth_client):
        resp = auth_client.patch(self.URL, {"target_role": "DevOps Engineer", "bio": "I build things."})
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["target_role"] == "DevOps Engineer"

    def test_unauthenticated_blocked(self, api_client):
        resp = api_client.get(self.URL)
        assert resp.status_code == status.HTTP_401_UNAUTHORIZED


# ───────────────── Password Change ───────────────────────────────────────────

@pytest.mark.django_db
class TestChangePassword:
    URL = reverse("auth-change-password")

    def test_change_password(self, auth_client):
        payload = {
            "old_password": "TestP@ss123!",
            "new_password": "NewStr0ngP@ss!",
            "new_password_confirm": "NewStr0ngP@ss!",
        }
        resp = auth_client.put(self.URL, payload)
        assert resp.status_code == status.HTTP_200_OK

    def test_change_password_wrong_old(self, auth_client):
        payload = {
            "old_password": "WrongOld!",
            "new_password": "NewStr0ngP@ss!",
            "new_password_confirm": "NewStr0ngP@ss!",
        }
        resp = auth_client.put(self.URL, payload)
        assert resp.status_code == status.HTTP_400_BAD_REQUEST
