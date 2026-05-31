"""
Core URL patterns for PDPL Compliance Tool.

Defines the main application routes: dashboard, onboarding, company settings,
and activity log listing.
"""
from django.urls import path

from app.common.models import ActivityLog

from .views import (
    ActivityListView,
    CompanyOnboardingView,
    CompanySettingsView,
    DashboardView,
)


app_name = 'core'

urlpatterns = [
    path('', DashboardView.as_view(), name='dashboard'),
    path('onboarding/', CompanyOnboardingView.as_view(), name='onboarding'),
    path('settings/', CompanySettingsView.as_view(), name='company_settings'),
    path('activity/', ActivityListView.as_view(), name='activity_list'),
]
