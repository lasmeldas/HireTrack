"""
Analytics views — job search funnel, stats, and insights.
No separate models needed: all data is derived from Application queries.
"""

from collections import Counter, defaultdict
from datetime import timedelta

from django.db.models import Avg, Count, F, Q, Sum
from django.db.models.functions import TruncMonth, TruncWeek
from django.utils import timezone
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from hiretrack.applications.models import Application, InterviewRound


class DashboardSummaryView(APIView):
    """High-level summary of the user's job search."""

    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(
        tags=["analytics"],
        summary="Dashboard summary",
        description=(
            "Returns key metrics: total applications, status breakdown, "
            "response rate, average days to response, and upcoming follow-ups."
        ),
    )
    def get(self, request):
        qs = Application.objects.filter(owner=request.user)
        total = qs.count()

        # Status breakdown
        status_counts = dict(
            qs.values("status").annotate(count=Count("id")).values_list("status", "count")
        )
        # Enrich with display labels
        status_breakdown = {
            choice[0]: {
                "label": choice[1],
                "count": status_counts.get(choice[0], 0),
            }
            for choice in Application.Status.choices
        }

        # Response rate = (screening + interview + offer + accepted) / applied
        active_statuses = ["screening", "interview", "offer", "accepted"]
        responded = sum(status_counts.get(s, 0) for s in active_statuses)
        applied_count = status_counts.get("applied", 0)
        response_rate = round((responded / applied_count * 100), 1) if applied_count else 0

        # Upcoming follow-ups (next 7 days)
        today = timezone.now().date()
        upcoming_followups = qs.filter(
            follow_up_date__gte=today,
            follow_up_date__lte=today + timedelta(days=7),
            status__in=["applied", "screening"],
        ).values("id", "job_title", "company_name", "follow_up_date").order_by("follow_up_date")[:5]

        # Upcoming deadlines
        upcoming_deadlines = qs.filter(
            deadline__gte=today,
            deadline__lte=today + timedelta(days=14),
            status__in=["saved", "applied"],
        ).values("id", "job_title", "company_name", "deadline").order_by("deadline")[:5]

        # This week vs last week
        this_week_start = today - timedelta(days=today.weekday())
        last_week_start = this_week_start - timedelta(days=7)
        this_week = qs.filter(applied_date__gte=this_week_start).count()
        last_week = qs.filter(
            applied_date__gte=last_week_start, applied_date__lt=this_week_start
        ).count()

        return Response({
            "total_applications": total,
            "status_breakdown": status_breakdown,
            "response_rate_pct": response_rate,
            "this_week_applications": this_week,
            "last_week_applications": last_week,
            "upcoming_followups": list(upcoming_followups),
            "upcoming_deadlines": list(upcoming_deadlines),
        })


class FunnelView(APIView):
    """Application funnel — conversion rates between pipeline stages."""

    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(
        tags=["analytics"],
        summary="Application funnel & conversion rates",
        description=(
            "Shows how many applications moved through each stage and "
            "the conversion rate between stages."
        ),
    )
    def get(self, request):
        qs = Application.objects.filter(owner=request.user)
        status_counts = dict(
            qs.values("status").annotate(c=Count("id")).values_list("status", "c")
        )

        # Funnel stages in order
        funnel_stages = [
            ("applied",    "Applied"),
            ("screening",  "Screening"),
            ("interview",  "Interview"),
            ("offer",      "Offer"),
            ("accepted",   "Accepted"),
        ]

        funnel = []
        prev_count = None
        for key, label in funnel_stages:
            count = status_counts.get(key, 0)
            conversion = None
            if prev_count and prev_count > 0:
                conversion = round(count / prev_count * 100, 1)
            funnel.append({
                "stage": key,
                "label": label,
                "count": count,
                "conversion_from_previous_pct": conversion,
            })
            prev_count = count

        rejected  = status_counts.get("rejected", 0)
        withdrawn = status_counts.get("withdrawn", 0)
        ghosted   = status_counts.get("ghosted", 0)
        total_negative = rejected + withdrawn + ghosted

        return Response({
            "funnel": funnel,
            "rejected":  rejected,
            "withdrawn": withdrawn,
            "ghosted":   ghosted,
            "total_negative_outcomes": total_negative,
        })


