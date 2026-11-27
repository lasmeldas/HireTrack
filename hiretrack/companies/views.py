"""Views for company CRUD."""

import django_filters
from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import filters, generics, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet

from .models import Company
from .serializers import CompanySerializer


class CompanyFilter(django_filters.FilterSet):
    name       = django_filters.CharFilter(lookup_expr="icontains")
    industry   = django_filters.CharFilter(lookup_expr="icontains")
    size       = django_filters.ChoiceFilter(choices=Company.CompanySize.choices)
    is_favourite = django_filters.BooleanFilter()

    class Meta:
        model = Company
        fields = ["name", "industry", "size", "is_favourite"]


@extend_schema_view(
    list=extend_schema(tags=["companies"], summary="List my companies"),
    create=extend_schema(tags=["companies"], summary="Add a company"),
    retrieve=extend_schema(tags=["companies"], summary="Get a company"),
    update=extend_schema(tags=["companies"], summary="Update a company"),
    partial_update=extend_schema(tags=["companies"], summary="Partially update a company"),
    destroy=extend_schema(tags=["companies"], summary="Delete a company"),
)
class CompanyViewSet(ModelViewSet):
    """Full CRUD for companies owned by the authenticated user."""

    serializer_class = CompanySerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_class = CompanyFilter
    search_fields = ["name", "industry", "location", "description"]
    ordering_fields = ["name", "created_at", "rating"]
    ordering = ["name"]

    def get_queryset(self):
        return Company.objects.filter(owner=self.request.user).annotate(
            # pre-annotate application_count so it's available in list
        )

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    @extend_schema(tags=["companies"], summary="Toggle favourite status")
    @action(detail=True, methods=["post"], url_path="toggle-favourite")
    def toggle_favourite(self, request, pk=None):
        company = self.get_object()
        company.is_favourite = not company.is_favourite
        company.save(update_fields=["is_favourite"])
        return Response({"is_favourite": company.is_favourite})
