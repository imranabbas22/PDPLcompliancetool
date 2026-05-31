"""
Common API URLs - REST API endpoints for the compliance tool.
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from app.common import api_views

router = DefaultRouter()
router.register(r'company', api_views.CompanyViewSet, basename='company')
router.register(r'compliance-status', api_views.ComplianceStatusViewSet, basename='compliance-status')
router.register(r'dsar', api_views.DataSubjectRequestViewSet, basename='dsar')

app_name = 'common_api'

urlpatterns = [
    path('', include(router.urls)),
    path('dashboard/stats/', api_views.DashboardStatsView.as_view(), name='dashboard_stats'),
    path('pdpl/articles/', api_views.PDPLArticlesView.as_view(), name='pdpl_articles'),
]
