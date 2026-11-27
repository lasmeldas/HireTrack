"""Serializers for applications and interview rounds."""

from rest_framework import serializers

from hiretrack.companies.serializers import CompanyMinimalSerializer
from .models import Application, InterviewRound


class InterviewRoundSerializer(serializers.ModelSerializer):
    """Full serializer for interview rounds (nested in Application)."""

    class Meta:
        model = InterviewRound
        fields = [
            "id", "round_type", "round_number", "scheduled_at",
            "duration_min", "interviewer", "outcome",
            "notes", "questions", "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class ApplicationListSerializer(serializers.ModelSerializer):
    """Compact representation for list views — avoids heavy nested data."""

    company_detail = CompanyMinimalSerializer(source="company", read_only=True)
    display_company = serializers.SerializerMethodField()
    days_since_applied = serializers.IntegerField(read_only=True)
    interview_count = serializers.SerializerMethodField()

    class Meta:
        model = Application
        fields = [
            "id", "job_title", "display_company", "company_detail",
            "status", "job_type", "work_mode", "location",
            "salary_min", "salary_max", "applied_date", "deadline",
            "follow_up_date", "excitement_level", "referral", "source",
            "tags", "days_since_applied", "interview_count",
            "created_at", "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def get_display_company(self, obj) -> str:
        return obj.get_display_company()

    def get_interview_count(self, obj) -> int:
        return obj.interview_rounds.count()


class ApplicationDetailSerializer(ApplicationListSerializer):
    """Full representation including cover letter, notes, and interview rounds."""

    interview_rounds = InterviewRoundSerializer(many=True, read_only=True)
    owner = serializers.HiddenField(default=serializers.CurrentUserDefault())

    class Meta(ApplicationListSerializer.Meta):
        fields = ApplicationListSerializer.Meta.fields + [
            "owner", "job_url", "description", "cover_letter",
            "notes", "equity", "interview_rounds",
        ]

    def validate_excitement_level(self, value):
        if value is not None and not (1 <= value <= 5):
            raise serializers.ValidationError("Excitement level must be between 1 and 5.")
        return value

    def validate(self, attrs):
        s_min = attrs.get("salary_min")
        s_max = attrs.get("salary_max")
        if s_min and s_max and s_min > s_max:
            raise serializers.ValidationError({"salary_max": "salary_max must be >= salary_min."})
        return attrs
