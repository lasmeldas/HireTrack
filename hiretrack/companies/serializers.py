"""Serializers for the companies app."""

from rest_framework import serializers
from .models import Company


class CompanySerializer(serializers.ModelSerializer):
    """Full company representation."""

    application_count = serializers.IntegerField(read_only=True)
    owner = serializers.HiddenField(default=serializers.CurrentUserDefault())

    class Meta:
        model = Company
        fields = [
            "id", "owner", "name", "website", "linkedin", "industry",
            "size", "location", "description", "glassdoor", "rating",
            "notes", "is_favourite", "application_count",
            "created_at", "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at", "application_count"]

    def validate_rating(self, value):
        if value is not None and not (1.0 <= float(value) <= 5.0):
            raise serializers.ValidationError("Rating must be between 1.0 and 5.0.")
        return value


class CompanyMinimalSerializer(serializers.ModelSerializer):
    """Compact representation used in nested application responses."""

    class Meta:
        model = Company
        fields = ["id", "name", "website", "industry", "size", "location"]
