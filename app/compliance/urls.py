"""
Compliance app URLs.
"""
from django.urls import path
from app.compliance import views

app_name = 'compliance'

urlpatterns = [
    path('', views.ComplianceOverviewView.as_view(), name='overview'),
    path('requirement/<uuid:pk>/', views.ComplianceRequirementDetailView.as_view(), name='requirement_detail'),
    path('assessments/', views.ComplianceAssessmentListView.as_view(), name='assessment_list'),
    path('assessments/create/', views.ComplianceAssessmentCreateView.as_view(), name='assessment_create'),
    path('assessments/<uuid:pk>/', views.ComplianceAssessmentDetailView.as_view(), name='assessment_detail'),
    path('tasks/', views.ComplianceTaskListView.as_view(), name='task_list'),
    path('tasks/<uuid:pk>/update/', views.ComplianceTaskUpdateView.as_view(), name='task_update'),
    path('gap-analysis/', views.GapAnalysisView.as_view(), name='gap_analysis'),
    path('export-report/', views.ExportComplianceReportView.as_view(), name='export_report'),
]
