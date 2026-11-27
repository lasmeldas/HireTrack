from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import ApplicationViewSet, InterviewRoundViewSet

router = DefaultRouter()
router.register(r"", ApplicationViewSet, basename="application")
router.register(r"interviews", InterviewRoundViewSet, basename="interview-round")

urlpatterns = [path("", include(router.urls))]