class ApplicationTimelineView(APIView):
    """Applications grouped by week/month over time."""

    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(
        tags=["analytics"],
        summary="Application timeline (weekly/monthly)",
        parameters=[
            OpenApiParameter("granularity", str, description="'week' or 'month' (default: week)"),
            OpenApiParameter("days", int, description="Look-back window in days (default: 90)"),
        ],
    )
    def get(self, request):
        granularity = request.query_params.get("granularity", "week")
        days = int(request.query_params.get("days", 90))
        cutoff = timezone.now() - timedelta(days=days)

        qs = Application.objects.filter(
            owner=request.user,
            applied_date__isnull=False,
            applied_date__gte=cutoff.date(),
        )

        trunc_fn = TruncMonth if granularity == "month" else TruncWeek
        timeline = (
            qs.annotate(period=trunc_fn("applied_date"))
            .values("period")
            .annotate(count=Count("id"))
            .order_by("period")
        )

        return Response({
            "granularity": granularity,
            "days": days,
            "timeline": [
                {"period": str(row["period"].date()), "applications": row["count"]}
                for row in timeline
            ],
        })


class InsightsView(APIView):
    """Deeper insights: top sources, top industries, salary analysis, tag cloud."""

    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(
        tags=["analytics"],
        summary="Insights — sources, industries, salary, tags",
    )
    def get(self, request):
        qs = Application.objects.filter(owner=request.user)

        # Top job sources
        sources = (
            qs.exclude(source="")
            .values("source")
            .annotate(count=Count("id"))
            .order_by("-count")[:10]
        )

        # Top industries (from linked companies)
        industries = (
            qs.exclude(company__industry="")
            .values(industry=F("company__industry"))
            .annotate(count=Count("id"))
            .order_by("-count")[:10]
        )

        # Salary analysis
        salary_data = qs.filter(salary_min__isnull=False).aggregate(
            avg_salary_min=Avg("salary_min"),
            avg_salary_max=Avg("salary_max"),
            max_salary_max=Max("salary_max") if False else Avg("salary_max"),
        )
        salary_qs = qs.filter(salary_min__isnull=False)
        salary_info = {
            "applications_with_salary": salary_qs.count(),
            "avg_salary_min": round(salary_qs.aggregate(v=Avg("salary_min"))["v"] or 0),
            "avg_salary_max": round(salary_qs.aggregate(v=Avg("salary_max"))["v"] or 0),
        }

        # Referral impact
        total = qs.count()
        referral_total = qs.filter(referral=True).count()
        referral_offers = qs.filter(referral=True, status__in=["offer", "accepted"]).count()
        non_referral_offers = qs.filter(referral=False, status__in=["offer", "accepted"]).count()
        non_referral_total = total - referral_total
        referral_impact = {
            "referral_applications": referral_total,
            "referral_offer_rate_pct": round(referral_offers / referral_total * 100, 1) if referral_total else 0,
            "non_referral_offer_rate_pct": round(non_referral_offers / non_referral_total * 100, 1) if non_referral_total else 0,
        }

        # Tag cloud (top 20 tags)
        all_tags: Counter = Counter()
        for tags_str in qs.exclude(tags="").values_list("tags", flat=True):
            for tag in tags_str.split(","):
                t = tag.strip().lower()
                if t:
                    all_tags[t] += 1
        tag_cloud = [{"tag": t, "count": c} for t, c in all_tags.most_common(20)]

        # Work mode preference
        work_modes = (
            qs.values("work_mode")
            .annotate(count=Count("id"))
            .order_by("-count")
        )

        return Response({
            "top_sources": list(sources),
            "top_industries": list(industries),
            "salary": salary_info,
            "referral_impact": referral_impact,
            "tag_cloud": tag_cloud,
            "work_mode_distribution": list(work_modes),
        })


# Fix missing import
from django.db.models import Max
