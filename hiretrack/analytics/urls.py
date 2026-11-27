from django.urls import path
from .views import DashboardSummaryView, FunnelView, ApplicationTimelineView, InsightsView

urlpatterns = [
    path("summary/",  DashboardSummaryView.as_view(), name="analytics-summary"),
    path("funnel/",   FunnelView.as_view(),            name="analytics-funnel"),
    path("timeline/", ApplicationTimelineView.as_view(), name="analytics-timeline"),
    path("insights/", InsightsView.as_view(),          name="analytics-insights"),
]
