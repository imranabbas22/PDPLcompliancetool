from django.urls import path
from app.audit import views

app_name = 'audit'

urlpatterns = [
    path('logs/', views.AuditLogListView.as_view(), name='log_list'),
    path('evidence/', views.EvidenceListView.as_view(), name='evidence_list'),
    path('evidence/create/', views.EvidenceCreateView.as_view(), name='evidence_create'),
    path('schedules/', views.AuditScheduleListView.as_view(), name='schedule_list'),
    path('retention/', views.DataRetentionListView.as_view(), name='retention_list'),
]
