"""HireTrack URL Configuration"""

from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularRedocView,
    SpectacularSwaggerView,
)

API_PREFIX = "api/v1/"

urlpatterns = [
    # Root redirect to interactive Swagger UI
    path("", RedirectView.as_view(url=f"/{API_PREFIX}docs/", permanent=False), name="root-docs"),

    # Admin
    path("admin/", admin.site.urls),

    # OpenAPI schema + docs
    path(f"{API_PREFIX}schema/", SpectacularAPIView.as_view(), name="schema"),
    path(f"{API_PREFIX}docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    path(f"{API_PREFIX}redoc/", SpectacularRedocView.as_view(url_name="schema"), name="redoc"),

    # App routes
    path(f"{API_PREFIX}auth/",         include("hiretrack.accounts.urls")),
    path(f"{API_PREFIX}applications/", include("hiretrack.applications.urls")),
    path(f"{API_PREFIX}companies/",    include("hiretrack.companies.urls")),
    path(f"{API_PREFIX}analytics/",    include("hiretrack.analytics.urls")),
]
