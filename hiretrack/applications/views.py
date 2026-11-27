"""Views for job applications and interview rounds."""

import django_filters
from django.db.models import Q
from drf_spectacular.utils import OpenApiParameter, extend_schema, extend_schema_view
from rest_framework import filters, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet

from .models import Application, InterviewRound
from .serializers import (
    ApplicationDetailSerializer,
    ApplicationListSerializer,
    InterviewRoundSerializer,
)


class ApplicationFilter(django_filters.FilterSet):
    status      = django_filters.MultipleChoiceFilter(choices=Application.Status.choices)
    job_type    = django_filters.ChoiceFilter(choices=Application.JobType.choices)
    work_mode   = django_filters.ChoiceFilter(choices=Application.WorkMode.choices)
    referral    = django_filters.BooleanFilter()
    applied_after  = django_filters.DateFilter(field_name="applied_date", lookup_expr="gte")
    applied_before = django_filters.DateFilter(field_name="applied_date", lookup_expr="lte")
    salary_min_gte = django_filters.NumberFilter(field_name="salary_min", lookup_expr="gte")
    salary_max_lte = django_filters.NumberFilter(field_name="salary_max", lookup_expr="lte")

    class Meta:
        model = Application
        fields = ["status", "job_type", "work_mode", "referral"]


@extend_schema_view(
    list=extend_schema(
        tags=["applications"],
        summary="List my applications",
        description="Returns a paginated list of all job applications for the authenticated user.",
    ),
    create=extend_schema(tags=["applications"], summary="Create an application"),
    retrieve=extend_schema(tags=["applications"], summary="Get application details"),
    update=extend_schema(tags=["applications"], summary="Update an application"),
    partial_update=extend_schema(tags=["applications"], summary="Partially update an application"),
    destroy=extend_schema(tags=["applications"], summary="Delete an application"),
)
class ApplicationViewSet(ModelViewSet):
    """Full CRUD for job applications, scoped to the authenticated user."""

    permission_classes = [permissions.IsAuthenticated]
    filterset_class = ApplicationFilter
    search_fields = ["job_title", "company_name", "company__name", "location", "tags", "notes"]
    ordering_fields = ["applied_date", "updated_at", "created_at", "job_title", "excitement_level"]
    ordering = ["-updated_at"]

    def get_queryset(self):
        return (
            Application.objects.filter(owner=self.request.user)
            .select_related("company")
            .prefetch_related("interview_rounds")
        )

    def get_serializer_class(self):
        if self.action == "list":
            return ApplicationListSerializer
        return ApplicationDetailSerializer

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    # ── Custom actions ────────────────────────────────────────────────────

    @extend_schema(
        tags=["applications"],
        summary="Update application status",
        request={"application/json": {
            "type": "object",
            "properties": {"status": {"type": "string", "enum": Application.Status.values}},
            "required": ["status"],
        }},
        responses={200: ApplicationListSerializer},
    )
    @action(detail=True, methods=["patch"], url_path="status")
    def update_status(self, request, pk=None):
        """Quick-update the status without sending the full payload."""
        application = self.get_object()
        new_status = request.data.get("status")
        if new_status not in Application.Status.values:
            return Response(
                {"status": f"Invalid status. Choose from: {Application.Status.values}"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        application.status = new_status
        application.save(update_fields=["status", "updated_at"])
        return Response(ApplicationListSerializer(application).data)

    @extend_schema(tags=["applications"], summary="List interview rounds for this application")
    @action(detail=True, methods=["get", "post"], url_path="interviews")
    def interviews(self, request, pk=None):
        """List or add interview rounds."""
        application = self.get_object()
        if request.method == "GET":
            rounds = application.interview_rounds.all()
            return Response(InterviewRoundSerializer(rounds, many=True).data)
        # POST — add a new round
        serializer = InterviewRoundSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(application=application)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @extend_schema(tags=["applications"], summary="Duplicate an application")
    @action(detail=True, methods=["post"], url_path="duplicate")
    def duplicate(self, request, pk=None):
        """Create a copy of this application (useful for re-applying)."""
        original = self.get_object()
        original.pk = None
        original.status = Application.Status.SAVED
        original.applied_date = None
        original.job_title = f"{original.job_title} (copy)"
        original.save()
        return Response(
            ApplicationDetailSerializer(original, context={"request": request}).data,
            status=status.HTTP_201_CREATED,
        )


@extend_schema_view(
    retrieve=extend_schema(tags=["applications"], summary="Get an interview round"),
    update=extend_schema(tags=["applications"], summary="Update an interview round"),
    partial_update=extend_schema(tags=["applications"], summary="Partially update an interview round"),
    destroy=extend_schema(tags=["applications"], summary="Delete an interview round"),
)
class InterviewRoundViewSet(ModelViewSet):
    """CRUD for individual interview rounds (accessed via /api/v1/applications/interviews/)."""

    serializer_class = InterviewRoundSerializer
    permission_classes = [permissions.IsAuthenticated]
    http_method_names = ["get", "put", "patch", "delete", "head", "options"]

    def get_queryset(self):
        return InterviewRound.objects.filter(application__owner=self.request.user)
